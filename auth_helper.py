"""
Facebook Page Auth Helper for AkhandBharat2.0
-------------------------------------------
Exchanges a User Access Token (with pages_show_list, pages_manage_posts,
pages_read_engagement) + App ID/Secret for a 60-day User Token and retrieves
a never-expiring Page Access Token for AkhandBharat2.0 (262296046978291).
"""

import argparse
import json
import os
import requests

DIR = os.path.dirname(os.path.abspath(__file__))
CREDS_FILE = os.path.join(DIR, "credentials.json")
API_BASE = "https://graph.facebook.com/v21.0"
DEFAULT_PAGE_ID = "262296046978291"


def verify():
    if not os.path.exists(CREDS_FILE):
        print("[ERROR] credentials.json not found. Run: python auth_helper.py")
        return
    with open(CREDS_FILE, "r", encoding="utf-8") as f:
        creds = json.load(f)
    pid = creds.get("page_id")
    token = creds.get("page_access_token")
    if not pid or not token:
        print("[ERROR] Missing page_id or page_access_token in credentials.json")
        return
    r = requests.get(f"{API_BASE}/{pid}", params={"fields": "id,name,fan_count", "access_token": token}, timeout=20)
    data = r.json()
    if r.ok and "id" in data:
        print(f"[OK] Connected to Facebook Page '{data.get('name')}' (ID: {data.get('id')})")
    else:
        print(f"[ERROR] Verification failed: {json.dumps(data)}")


def setup(system_user: bool = False):
    print("=" * 64)
    print("FACEBOOK PAGE AUTH SETUP (AkhandBharat2.0)")
    print("=" * 64)
    print("Required permissions:")
    print("  pages_show_list, pages_manage_posts, pages_read_engagement\n")

    app_id = input("Meta App ID [40429074176737549]: ").strip() or "40429074176737549"
    if system_user:
        print("[SYSTEM USER MODE] Paste your non-expiring Business System User token.")
        user_token = input("Paste System User Access Token: ").strip()
        app_secret = ""
    else:
        app_secret = input("Meta App Secret (needed for never-expiring Page token, Enter to skip): ").strip()
        user_token = input("Paste User Access Token (or System User Token): ").strip()

    if not user_token:
        print("Aborted.")
        return

    token_to_use = user_token
    if app_id and app_secret and not system_user:
        ex = requests.get(
            f"{API_BASE}/oauth/access_token",
            params={
                "grant_type": "fb_exchange_token",
                "client_id": app_id,
                "client_secret": app_secret,
                "fb_exchange_token": user_token,
            },
            timeout=20,
        ).json()
        if "access_token" in ex:
            token_to_use = ex["access_token"]
            print("[OK] Exchanged for 60-day long-lived User Token.")
        else:
            print(f"[WARN] Token exchange returned: {json.dumps(ex)}")

    pages_resp = requests.get(
        f"{API_BASE}/me/accounts",
        params={"fields": "id,name,access_token", "access_token": token_to_use},
        timeout=20,
    ).json()

    page_obj = None
    for p in pages_resp.get("data", []):
        if p.get("id") == DEFAULT_PAGE_ID:
            page_obj = p
            break
    if not page_obj and pages_resp.get("data"):
        page_obj = pages_resp["data"][0]

    # Direct fallback for System User tokens scoped specifically to DEFAULT_PAGE_ID
    if not page_obj or "access_token" not in page_obj:
        direct = requests.get(
            f"{API_BASE}/{DEFAULT_PAGE_ID}",
            params={"fields": "id,name,access_token", "access_token": token_to_use},
            timeout=20,
        ).json()
        if "id" in direct:
            page_obj = {
                "id": direct["id"],
                "name": direct.get("name", "AkhandBharat2.0"),
                "access_token": direct.get("access_token") or token_to_use,
            }

    if not page_obj or "access_token" not in page_obj:
        print(f"[ERROR] Could not retrieve Page Access Token: {json.dumps(pages_resp)}")
        return

    creds = {
        "app_id": app_id,
        "page_id": page_obj["id"],
        "page_name": page_obj["name"],
        "page_access_token": page_obj["access_token"],
    }
    with open(CREDS_FILE, "w", encoding="utf-8") as f:
        json.dump(creds, f, indent=2)
    print(f"[SUCCESS] Saved Page Access Token for '{page_obj['name']}' ({page_obj['id']}) to credentials.json")
    print("Remember to update GitHub Secret FB_PAGE_ACCESS_TOKEN on SatyamRoy007/facebook-autoposter!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--system-user", action="store_true", help="Save a non-expiring Meta Business System User token")
    args = parser.parse_args()
    verify() if args.verify else setup(system_user=args.system_user)
