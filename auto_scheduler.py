import time
import subprocess

print("NASA FIRMS Auto-Sync started... (Press Ctrl+C to stop)")
while True:
    print(f"\n[SYNC] Fetching latest NASA FIRMS data at {time.strftime('%Y-%m-%d %H:%M:%S')}...")
    subprocess.run(["py", "run_all.py"])
    print("Waiting 1 hour for the next satellite pass...")
    time.sleep(3600)  # Menunggu 3600 detik (1 jam)