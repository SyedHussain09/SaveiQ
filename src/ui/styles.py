from ..core.config import config

def get_css():
    return f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');
        
        :root {{
            --primary-color: #3b82f6;
            --secondary-color: #8b5cf6;
            --bg-dark: #0f172a;
            --bg-card: rgba(30, 41, 59, 0.5);
            --border-color: rgba(148, 163, 184, 0.1);
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
        }}

        /* General Background */
        .stApp {{
            background-color: #0e1117;
            font-family: 'Plus Jakarta Sans', sans-serif;
            color: #ffffff;
        }}

        /* Typography */
        h1, h2, h3, h4, h5, h6 {{
            color: #ffffff !important;
            font-weight: 700;
        }}
        
        /* Modern Header */
        .header-container {{
            padding: 3rem 1rem;
            text-align: center;
            background: radial-gradient(circle, rgba(59,130,246,0.15) 0%, rgba(14,17,23,0) 70%);
            border-bottom: 1px solid #1f2937;
            margin-bottom: 2rem;
            border-radius: 0 0 2rem 2rem;
        }}
        
        .app-title {{
            font-size: 3.5rem;
            font-weight: 800;
            background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.5rem;
            text-shadow: 0 0 30px rgba(96, 165, 250, 0.3);
        }}
        
        .app-subtitle {{
            font-size: 1.2rem;
            color: #94a3b8;
            font-weight: 400;
            max-width: 600px;
            margin: 0 auto;
        }}
            color: var(--text-secondary);
            font-size: 1rem;
            font-weight: 500;
            margin-top: 0.5rem;
        }}

        /* Buttons - Modern Glassy */
        .stButton>button {{
            background: linear-gradient(to bottom right, #3b82f6, #2563eb);
            color: white;
            border: 1px solid rgba(255,255,255,0.1);
            padding: 0.6rem 1.5rem;
            font-weight: 600;
            border-radius: 10px;
            transition: all 0.2s ease;
            box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
        }}
        .stButton>button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 6px 16px rgba(59, 130, 246, 0.5);
            background: linear-gradient(to bottom right, #2563eb, #1d4ed8);
        }}

        /* Inputs & Text Areas */
        .stTextInput>div>div>input, .stTextArea>div>div>textarea {{
            background-color: var(--bg-card) !important;
            color: var(--text-primary) !important;
            border: 1px solid var(--border-color) !important;
            border-radius: 10px;
            padding: 10px;
        }}
        .stTextInput>div>div>input:focus, .stTextArea>div>div>textarea:focus {{
            border-color: var(--primary-color) !important;
            box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.2) !important;
        }}

        /* Cards & Containers */
        [data-testid="stExpander"], .custom-card {{
            background-color: var(--bg-card);
            border: 1px solid var(--border-color);
            border-radius: 16px;
            overflow: hidden;
        }}
        
        .stTabs [data-testid="stMarkdownContainer"] p {{
            font-size: 1.1rem;
            font-weight: 600;
        }}
        
        /* Video Card Styling */
        .video-meta-card {{
            padding: 20px;
            background: rgba(255, 255, 255, 0.03);
            border-radius: 12px;
            border: 1px solid rgba(255, 255, 255, 0.05);
            margin-top: 10px;
        }}

        /* Sidebar Beautification */
        section[data-testid="stSidebar"] {{
            background-color: #0b1120;
            border-right: 1px solid rgba(255, 255, 255, 0.05);
        }}
        
        /* Remove top padding */
        .block-container {{
            padding-top: 2rem;
        }}
    </style>
    """
