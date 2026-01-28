import os
import streamlit as st
from dataclasses import dataclass
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

@dataclass
class AppConfig:
    APP_NAME: str = "SaveIQ"
    VERSION: str = "1.0.0"
    AUTHOR: str = "Syed Sajjad Hussain"
    COPYRIGHT_YEAR: int = 2026
    
    # Paths
    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    DATA_DIR: str = os.path.join(BASE_DIR, "data")
    TEMP_DIR: str = os.path.join(BASE_DIR, "temp")
    DOWNLOADS_DIR: str = os.path.join(BASE_DIR, "downloads")
    
    # AI Settings
    # Precise Model ID as requested by the user
    AI_MODEL: str = "anthropic/claude-sonnet-4-20250514"
    
    # Secrets
    ANTHROPIC_API_KEY: Optional[str] = os.getenv("ANTHROPIC_API_KEY")
    PAYPAL_ID: str = "Hussain07"
    
    # UI Settings
    THEME_COLOR_PRIMARY: str = "#00d2ff"
    THEME_COLOR_SECONDARY: str = "#28a745"
    
    def __post_init__(self):
        os.makedirs(self.DATA_DIR, exist_ok=True)
        os.makedirs(self.TEMP_DIR, exist_ok=True)
        os.makedirs(self.DOWNLOADS_DIR, exist_ok=True)

config = AppConfig()
