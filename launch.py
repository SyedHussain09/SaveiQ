import os
import sys
import subprocess
import importlib.util

REQUIRED = ["streamlit", "yt_dlp", "anthropic", "python-dotenv", "requests", "tenacity"]

def check_install(package):
    """Checks if a package is installed, installs if missing."""
    spec = importlib.util.find_spec(package)
    if spec is None:
        print(f"📦 Installing {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package, "--quiet"])
        return False
    return True

def main():
    print("🚀 Initializing SaveIQ Environment...")
    
    # Check dependencies
    needs_restart = False
    for pkg in REQUIRED:
        if not check_install(pkg):
            needs_restart = True
            
    if needs_restart:
        print("✅ Dependencies installed. Restarting...")
        # Restart script to load new packages
        os.execv(sys.executable, [sys.executable] + sys.argv)

    # Launch Streamlit
    print("✨ Launching Application...")
    app_path = os.path.join(os.path.dirname(__file__), "app.py")
    cmd = [sys.executable, "-m", "streamlit", "run", app_path]
    subprocess.call(cmd)

if __name__ == "__main__":
    main()