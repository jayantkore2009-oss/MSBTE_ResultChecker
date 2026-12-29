import os
import json
import hashlib
import requests
from bs4 import BeautifulSoup

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

URLS = [
    "https://msbte.ac.in/",
    "https://result.msbte.ac.in/"
]

HASH_FILE = "hashes.json"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

def send_telegram_alert(message):
    if not BOT_TOKEN or not CHAT_ID:
        print("BOT_TOKEN ya CHAT_ID missing hai!")
        return
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message}
    try:
        r = requests.post(url, data=payload, timeout=15)
        print("Telegram status:", r.status_code)
    except Exception as e:
        print("Telegram error:", e)

def get_page_hash(url):
    try:
        response = requests.get(url, headers=headers, timeout=20)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        for tag in soup(["script", "style", "meta", "noscript"]):
            tag.decompose()
        clean_text = " ".join(soup.get_text().split())
        return hashlib.md5(clean_text.encode("utf-8")).hexdigest()
    except Exception as e:
        print(f"Error checking {url}: {e}")
        return None

def load_hashes():
    if os.path.exists(HASH_FILE):
        with open(HASH_FILE, "r") as f:
            return json.load(f)
    return {}

def save_hashes(data):
    with open(HASH_FILE, "w") as f:
        json.dump(data, f, indent=2)

last_hashes = load_hashes()
updated = False

for url in URLS:
    current_hash = get_page_hash(url)
    if not current_hash:
        continue

    if url not in last_hashes:
        last_hashes[url] = current_hash
        updated = True
        print(f"Initial snapshot saved for {url}")
    elif last_hashes[url] != current_hash:
        msg = f"🚨 MSBTE Update Alert!\nNaya update detect hua hai:\n{url}"
        send_telegram_alert(msg)
        last_hashes[url] = current_hash
        updated = True
        print(f"UPDATE DETECTED on {url}!")
    else:
        print(f"No change: {url}")

if updated:
    save_hashes(last_hashes)