"""
=============================================================================
SaveIQ Enterprise - Media Intelligence & Extraction Engine
Developer: Syed Sajjad Hussain
=============================================================================
"""

import streamlit as st
import yt_dlp
import anthropic
import json
import os
import shutil
import re
import requests
import logging
import datetime
import uuid
import glob
from pathlib import Path
from enum import Enum
from typing import Optional, Dict, List, Any
from dataclasses import dataclass, field, asdict
from tenacity import retry, stop_after_attempt, wait_fixed
from dotenv import load_dotenv

# ==============================================================================
# 1. CONFIGURATION
# ==============================================================================

load_dotenv()

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SaveIQ_Cloud")


class Config:
    """Global configuration constants."""
    APP_NAME = "SaveIQ"
    TAGLINE = "Cloud-Native Media Intelligence"
    VERSION = "22.0.0"
    HISTORY_FILE = "saveiq_history.json"
    DOWNLOAD_DIR = "downloads"

    # Models
    MODEL_PRIMARY = "claude-sonnet-4-20250514"
    MODEL_FALLBACK = "claude-3-haiku-20240307"


# Ensure temp dir exists
if not os.path.exists(Config.DOWNLOAD_DIR):
    os.makedirs(Config.DOWNLOAD_DIR)


# ==============================================================================
# 2. DATA MODELS
# ==============================================================================

class AIAnalysisMode(Enum):
    """Defines the analysis personas."""
    VIRAL_STRATEGIST = "Viral Strategist"
    ACADEMIC_RESEARCHER = "Academic Researcher"
    SEO_MASTER = "SEO Master"
    SUMMARY_EXPERT = "Summary Expert"


@dataclass
class MediaMetadata:
    """Data structure for media information."""
    id: str
    title: str
    url: str
    uploader: str
    view_count: int
    duration: int
    thumbnail: str
    description: str
    upload_date: str
    timestamp: str = field(
        default_factory=lambda: datetime.datetime.now().isoformat()
    )

    def to_dict(self):
        """Converts dataclass to dictionary."""
        return asdict(self)


@dataclass
class DownloadOption:
    """Data structure for a download option."""
    uid: str
    label: str
    url: str
    extension: str
    filesize_str: str
    format_type: str
    resolution: int
    sort_priority: int

    def to_dict(self):
        """Converts dataclass to dictionary."""
        return asdict(self)


# ==============================================================================
# 3. UTILITIES
# ==============================================================================

class Utils:
    """Helper functions."""

    @staticmethod
    def clean_json_response(raw_text: str) -> Optional[Dict[str, Any]]:
        """Extracts JSON from text safely."""
        try:
            return json.loads(raw_text)
        except json.JSONDecodeError:
            try:
                json_match = re.search(r"\{[\s\S]*\}", raw_text)
                if json_match:
                    return json.loads(json_match.group(0))
                return None
            except Exception:
                return None

    @staticmethod
    def format_number(num: int) -> str:
        """Formats numbers to K/M/B suffix."""
        if num >= 1_000_000:
            return f"{num/1_000_000:.1f}M"
        if num >= 1_000:
            return f"{num/1_000:.1f}K"
        return str(num)

    @staticmethod
    def calculate_file_size(format_data: Dict, duration: int) -> str:
        """Calculates file size from metadata."""
        size = format_data.get('filesize') or format_data.get('filesize_approx')
        if not size:
            tbr = format_data.get('tbr')
            if tbr and duration:
                size = (tbr * 1024 * duration) / 8
        if size:
            mb = size / (1024 * 1024)
            return f"{mb:.1f} MB"
        return "Unknown"

    @staticmethod
    def has_ffmpeg() -> bool:
        """Checks if FFmpeg is installed on the system."""
        return shutil.which('ffmpeg') is not None


# ==============================================================================
# 4. HISTORY MANAGER
# ==============================================================================

class HistoryManager:
    """Handles local history persistence."""

    def __init__(self):
        self.file_path = Path(Config.HISTORY_FILE)
        if not self.file_path.exists():
            with open(self.file_path, 'w') as f:
                json.dump([], f)

    def load_history(self) -> List[Dict]:
        """Loads history from JSON file."""
        try:
            with open(self.file_path, 'r') as f:
                return json.load(f)
        except Exception:
            return []

    def save_item(self, meta: MediaMetadata):
        """Saves a new item to history."""
        history = self.load_history()
        # Avoid duplicates
        if any(item['id'] == meta.id for item in history):
            return

        history.insert(0, meta.to_dict())
        with open(self.file_path, 'w') as f:
            json.dump(history[:50], f, indent=2)


# ==============================================================================
# 5. MEDIA ENGINE (AUDIO FIX)
# ==============================================================================

class MediaEngine:
    """Handles media extraction via yt-dlp."""

    def __init__(self):
        self.common_opts = {
            'quiet': True,
            'no_warnings': True,
            'geo_bypass': True,
            # Use Android client simulation to avoid "Sign In" and "Empty File" errors
            'extractor_args': {
                'youtube': {
                    'player_client': ['android', 'ios'],
                    'skip': ['dash', 'hls']
                }
            }
        }

    @st.cache_data(show_spinner=False, ttl=3600)
    def fetch_metadata(_self, url: str) -> Optional[MediaMetadata]:
        """Fetches metadata for a URL."""
        try:
            with yt_dlp.YoutubeDL(_self.common_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                return MediaMetadata(
                    id=info.get('id', str(uuid.uuid4())),
                    title=info.get('title', 'Unknown Title'),
                    url=info.get('webpage_url', url),
                    uploader=info.get('uploader', 'Unknown'),
                    view_count=info.get('view_count', 0),
                    duration=info.get('duration', 0),
                    thumbnail=info.get('thumbnail', ''),
                    description=info.get('description', ''),
                    upload_date=info.get('upload_date', '')
                )
        except Exception as e:
            st.error(f"Error: {e}")
            return None

    def get_formats(self, url: str) -> Dict[str, List[Dict]]:
        """Returns structured dictionary of formats."""
        try:
            with yt_dlp.YoutubeDL(self.common_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                return self._categorize_formats(info)
        except Exception:
            return {'videos': [], 'audios': [], 'images': []}

    def _categorize_formats(self, info: Dict) -> Dict:
        """Helper to categorize formats with ROBUST AUDIO DETECTION."""
        videos = []
        audios = []
        images = []

        entries = info.get('entries', [info])

        for entry in entries:
            formats = entry.get('formats', [])
            duration = entry.get('duration', 0)

            # --- VIDEOS ---
            ready = [
                f for f in formats
                if f.get('vcodec') != 'none'
            ]
            ready.sort(key=lambda x: x.get('height', 0) or 0, reverse=True)
            seen = set()

            for f in ready:
                h = f.get('height')
                if h and h not in seen:
                    sz = Utils.calculate_file_size(f, duration)
                    videos.append(DownloadOption(
                        uid=f['format_id'],
                        label=f"{h}p HD" if h else "Standard",
                        url=f.get('url'),
                        extension='mp4',
                        filesize_str=sz,
                        format_type='video',
                        resolution=h,
                        sort_priority=10
                    ).to_dict())
                    seen.add(h)

            # --- AUDIO (FIXED LOGIC) ---
            # Strict Logic: Has Audio AND (No Video Codec OR Height is 0/None)
            for f in formats:
                has_audio = f.get('acodec') != 'none'
                # vcodec can be 'none' string OR None type OR height is 0
                no_video = (f.get('vcodec') == 'none') or (f.get('vcodec') is None) or (f.get('height') in [0, None])
                
                if has_audio and no_video:
                    sz = Utils.calculate_file_size(f, duration)
                    audios.append(DownloadOption(
                        uid="bestaudio/best",
                        label=f"Best Available ({int(f.get('abr', 0))}kbps)",
                        url=f.get('url'),
                        extension='mp3',
                        filesize_str=sz,
                        format_type='audio',
                        resolution=0,
                        sort_priority=30
                    ).to_dict())
            
            # If standard loop failed, force a generic "Best Audio" option
            if not audios:
                audios.append(DownloadOption(
                    uid="bestaudio/best",
                    label="Extract Best Audio",
                    url="",
                    extension="mp3",
                    filesize_str="~",
                    format_type="audio",
                    resolution=0,
                    sort_priority=30
                ).to_dict())
            else:
                # deduplicate audios
                audios = [audios[0]] # Just keep the best one

            # --- IMAGES ---
            if entry.get('thumbnail'):
                images.append(DownloadOption(
                    uid="thumb",
                    label="Original Cover",
                    url=entry['thumbnail'],
                    extension='jpg',
                    filesize_str="N/A",
                    format_type='image',
                    resolution=0,
                    sort_priority=40
                ).to_dict())

        return {'videos': videos, 'audios': audios, 'images': images}

    def process_download(self, url: str, format_id: str, mode: str) -> Optional[str]:
        """Downloads file to server."""
        is_cloud_ffmpeg = Utils.has_ffmpeg()

        try:
            # 1. Clean old files
            for f in glob.glob(f"{Config.DOWNLOAD_DIR}/*"):
                try:
                    os.remove(f)
                except Exception:
                    pass

            # 2. Setup Options
            tmpl = f"{Config.DOWNLOAD_DIR}/%(id)s.%(ext)s"
            
            # CRITICAL: Force IPv4 and Android Client to bypass 403/Empty File
            opts = {
                'quiet': True,
                'outtmpl': tmpl,
                'noplaylist': True,
                'geo_bypass': True,
                'source_address': '0.0.0.0',
                'extractor_args': {
                    'youtube': {
                        'player_client': ['android', 'ios']
                    }
                }
            }

            if mode == 'audio':
                # If FFmpeg exists, convert to MP3.
                if is_cloud_ffmpeg:
                    opts.update({
                        'format': 'bestaudio/best',
                        'postprocessors': [{
                            'key': 'FFmpegExtractAudio',
                            'preferredcodec': 'mp3'
                        }]
                    })
                else:
                    # Safe Mode for Local (No FFmpeg)
                    opts.update({'format': 'bestaudio/best'})
            else:
                # Video Logic
                if is_cloud_ffmpeg:
                    opts.update({
                        'format': f"{format_id}+bestaudio/best",
                        'merge_output_format': 'mp4'
                    })
                else:
                    opts.update({'format': format_id})

            # 3. Execute
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
                vid_id = info['id']
                files = glob.glob(f"{Config.DOWNLOAD_DIR}/{vid_id}.*")
                if files:
                    return files[0]
                return None

        except Exception as e:
            st.error(f"Processing Error: {e}")
            return None


# ==============================================================================
# 6. AI ENGINE
# ==============================================================================

class AIEngine:
    """Handles AI logic with smart fallback."""

    def __init__(self, key: Optional[str]):
        self.client = anthropic.Anthropic(api_key=key) if key else None

    @retry(stop=stop_after_attempt(2), wait=wait_fixed(1))
    def analyze(self, meta, mode, lang):
        """Analyzes video content using AI."""
        if not self.client:
            raise ValueError("API Key Missing")

        prompt = f"""
        Act as a {mode.value}. Analyze:
        Title: {meta.title}
        Desc: {meta.description[:1500]}
        Language: {lang}

        Return JSON:
        {{
            "summary": "String", "virality_score": 0-100,
            "sentiment": "String", "key_takeaways": ["str"],
            "seo_tags": ["str"], "blog_post": "markdown",
            "tweet_thread": ["str"]
        }}
        """

        models = [Config.MODEL_PRIMARY, Config.MODEL_FALLBACK]
        for m in models:
            try:
                msg = self.client.messages.create(
                    model=m,
                    max_tokens=2500,
                    temperature=0.5,
                    system="JSON Only",
                    messages=[{"role": "user", "content": prompt}]
                )
                res = Utils.clean_json_response(msg.content[0].text)
                if res:
                    return res
            except Exception as e:
                if m == models[-1]:
                    raise e
                continue
        raise Exception("All models failed")

    def chat(self, q, ctx, lang):
        """Chat with the video context."""
        if not self.client:
            return "API Key Missing"
        try:
            msg = self.client.messages.create(
                model=Config.MODEL_FALLBACK,
                max_tokens=1000,
                system=f"Ctx: {ctx[:2000]}. Lang: {lang}",
                messages=[{"role": "user", "content": q}]
            )
            return msg.content[0].text
        except Exception as e:
            return f"Error: {e}"


# ==============================================================================
# 7. UI MANAGER
# ==============================================================================

class UIManager:
    """Manages UI Rendering."""

    @staticmethod
    def inject_css():
        """Injects custom CSS."""
        st.markdown("""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
            .stApp {
                background-color: #050505;
                font-family: 'Outfit', sans-serif;
                color: #e4e4e7;
            }
            .metric-box {
                background: #161B22;
                border: 1px solid #30363D;
                border-radius: 8px;
                padding: 15px;
                text-align: center;
                margin-bottom: 10px;
            }
            .metric-val {
                font-size: 24px; font-weight: 700; color: #38bdf8;
            }
            .metric-lbl {
                font-size: 11px; text-transform: uppercase; color: #a1a1aa;
            }
            .dl-row {
                display: flex;
                justify-content: space-between;
                align-items: center;
                padding: 10px;
                border-bottom: 1px solid rgba(255,255,255,0.05);
            }
            .stButton>button {
                width: 100%;
                border-radius: 6px;
                background: #2563eb;
                color: white;
                border: none;
            }
        </style>""", unsafe_allow_html=True)

    @staticmethod
    def render_download_center(eng: MediaEngine, url: str, data: Dict):
        """Renders the download section."""
        st.markdown("#### ⬇️ Download Center")

        # Check cloud environment capability
        ffmpeg_ready = Utils.has_ffmpeg()
        if not ffmpeg_ready:
            st.caption(
                "⚠️ **Local Mode:** Video merging disabled. "
                "Showing compatible formats only."
            )
        else:
            st.caption("✅ **Cloud Mode:** High-Quality Processing Enabled.")

        t1, t2, t3 = st.tabs(["Video", "Audio", "Cover"])

        # VIDEO TAB
        with t1:
            if not data['videos']:
                st.info("No videos.")
            else:
                # Group by quality for cleaner UI
                opts = {
                    f"{v['label']} ({v['filesize_str']})": v['uid']
                    for v in data['videos']
                }
                sel = st.selectbox("Select Quality", list(opts.keys()))
                fmt_id = opts[sel]

                # Process Button
                if st.button("🚀 Process & Download Video", key="vid_dl"):
                    with st.spinner("Processing on Server..."):
                        f = eng.process_download(url, fmt_id, 'video')
                        if f:
                            with open(f, "rb") as file:
                                st.download_button(
                                    label="💾 Save MP4",
                                    data=file,
                                    file_name=os.path.basename(f),
                                    mime="video/mp4",
                                    type="primary"
                                )

        # AUDIO TAB
        with t2:
            if not data['audios']:
                st.info("No audio found.")
            else:
                st.info("Best available audio track.")
                if st.button("🎵 Prepare Audio", key="aud_btn"):
                    with st.spinner("Processing..."):
                        f = eng.process_download(url, 'bestaudio', 'audio')
                        if f:
                            # Check extension
                            mime = "audio/mpeg" if f.endswith(".mp3") else "audio/mp4"
                            with open(f, "rb") as file:
                                st.download_button(
                                    label="💾 Save Audio",
                                    data=file,
                                    file_name=os.path.basename(f),
                                    mime=mime,
                                    type="primary"
                                )

        # IMAGE TAB
        with t3:
            if data['images']:
                i = data['images'][0]
                st.image(i['url'], width=300)
                try:
                    r = requests.get(i['url'], timeout=5)
                    st.download_button(
                        "💾 Save Cover",
                        r.content,
                        "cover.jpg",
                        "image/jpeg"
                    )
                except Exception:
                    st.error("Image load failed")

    @staticmethod
    def render_dashboard(meta, data, ai_res, ai_eng, med_eng, lang):
        """Renders the main results."""
        c1, c2 = st.columns([1, 1.2], gap="large")

        with c1:
            with st.container(border=True):
                st.video(meta.url)
                st.markdown(f"### {meta.title}")
                st.caption(
                    f"{meta.uploader} • {Utils.format_number(meta.view_count)} views"
                )
                st.divider()
                UIManager.render_download_center(med_eng, meta.url, data)

        with c2:
            with st.container(border=True):
                st.subheader(f"🧠 Analysis ({lang})")
                if not ai_res:
                    st.info("Analyzing...")
                elif "error" in ai_res:
                    st.error(ai_res['error'])
                else:
                    sc = ai_res.get('virality_score', 0)
                    st.markdown(
                        f"""
                        <div class="metric-grid">
                            <div class="metric-box">
                                <div class="metric-val">{sc}</div>
                                <div class="metric-lbl">Viral Score</div>
                            </div>
                            <div class="metric-box">
                                <div class="metric-val">{ai_res.get('sentiment', 'N/A')[:6]}</div>
                                <div class="metric-lbl">Mood</div>
                            </div>
                            <div class="metric-box">
                                <div class="metric-val">{len(ai_res.get('seo_tags', []))}</div>
                                <div class="metric-lbl">Tags</div>
                            </div>
                        </div>""",
                        unsafe_allow_html=True
                    )

                    t1, t2, t3 = st.tabs(["Key Points", "Social", "Chat"])
                    with t1:
                        for k in ai_res.get('key_takeaways', []):
                            st.info(k)
                        st.text_area(
                            "Blog",
                            ai_res.get('blog_post', ''),
                            height=150
                        )
                    with t2:
                        for t in ai_res.get('tweet_thread', []):
                            st.success(t)
                    with t3:
                        if "chat" not in st.session_state:
                            st.session_state.chat = []
                        for r, m in st.session_state.chat:
                            st.chat_message(r).write(m)
                        
                        q = st.chat_input()
                        if q:
                            st.session_state.chat.append(("user", q))
                            st.chat_message("user").write(q)
                            ans = ai_eng.chat(q, meta.description, lang)
                            st.session_state.chat.append(("assistant", ans))
                            st.chat_message("assistant").write(ans)


# ==============================================================================
# 8. APP ENTRY
# ==============================================================================

class SaveIQApp:
    """Main Application Entry Point."""

    def __init__(self):
        self.media = MediaEngine()
        self.history = HistoryManager()
        if 'data' not in st.session_state:
            st.session_state.data = {'meta': None, 'dl': None, 'ai': None}

    def run(self):
        """Runs the application."""
        st.set_page_config(page_title=Config.APP_NAME, layout="wide")
        UIManager.inject_css()

        with st.sidebar:
            st.title(Config.APP_NAME)
            key = os.getenv("ANTHROPIC_API_KEY")
            if key:
                st.success("Online")
            else:
                st.error("Offline")
            mode = st.selectbox(
                "Mode",
                list(AIAnalysisMode),
                format_func=lambda x: x.value
            )
            lang = st.selectbox(
                "Lang",
                ["🇺🇸 English", "🇪🇸 Spanish", "🇫🇷 French", "🇮🇳 Hindi"]
            )
            st.caption("History")
            for h in self.history.load_history()[:5]:
                st.text(f"• {h['title'][:20]}...")

        ai = AIEngine(key)
        st.title(Config.APP_NAME)

        c1, c2 = st.columns([3, 1])
        with c1:
            url = st.text_input(
                "URL",
                placeholder="Link here...",
                label_visibility="collapsed"
            )
        with c2:
            btn = st.button("🚀 Analyze", use_container_width=True)

        if btn and url:
            with st.spinner("Processing..."):
                meta = self.media.fetch_metadata(url)
                if meta:
                    self.history.save_item(meta)
                    dl = self.media.get_formats(url)
                    st.session_state.data.update({
                        'meta': meta,
                        'dl': dl,
                        'ai': None
                    })
                    st.session_state.chat = []
                    if key:
                        try:
                            res = ai.analyze(
                                meta, mode, lang.split(" ")[1]
                            )
                            st.session_state.data['ai'] = res
                        except Exception as e:
                            st.session_state.data['ai'] = {'error': str(e)}

        d = st.session_state.data
        if d['meta']:
            UIManager.render_dashboard(
                d['meta'],
                d['dl'],
                d['ai'],
                ai,
                self.media,
                lang.split(" ")[1]
            )


if __name__ == "__main__":
    SaveIQApp().run()