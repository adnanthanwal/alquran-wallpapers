#!/usr/bin/env python3
"""Daily media maker for the Al-Quran (Kanzul-Iman) Instagram account, using the app's own picture design (src/dpart.py).

Main colour is ALWAYS the same (MAIN_STYLE = 3 = Maroon) so the Instagram grid looks unified.
Each post = ONE couplet. Carousel (1080x1080, 7 pictures):
  1) Maroon couplet (cover: the whole Instagram grid stays Maroon)
  2) the same couplet in all 15 app colours on one picture
  3) app card (Maroon)
  4-7) the same couplet in 4 other colours (rotating)
Two posts a day: slot 0 = 5 AM, slot 1 = 10 PM India time (each its own couplet).
--kind tour = sample promotion post (feature cards instead of 4-7).
Reel (1080x1920, silent slideshow of the same pictures in the app's Status size).
Usage: make_media.py OUT_DIR [--offset N] [--slot 0|1] [--kind sher|tour]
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


def colour_sheet(lines, size):
    """All 15 app colours of one couplet, together on one picture (Maroon background)."""
    from PIL import Image, ImageDraw, ImageFont
    w, h = dpart.SIZES[size]
    base, d, L, w, h = dpart.base_canvas(size, MAIN_STYLE)
    tiles = [dpart.render(lines, BY, dpart.DP, st) for st in range(15)]
    cols, rows = (5, 3) if size == dpart.DP else (3, 5)
    gap = 14
    tw = (w - 150 - gap * (cols - 1)) // cols
    total_h = rows * tw + (rows - 1) * gap
    x0 = (w - (cols * tw + (cols - 1) * gap)) // 2
    y0 = (h - total_h) // 2 + (30 if size == dpart.DP else 0)
    ft = dpart.font(dpart.F_ROMAN, w * 0.04)
    d.text((w / 2, y0 - w * 0.07), "15 colours in the app", font=ft, fill=L.accent, anchor="ms")
    for i, t in enumerate(tiles):
        t = t.resize((tw, tw), Image.LANCZOS)
        x, y = x0 + (i % cols) * (tw + gap), y0 + (i // cols) * (tw + gap)
        base.paste(t, (x, y))
    fn = dpart.font(dpart.F_ROMAN, w * 0.017)
    d.text((w / 2, h - w * 0.085), dpart.APP_NAME, font=fn, fill=L.foot, anchor="ms", stroke_width=1, stroke_fill=L.foot)
    return base


FEATURES = [
    ("Quran Sharif", ["Kanzul Iman Urdu translation", "15-line IndoPak page layout", "Tap an Arabic word for its meaning", "Bookmarks, notes and highlights", "Tajweed guide and quiz"]),
    ("Hifz Tools", ["Daily planner: Sabaq, Sabqi, Manzil", "Progress and streak", "Revision reminder"]),
    ("Namaz", ["Prayer times with alerts", "Namaz ka tareeqa: Shafi'i and Hanafi", "Wudu guide", "Qibla finder"]),
    ("Dua, Durood and Hadees", ["Daily Duas", "Durood Sharif with audio", "Hadees from well-known books", "Tasbih counter", "Asma-ul-Husna"]),
    ("Islamic Tools", ["Urdu and Hijri calendar", "Ramazan time table", "Zakat calculator", "Voice search and Smart Search"]),
    ("Free. No Ads.", ["No in-app purchases", "Google Drive backup", "Game Mode: learn with games", "Download from Google Play"]),
]


def make(out_dir, offset=0, slot=0, kind="sher"):
    """slot 0 = 5 AM post, slot 1 = 10 PM post; each slot gets its OWN couplet (one couplet per post)."""
    os.makedirs(out_dir, exist_ok=True)
    pool = load_pool()
    day = (datetime.date.today() - START_DAY).days + offset
    couplet = pool[(day * 2 + slot) % len(pool)][0]
    # the same couplet in 5 colours: Maroon cover + 4 other colours (rotating daily)
    others = [OTHER_STYLES[(day * 8 + slot * 4 + k) % len(OTHER_STYLES)] for k in range(4)]
    spec = [("u", couplet, MAIN_STYLE), ("sheet", couplet, MAIN_STYLE), ("promo", None, MAIN_STYLE)]
    if kind == "tour":
        cyc = [others[k % 4] for k in range(len(FEATURES))]
        spec += [("feat", FEATURES[k], cyc[k]) for k in range(len(FEATURES))]
    else:
        spec += [("u", couplet, o) for o in others]
    feed, reel = [], []
    for i, (k, data, style) in enumerate(spec, 1):
        for size, bucket in ((dpart.DP, feed), (dpart.STATUS, reel)):
            if k == "promo":
                img = dpart.render_promo(size, style)
            elif k == "sheet":
                img = colour_sheet(data, size)
            elif k == "feat":
                img = dpart.render_feature(size, style, data[0], data[1])
            else:
                img = dpart.render(data, BY, size, style)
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
    json.dump({"slides": len(spec), "colours": [dpart.STYLE_NAMES[x] for x in others], "day": day, "slot": slot}, open(os.path.join(out_dir, "manifest.json"), "w"))
    print("day", day, "slot", slot, "slides", len(spec), "colours:", [dpart.STYLE_NAMES[x] for x in others])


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
    arg = lambda n, dflt: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else dflt
    make(sys.argv[1], int(arg("--offset", 0)), int(arg("--slot", 0)), arg("--kind", "sher"))
