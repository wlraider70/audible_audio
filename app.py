import os
import re
import requests
from flask import Flask, jsonify
from datetime import datetime, timedelta

app = Flask(__name__)

MAX_HOURS = int(os.getenv("MAX_HOURS", 15))
BILLING_DAY = int(os.getenv("BILLING_DAY", 1))
COOKIE_STRING = os.getenv("COOKIE_STRING", "")

SESSION = requests.Session()

def load_cookies_once():
    cookies = {}
    for item in COOKIE_STRING.split("; "):
        if "=" in item:
            k, v = item.split("=", 1)
            cookies[k] = v
    SESSION.cookies.update(cookies)

def fetch_remaining_hours():
    url = "https://www.spotify.com/us/account/audiobook-listening-time/"
    headers = {"User-Agent": "Mozilla/5.0"}

    r = SESSION.get(url, headers=headers, timeout=20)

    if r.status_code != 200 or "login" in r.url.lower():
        return None

    match = re.search(r'(\d+\.?\d*)\s*hours?', r.text, re.IGNORECASE)
    if match:
        return float(match.group(1))

    return None

def calculate(remaining):
    used = MAX_HOURS - remaining

    today = datetime.now()
    reset = today.replace(day=BILLING_DAY)

    if today.day >= BILLING_DAY:
        reset = (reset + timedelta(days=32)).replace(day=BILLING_DAY)

    days_left = (reset - today).days
    percent = (used / MAX_HOURS) * 100

    return {
        "hours_used": round(used, 2),
        "hours_remaining": remaining,
        "usage_percent": round(percent, 1),
        "days_until_reset": days_left
    }

@app.route("/")
def index():
    remaining = fetch_remaining_hours()
    if remaining is None:
        return jsonify({"error": "auth_failed"}), 500
    return jsonify(calculate(remaining))

if __name__ == "__main__":
    load_cookies_once()
    app.run(host="0.0.0.0", port=8099)
