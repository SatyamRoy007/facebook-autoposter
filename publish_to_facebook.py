"""
Facebook Page Auto-Poster for AkhandBharat2.0
-------------------------------------------
Publishes 2 Startup & Innovation posts daily (09:00 AM & 05:30 PM) for 1 year (730 posts).
  - Morning (09:00 AM): Visual Startup & Innovation Framework card via /{page_id}/photos
  - Evening (05:30 PM): Founder & Innovation Story via /{page_id}/feed
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta, timezone

import requests

from render_startup_cards import render_startup_card

DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_FILE = os.path.join(DIR, "posts_database.json")
CREDS_FILE = os.path.join(DIR, "credentials.json")
HISTORY_FILE = os.path.join(DIR, "published_history.json")
LOG_FILE = os.path.join(DIR, "posting_log.txt")

DEFAULT_PAGE_ID = "262296046978291"
DEFAULT_PAGE_NAME = "AkhandBharat2.0"
API_BASE = "https://graph.facebook.com/v21.0"
IST = timezone(timedelta(hours=5, minutes=30))


def log(msg: str):
    ts = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S IST")
    line = f"[{ts}] {msg}"
    print(line)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def load_credentials() -> dict:
    creds = {}
    if os.path.exists(CREDS_FILE):
        with open(CREDS_FILE, "r", encoding="utf-8") as f:
            creds = json.load(f)
    return {
        "page_id": os.environ.get("FB_PAGE_ID") or creds.get("page_id") or DEFAULT_PAGE_ID,
        "page_name": creds.get("page_name") or DEFAULT_PAGE_NAME,
        "page_access_token": os.environ.get("FB_PAGE_ACCESS_TOKEN") or creds.get("page_access_token", ""),
    }


def load_history() -> list:
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []


def save_history(record: dict):
    history = load_history()
    history.append(record)
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


def get_next_post(slot_override: str | None = None) -> dict | None:
    with open(DATABASE_FILE, "r", encoding="utf-8") as f:
        posts = json.load(f)
    published_ids = {h["id"] for h in load_history()}

    now = datetime.now(IST)
    today_str = now.strftime("%Y-%m-%d")
    target_slot = slot_override.lower() if slot_override else ("morning" if now.hour < 14 else "evening")

    # Priority 1: Today's matching slot
    for p in posts:
        if p["id"] not in published_ids and p["date"] == today_str and p["slot_key"] == target_slot:
            return p

    # Priority 2: Earliest unposted matching slot
    for p in posts:
        if p["id"] not in published_ids and p["slot_key"] == target_slot:
            return p

    # Priority 3: Any remaining unposted
    for p in posts:
        if p["id"] not in published_ids:
            return p

    return None


def publish_to_page(page_id: str, page_token: str, post: dict, image_path: str | None) -> dict:
    if post["media_type"] == "PHOTO" and image_path and os.path.exists(image_path):
        url = f"{API_BASE}/{page_id}/photos"
        with open(image_path, "rb") as img_f:
            resp = requests.post(
                url,
                data={"message": post["full_text"], "access_token": page_token},
                files={"source": img_f},
                timeout=45,
            )
    else:
        url = f"{API_BASE}/{page_id}/feed"
        resp = requests.post(
            url,
            data={"message": post["full_text"], "access_token": page_token},
            timeout=30,
        )

    data = resp.json()
    if not resp.ok or "error" in data:
        raise RuntimeError(json.dumps(data))
    return data


def main():
    parser = argparse.ArgumentParser(description="Facebook Page Auto-Poster (AkhandBharat2.0)")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--slot", choices=["morning", "evening"])
    args = parser.parse_args()

    creds = load_credentials()
    post = get_next_post(slot_override=args.slot)
    if not post:
        log("All 730 scheduled Facebook Page posts have been published!")
        return

    image_path = None
    if post.get("media_type") == "PHOTO":
        image_path = render_startup_card(post, page_name=creds["page_name"])

    log("=" * 64)
    log(f"Page: {creds['page_name']} ({creds['page_id']}) | ID={post['id']} | Day {post['day_number']} | {post['slot']}")
    log(f"Pillar: {post['pillar']} | Topic: {post['topic']}")
    if image_path:
        log(f"Visual Card: {os.path.basename(image_path)}")
    log("-" * 50)
    log(post["full_text"])
    log("-" * 50)

    if args.dry_run:
        log("[DRY RUN] Completed without publishing.")
        return

    if not creds["page_access_token"]:
        log("[SETUP REQUIRED] Missing 'page_access_token' in credentials.json. Run auth_helper.py first.")
        sys.exit(1)

    try:
        res = publish_to_page(creds["page_id"], creds["page_access_token"], post, image_path)
        log(f"Published live to {creds['page_name']}! Response: {json.dumps(res)}")
        save_history({
            "id": post["id"],
            "published_at": datetime.now(IST).isoformat(),
            "page_id": creds["page_id"],
            "page_name": creds["page_name"],
            "topic": post["topic"],
            "slot": post["slot"],
            "response": res,
        })
    except Exception as exc:
        log(f"Failed to publish {post['id']}: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
