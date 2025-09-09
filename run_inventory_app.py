import subprocess
import sys
import os

def run_streamlit_app():
    """Run the Streamlit inventory app"""
    try:
        # Get the directory of this script
        script_dir = os.path.dirname(os.path.abspath(__file__))
        app_path = os.path.join(script_dir, "inventory_app.py")
        
        print("🚀 Starting Inventory Management Agent...")
        print(f"📁 App location: {app_path}")
        print("🌐 Opening in your default browser...")
        
        # Run streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", app_path,
            "--server.headless", "false",
            "--server.port", "8501",
            "--browser.gatherUsageStats", "false"
        ])
        
    except KeyboardInterrupt:
        print("\n👋 Inventory app stopped by user")
    except Exception as e:
        print(f"❌ Error running app: {e}")

if __name__ == "__main__":
    run_streamlit_app()
