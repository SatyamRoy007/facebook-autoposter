"""
1-Year Startup & Innovation Calendar Generator for AkhandBharat2.0 (SEO Edition)
-------------------------------------------------------------------------------
Generates 365 days x 2 posts/day = 730 SEO-optimized Facebook Page posts:
  - Morning (09:00 AM): Startup & Innovation Frameworks (with 1080x1080 blueprint card)
  - Evening (05:30 PM): Founder Stories, Pivots & Innovation Lessons
"""

import argparse
import csv
import json
import os
from datetime import datetime, timedelta, timezone

from startup_catalogs import EVENING_INNOVATION_STORIES, MORNING_STARTUP_CATALOG

DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(DIR, "posts_database.json")
CSV_FILE = os.path.join(DIR, "schedule_ready.csv")
IST = timezone(timedelta(hours=5, minutes=30))

MORNING_ANGLES = [
    "2026 Playbook", "India Scale Edition", "Zero-to-One Blueprint",
    "Founder Field Guide", "Deep-Dive Breakdown", "Execution Checklist",
    "Architecture & GTM", "Unit Economics Lens", "Global Market View",
    "Operator Notes", "Next-Gen Stack", "Builder Brief",
]

EVENING_ANGLES = [
    "Founder Reflections", "Real-World Lesson", "Behind the Scenes",
    "Hard-Won Truths", "Growth Mindset", "Startup Culture",
    "Strategic Pivot", "Builder Wisdom", "Scale-Up Reality",
    "Leadership Note", "Arena Lessons", "Long-Game Perspective",
]

FB_TAG_SETS = [
    "#StartupIndia #IndianStartups #TechInnovation #Founders #AkhandBharat",
    "#AIStartups #DeepTech #BuildInIndia #Entrepreneurship #Innovation",
    "#SaaSIndia #StartupGrowth #BusinessStrategy #DigitalIndia #FutureTech",
    "#FounderMindset #ZeroToOne #TechLeadership #StartupEcosystem #AkhandBharat",
]


def generate_calendar(start_date_str: str, total_days: int) -> list:
    start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
    posts = []

    for d in range(total_days):
        cur_date = start_date + timedelta(days=d)
        date_str = cur_date.strftime("%Y-%m-%d")
        day_num = d + 1

        # Morning Slot (09:00 AM) — Visual Startup Framework Card + SEO Headline
        bm = MORNING_STARTUP_CATALOG[d % len(MORNING_STARTUP_CATALOG)]
        m_cycle = d // len(MORNING_STARTUP_CATALOG)
        m_angle = MORNING_ANGLES[d % len(MORNING_ANGLES)]
        m_topic = bm[1] if m_cycle == 0 else f"{bm[1]} — {m_angle}"
        m_tags = FB_TAG_SETS[d % len(FB_TAG_SETS)]
        m_id = f"fb_m_{day_num:03d}"

        m_full = (
            f"{m_topic} | {bm[0]}\n\n"
            f"{bm[2]}\n\n"
            f"{bm[3]}\n\n"
            f"{bm[4]}\n\n"
            f"Follow AkhandBharat2.0 for daily Startup & Innovation insights.\n\n"
            f"{m_tags}"
        )

        posts.append({
            "id": m_id,
            "day_number": day_num,
            "date": date_str,
            "time": "09:00 AM",
            "slot": "Morning (Startup & Innovation Framework)",
            "slot_key": "morning",
            "pillar": bm[0],
            "topic": m_topic,
            "hook": bm[2],
            "full_text": m_full,
            "hashtags": m_tags,
            "media_type": "PHOTO",
            "image_file": f"images/{m_id}.png",
        })

        # Evening Slot (05:30 PM) — Founder & Innovation Narrative + SEO Headline
        be = EVENING_INNOVATION_STORIES[(d * 3 + 1) % len(EVENING_INNOVATION_STORIES)]
        e_cycle = d // len(EVENING_INNOVATION_STORIES)
        e_angle = EVENING_ANGLES[(d * 5 + 2) % len(EVENING_ANGLES)]
        e_topic = be[1] if e_cycle == 0 else f"{be[1]} — {e_angle}"
        e_tags = FB_TAG_SETS[(d + 2) % len(FB_TAG_SETS)]
        e_id = f"fb_e_{day_num:03d}"

        e_full = (
            f"{e_topic} | {be[0]}\n\n"
            f"{be[2]}\n\n"
            f"{be[3]}\n\n"
            f"{be[4]}\n\n"
            f"Follow AkhandBharat2.0 for daily founder stories & Indian tech innovation.\n\n"
            f"{e_tags}"
        )

        posts.append({
            "id": e_id,
            "day_number": day_num,
            "date": date_str,
            "time": "05:30 PM",
            "slot": "Evening (Founder & Innovation Story)",
            "slot_key": "evening",
            "pillar": be[0],
            "topic": e_topic,
            "hook": be[2],
            "full_text": e_full,
            "hashtags": e_tags,
            "media_type": "TEXT",
            "image_file": "",
        })

    return posts


def main():
    parser = argparse.ArgumentParser(description="Generate 1-Year Startup & Innovation Facebook Page Calendar.")
    parser.add_argument("--days", type=int, default=365, help="Number of days (default: 365 = 730 posts)")
    parser.add_argument("--start-date", type=str, default=datetime.now(IST).strftime("%Y-%m-%d"), help="YYYY-MM-DD")
    args = parser.parse_args()

    posts = generate_calendar(args.start_date, args.days)

    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(posts, f, indent=2, ensure_ascii=False)

    with open(CSV_FILE, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Day", "Date", "Time", "Slot", "Pillar", "MediaType", "Topic", "FullText", "Hashtags"])
        for p in posts:
            writer.writerow([
                p["id"], p["day_number"], p["date"], p["time"], p["slot"],
                p["pillar"], p["media_type"], p["topic"], p["full_text"], p["hashtags"]
            ])

    print(f"Generated {len(posts)} SEO-optimized Startup & Innovation posts ({args.days} days x 2/day) for AkhandBharat2.0.")


if __name__ == "__main__":
    main()
