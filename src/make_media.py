#!/usr/bin/env python3
"""Daily media maker for the Al-Quran (Kanzul-Iman) Instagram account, using the app's own picture design (src/dpart.py).

Main colour is ALWAYS the same (MAIN_STYLE = 3 = Maroon) so the Instagram grid looks unified.
Carousel (1080x1080, up to 10 pictures), in this order:
  1) 5 couplets of Ala Hazrat (public domain), Maroon, Urdu picture; a Roman picture follows a couplet that has Roman (max 3)
  2) ONE picture of the day's first couplet in another colour (walks through the 14 other colours, one per day)
  3) the app card (Maroon)
Reel (1080x1920, silent slideshow of the same pictures in the app's Status size).
Usage: make_media.py OUT_DIR [--offset N]
"""
import json, os, subprocess, sys, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dpart

ROOT = os.path.dirname(HERE)
MAIN_STYLE = 3  # Maroon (the 4th colour in the app's list)
OTHER_STYLES = [i for i in range(15) if i != MAIN_STYLE]
START_DAY = datetime.date(2026, 12, 20)
BY = "Ala Hazrat Imam Ahmad Raza Khan (Hadaiq-e-Bakhshish)"
MAX_ROMAN = 3


def load_pool():
    d = json.load(open(os.path.join(ROOT, "data", "dp_sher.json"), encoding="utf-8"))
    with_roman, urdu_only = [], []
    for n in d["naat"]:
        u = [l.strip() for l in n["urdu"].split("\n") if l.strip()]
        r = [l.strip() for l in n.get("roman", "").split("\n") if l.strip()]
        ok = bool(r) and len(r) == len(u)
        for i in range(0, len(u) - 1, 2):
            (with_roman if ok else urdu_only).append((u[i:i + 2], r[i:i + 2] if ok else []))
    pool, a, b = [], list(with_roman), list(urdu_only)
    while a or b:
        if a:
            pool.append(a.pop(0))
        for _ in range(2):
            if b:
                pool.append(b.pop(0))
    return pool


def make(out_dir, offset=0):
    os.makedirs(out_dir, exist_ok=True)
    pool = load_pool()
    day = (datetime.date.today() - START_DAY).days + offset
    start = (day * 5) % len(pool)
    picks = [pool[(start + i) % len(pool)] for i in range(5)]
    spec = []  # (kind-independent description)
    romans = 0
    for u, r in picks:
        spec.append(("u", u, MAIN_STYLE))
        if r and romans < MAX_ROMAN:
            spec.append(("r", r, MAIN_STYLE))
            romans += 1
    other = OTHER_STYLES[day % len(OTHER_STYLES)]
    spec.append(("u", picks[0][0], other))
    spec.append(("promo", None, MAIN_STYLE))
    feed, reel = [], []
    for i, (kind, lines, style) in enumerate(spec, 1):
        for size, bucket in ((dpart.DP, feed), (dpart.STATUS, reel)):
            img = dpart.render_promo(size, style) if kind == "promo" else dpart.render(lines, BY, size, style, roman=(kind == "r"))
            if size == dpart.DP:
                p = os.path.join(out_dir, f"slide{i}.jpg")
                img.save(p, quality=93)
            else:
                p = os.path.join(out_dir, f"_r{i}.png")
                img.save(p)
            bucket.append(p)
    make_reel(reel, os.path.join(out_dir, "reel.mp4"))
    for p in reel:
        os.remove(p)
    json.dump({"slides": len(spec), "other_style": dpart.STYLE_NAMES[other], "day": day}, open(os.path.join(out_dir, "manifest.json"), "w"))
    print("day", day, "slides", len(spec), "roman", romans, "colour slide:", dpart.STYLE_NAMES[other])


def make_reel(pngs, out):
    per, fade = 3.4, 0.5
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for p in pngs:
        cmd += ["-loop", "1", "-t", str(per + fade), "-framerate", "30", "-i", p]
    cmd += ["-f", "lavfi", "-t", "90", "-i", "anullsrc=r=44100:cl=stereo"]
    f, last = [], "[0:v]"
    for i in range(1, len(pngs)):
        nxt = f"[v{i}]"
        f.append(f"{last}[{i}:v]xfade=transition=fade:duration={fade}:offset={i * per}{nxt}")
        last = nxt
    total = per * len(pngs) + fade
    f.append(f"{last}format=yuv420p,trim=duration={total:.2f}[vout]")
    cmd += ["-filter_complex", ";".join(f), "-map", "[vout]", "-map", f"{len(pngs)}:a", "-shortest",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
            "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", out + ".tmp.mp4"]
    subprocess.run(cmd, check=True)
    os.replace(out + ".tmp.mp4", out)


if __name__ == "__main__":
    off = int(sys.argv[sys.argv.index("--offset") + 1]) if "--offset" in sys.argv else 0
    make(sys.argv[1], off)
