import subprocess
import sys
import time
import os

def start_server():
    print("🚀 [Server] Starting Persistent Trading Backend on Port 5001...")
    print("💡 [Note] Keep this window open to use the Web Dashboard.")
    
    # Open the dashboard in browser
    frontend_path = os.path.abspath("frontend/index.html")
    if sys.platform == "win32":
        os.startfile(frontend_path)
    
    # Run server in the foreground so it stays alive
    try:
        subprocess.run([sys.executable, "-m", "backend.app"])
    except KeyboardInterrupt:
        print("\n🛑 [Server] Manual shutdown requested.")

if __name__ == "__main__":
    start_server()
