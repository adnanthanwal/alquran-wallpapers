#!/usr/bin/env python3
"""Posts the day's carousel (slide1..N.jpg), the reel (reel.mp4, Reels tab only) and a Story (same video) to Instagram.
Env: IG_USER_ID, IG_TOKEN (GitHub Secrets), IG_API_BASE (default https://graph.facebook.com/v23.0),
     MEDIA_BASE_URL (public URL of the day's folder), CAPTION_FILE.
Usage: publish.py [--only carousel|reel|story]  (default: all three)
Never prints the token."""
import os, sys, time, json, urllib.request, urllib.parse, urllib.error

BASE = os.environ.get("IG_API_BASE", "https://graph.facebook.com/v23.0").rstrip("/")
UID = os.environ["IG_USER_ID"].strip()
TOK = os.environ["IG_TOKEN"].strip()
MEDIA = os.environ["MEDIA_BASE_URL"].rstrip("/")
CAPTION = open(os.environ.get("CAPTION_FILE", "caption.txt"), encoding="utf-8").read().strip()


def call(method, path, **params):
    params["access_token"] = TOK
    data = urllib.parse.urlencode(params).encode()
    url = f"{BASE}/{path}"
    if method == "GET":
        url += "?" + data.decode()
        data = None
    req = urllib.request.Request(url, data=data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace").replace(TOK, "***")
        print("HTTP", e.code, path, body)
        raise SystemExit(1)


def wait(cid, tries=60):
    for _ in range(tries):
        s = call("GET", cid, fields="status_code,status")
        code = s.get("status_code")
        print("  status", code)
        if code == "FINISHED":
            return
        if code in ("ERROR", "EXPIRED"):
            print("  failed:", s)
            raise SystemExit(1)
        time.sleep(10)
    print("timeout waiting for", cid)
    raise SystemExit(1)


def carousel():
    kids = []
    n = json.load(open(os.environ.get("MANIFEST", "manifest.json")))["slides"]
    if n == 0:
        print("no carousel in this post (one-shot video)")
        return
    for i in range(1, n + 1):
        r = call("POST", f"{UID}/media", image_url=f"{MEDIA}/slide{i}.jpg", is_carousel_item="true")
        kids.append(r["id"])
        print("child", i, "ok")
    for k in kids:
        wait(k)
    r = call("POST", f"{UID}/media", media_type="CAROUSEL", children=",".join(kids), caption=CAPTION)
    wait(r["id"])
    p = call("POST", f"{UID}/media_publish", creation_id=r["id"])
    print("carousel published", p.get("id"))


def reel():
    r = call("POST", f"{UID}/media", media_type="REELS", video_url=f"{MEDIA}/reel.mp4", caption=CAPTION, share_to_feed="false")  # Reels tab only, not on the profile grid
    wait(r["id"])
    p = call("POST", f"{UID}/media_publish", creation_id=r["id"])
    print("reel published", p.get("id"))


def story():
    """The reel video as a Story (9:16, silent, 24 s)."""
    r = call("POST", f"{UID}/media", media_type="STORIES", video_url=f"{MEDIA}/reel.mp4")
    wait(r["id"])
    p = call("POST", f"{UID}/media_publish", creation_id=r["id"])
    print("story published", p.get("id"))


if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else "both"
    steps = [("carousel", carousel), ("reel", reel), ("story", story)]
    failed = []
    for name, fn in steps:
        if only not in ("both", name):
            continue
        try:
            fn()
        except SystemExit as e:  # one step failing must not stop the others
            print(name, "FAILED")
            failed.append(name)
    if failed:
        raise SystemExit("failed: " + ", ".join(failed))
