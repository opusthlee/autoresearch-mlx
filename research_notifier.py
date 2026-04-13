import time
import subprocess
import os
import re

LOG_FILE = "research_parallel.log"
RESULTS_FILE = "results.tsv"
INTERVAL = 7200  # 2 hours

def send_notification(title, message):
    script = f'display notification "{message}" with title "{title}"'
    subprocess.run(["osascript", "-e", script])

def get_latest_results_summary():
    if not os.path.exists(RESULTS_FILE):
        return "No results.tsv"
    try:
        with open(RESULTS_FILE, "r") as f:
            lines = f.readlines()
            if len(lines) <= 1:
                return "Baseline only"
            last_line = lines[-1].strip().split("\t")
            if len(last_line) >= 5:
                # commit, bpb, mem, status, desc
                return f"Last: {last_line[1]} ({last_line[3]}) - {last_line[4]}"
    except:
        pass
    return "Results read error"

def get_latest_status():
    if not os.path.exists(LOG_FILE):
        return "Log not found."
    
    try:
        with open(LOG_FILE, "r") as f:
            lines = f.readlines()[-10:]
        
        for line in reversed(lines):
            match = re.search(r"step (\d+) \((\d+\.\d+)%\) \| loss: (\d+\.\d+)", line)
            if match:
                step, pct, loss = match.groups()
                return f"Step: {step} ({pct}%), Loss: {loss}"
        
        return "Log active but no pct yet."
    except Exception as e:
        return f"Error: {str(e)}"

def main():
    print(f"Notifier started. {INTERVAL}s interval.")
    while True:
        status = get_latest_status()
        summary = get_latest_results_summary()
        msg = f"{status}\n{summary}"
        send_notification("Autoresearch Opt Progress", msg)
        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()
