from datetime import datetime
import os

DIARY_FILE = os.path.join("data", "zerocool_diary.txt")

def log_diary(entry):
    if not os.path.exists("data"):
        os.makedirs("data")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(DIARY_FILE, "a", encoding='utf-8') as f:
        f.write(f"[{timestamp}] {entry}\n")
