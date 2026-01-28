import streamlit as st
from ..core.config import config

def render_header():
    """Renders a beautiful, structured header area."""
    st.markdown(f'''
        <div class="header-container">
            <h1 class="app-title">{config.APP_NAME}</h1>
            <div class="app-subtitle">The Ultimate AI-Powered Media Suite</div>
        </div>
    ''', unsafe_allow_html=True)

def render_sidebar():
    # This element is now mostly handled in app.py directly for simplicity, 
    # but we keep this function if we want to add specific widgets later.
    pass


def render_video_card(info):
    if not info:
        return
        
    st.markdown(f"""
        <div class="video-meta-card">
            <div style="display: flex; gap: 20px; flex-wrap: wrap;">
                <div style="flex: 1; min-width: 300px;">
                    <img src="{info.get('thumbnail')}" style="width: 100%; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.2);">
                </div>
                <div style="flex: 2; min-width: 300px; display: flex; flex-direction: column; justify-content: center;">
                    <h3 style="margin-top: 0; font-size: 1.5rem; line-height: 1.3;">{info.get('title')}</h3>
                    <div style="display: flex; gap: 15px; margin: 10px 0; color: #94a3b8; font-size: 0.9rem;">
                        <span>👤 {info.get('uploader')}</span>
                        <span>•</span>
                        <span>👁️ {info.get('view_count', 0):,} views</span>
                        <span>•</span>
                        <span>⏱️ {info.get('duration')}s</span>
                    </div>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

def render_footer():
    st.markdown("""
        <div style="margin-top: 4rem; text-align: center; color: #64748b; font-size: 0.8rem; padding: 2rem;">
            SaveIQ • v1.0.0
        </div>
    """, unsafe_allow_html=True)
