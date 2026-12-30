import json
import os
import requests
from bs4 import BeautifulSoup

# Apna Telegram Bot Token aur Chat ID yahan daalo
BOT_TOKEN = os.environ.get("BOT_TOKEN", "TUMHARA_BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID", "TUMHARA_CHAT_ID")

URLS = [
    "https://msbte.ac.in/",
    "https://result.msbte.ac.in/",
]

SNAPSHOT_FILE = "snapshots.json"
HEADERS = {"User-Agent": "Mozilla/5.0"}

# Agar inme se koi word naye update mein hua, to message mein highlight hoga
KEYWORDS = ["winter 2026", "w-26", "w26", "result", "declared", "diploma"]


def send_telegram(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message,
        "disable_web_page_preview": True,
    }
    try:
        requests.post(url, data=payload, timeout=15)
    except Exception as e:
        print(f"Telegram error: {e}")


def fetch_lines(url):
    res = requests.get(url, headers=HEADERS, timeout=20, verify=False)
    res.raise_for_status()
    soup = BeautifulSoup(res.text, "html.parser")

    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    text = soup.get_text(separator="\n")
    lines = []
    for line in text.splitlines():
        clean = " ".join(line.split())
        if len(clean) >= 4:  # chhote noise/symbols ignore karne ke liye
            lines.append(clean)
    return list(dict.fromkeys(lines))  # duplicate lines hatao


def load_snapshots():
    if os.path.exists(SNAPSHOT_FILE):
        with open(SNAPSHOT_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_snapshots(data):
    with open(SNAPSHOT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def main():
    old_data = load_snapshots()
    new_data = dict(old_data)
    updated = False

    for url in URLS:
        try:
            current_lines = fetch_lines(url)
        except Exception as e:
            print(f"Error fetching {url}: {e}")
            continue

        if url not in old_data:
            print(f"First snapshot saved for {url}")
            new_data[url] = current_lines
            updated = True
            continue

        old_set = set(old_data[url])
        added_lines = [line for line in current_lines if line not in old_set]

        if added_lines:
            print(f"UPDATE DETECTED on {url}: {len(added_lines)} new lines")
            preview = added_lines[:15]  # max 15 nayi lines
            joined_lower = " ".join(added_lines).lower()
            is_result_alert = any(kw in joined_lower for kw in KEYWORDS)

            header = "🚨 MSBTE RESULT / BIG UPDATE!" if is_result_alert else "🔔 MSBTE Website Update!"
            body = "\n".join(f"• {line}" for line in preview)
            if len(added_lines) > 15:
                body += f"\n...aur {len(added_lines) - 15} aur lines."

            msg = f"{header}\n\n🌐 {url}\n\n📝 Naya kya add hua:\n{body}"
            send_telegram(msg)

            new_data[url] = current_lines
            updated = True
        else:
            print(f"No change: {url}")

    if updated:
        save_snapshots(new_data)


if __name__ == "__main__":
    requests.packages.urllib3.disable_warnings()
    main()