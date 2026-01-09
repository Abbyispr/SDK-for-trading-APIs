import subprocess
import time
import sys
import os

def run_all():
    print("🚀 [Launcher] Starting Backend Server on Port 5001...")
    
    # Start the backend as a background process
    backend_process = subprocess.Popen(
        [sys.executable, "-m", "backend.app"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    # Wait a moment for it to initialize
    time.sleep(3)
    
    # Check if it crashed immediately
    if backend_process.poll() is not None:
        print("❌ [Error] Backend failed to start. Output:")
        print(backend_process.stderr.read())
        return

    print("✅ [Launcher] Backend is running. Starting Demo Script...\n")
    
    try:
        # Open the Web Dashboard (Frontend)
        frontend_path = os.path.abspath("frontend/index.html")
        print(f"🌐 [Launcher] Opening Web Dashboard: {frontend_path}")
        if sys.platform == "win32":
            os.startfile(frontend_path)
        
        # Run the demo script and wait for it to finish
        subprocess.run([sys.executable, "examples/demo.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ [Error] Demo script failed: {e}")
    finally:
        print("\n🛑 [Launcher] Shutting down Backend Server...")
        backend_process.terminate()
        backend_process.wait()
        print("Done.")

if __name__ == "__main__":
    run_all()
