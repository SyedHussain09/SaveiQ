import os
import yt_dlp
from typing import Dict, Any, Optional, Callable
from .config import config
from .logger import get_logger

logger = get_logger(__name__)

class MediaDownloader:
    def __init__(self):
        self.download_path = config.DOWNLOADS_DIR
        self.temp_path = config.TEMP_DIR

    def get_info(self, url: str) -> Dict[str, Any]:
        """Fetches metadata for the given URL without downloading."""
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': True,
        }
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                return info
        except Exception as e:
            logger.error(f"Error fetching metadata for {url}: {e}")
            raise Exception(f"Failed to fetch metadata: {str(e)}")

    def download_video(self, url: str, options: Dict[str, Any], progress_hook: Optional[Callable] = None) -> Dict[str, Any]:
        """
        Downloads video based on options.
        options: {
            'format': 'mp4'/'mp3',
            'quality': 'best'/'worst',
            'extract_audio': bool
        }
        """
        output_template = os.path.join(self.temp_path, f'%(title)s_%(id)s.%(ext)s')

        ydl_opts = {
            'outtmpl': output_template,
            'progress_hooks': [progress_hook] if progress_hook else [],
            'quiet': True,
            'no_warnings': True,
        }

        if options.get('extract_audio'):
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            })
        else:
            # Video format selection
            if options.get('quality') == 'best':
                ydl_opts['format'] = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'
            else:
                ydl_opts['format'] = 'worstvideo[ext=mp4]+worstaudio[ext=m4a]/worst[ext=mp4]/worst'
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)
                
                # If audio conversion happened, the extension might differ
                if options.get('extract_audio'):
                    filename = os.path.splitext(filename)[0] + '.mp3'
                
                return {
                    'status': 'success',
                    'filepath': filename,
                    'title': info.get('title'),
                    'duration': info.get('duration'),
                    'thumbnail': info.get('thumbnail'),
                    'uploader': info.get('uploader'),
                    'description': info.get('description'),
                    'view_count': info.get('view_count'),
                    'like_count': info.get('like_count'),
                    'comment_count': info.get('comment_count'),
                    'original_url': url
                }
        except Exception as e:
            logger.error(f"Download failed: {e}")
            raise Exception(f"Download failed: {str(e)}")

    def get_formats(self, url: str) -> list:
        """Returns available formats for the URL."""
        try:
            with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
                info = ydl.extract_info(url, download=False)
                formats = info.get('formats', [])
                # Filter and format for UI
                video_formats = [
                    f for f in formats 
                    if f.get('vcodec') != 'none' and f.get('ext') == 'mp4'
                ]
                return video_formats
        except Exception as e:
            logger.error(f"Error fetching formats: {e}")
            return []

downloader = MediaDownloader()
