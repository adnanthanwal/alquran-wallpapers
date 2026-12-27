#!/usr/bin/env python3
"""Daily media maker for the Al-Quran (Kanzul-Iman) Instagram account, using the app's own picture design (src/dpart.py).

Main colour is ALWAYS the same (MAIN_STYLE = 3 = Maroon) so the Instagram grid looks unified.
Each post = ONE couplet (carousel 1080x1080, 7 pictures):
  1) Maroon couplet (cover: the whole Instagram grid stays Maroon)  2) same couplet in all 15 app colours
  3) real Home screen of the app  4) app card (Maroon)  5) Arabic word of the day  6) Islamic baby name of the day  7) app tools
Two posts a day: slot 0 = 5 AM, slot 1 = 10 PM India time.
Reel (1080x1920, silent slideshow of the same pictures in the app's Status size).
Usage: make_media.py OUT_DIR [--offset N] [--slot 0|1]
"""
import json, os, subprocess, sys, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dpart

ROOT = os.path.dirname(HERE)
MAIN_STYLE = 3  # Maroon (the 4th colour in the app's list)
OTHER_STYLES = [i for i in range(15) if i != MAIN_STYLE]
START_DAY = datetime.date(2026, 12, 20)  # (old date counter, no longer used)
# Quran1.4.18: couplets already posted to Instagram (pool indexes) are never used again
USED = {1466, 1952, 1953}
BY = "Ala Hazrat Imam Ahmad Raza Khan (Hadaiq-e-Bakhshish)"
MAX_ROMAN = 3
DUROOD_VOLUME = 0.55  # Quran1.4.106: reel/story background = Islamic background MUSIC (no voice) from audio/bgm, a different track/part for every post


def pick_bgm(k):
    """Every post gets its own background: track = k mod number of tracks, start point moves forward each round so the same part never repeats."""
    import glob
    tr = sorted(glob.glob(os.path.join(ROOT, "audio", "bgm", "bgm*.mp3")))
    path = tr[k % len(tr)]
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).decode().strip())
    room = max(dur - 40, 1)
    off = ((k // len(tr)) * 29 + (k % len(tr)) * 7) % room
    return path, round(off, 1)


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
        d.rectangle([x - 2, y - 2, x + tw + 1, y + tw + 1], outline=L.accent, width=3)
    dpart.brand_rows(d, base, L, w, h)
    return base


TOOLS = ["Quran with Kanzul-Iman translation", "Hifz planner and Tajweed guide", "Namaz times, Qibla, Wudu guide",
         "Duas, Durood Sharif, Hadees", "Islamic baby names and Arabic words", "Wallpapers and Naat", "Zakat, Hijri calendar, Games"]


def jload(n):
    return json.load(open(os.path.join(ROOT, "data", n), encoding="utf-8"))


def read_n(offset):
    """Post counter. data/state.json {"n": N} = how many posts were really published. A new post always uses a NEW number, so nothing repeats."""
    try:
        n = json.load(open(os.path.join(ROOT, "data", "state.json")))["n"]
    except Exception:
        n = 0
    return n + offset


def pick_couplet(pool, n):
    ok = [i for i in range(len(pool)) if i not in USED]
    return pool[ok[n % len(ok)]][0]


def make(out_dir, offset=0, slot=0):
    """slot 0 = 5 AM post, slot 1 = 10 PM post. Each post = ONE couplet + a word + a baby name + the app tools.
    Pages: 1 Maroon couplet | 2 same couplet in 15 colours | 3 app card | 4 Arabic word of the day | 5 baby name of the day | 6 app tools."""
    os.makedirs(out_dir, exist_ok=True)
    pool, words, names = load_pool(), jload("words.json"), jload("names.json")
    k = read_n(offset)  # post number (same for every part of this post; +1 only after a real publish)
    day = k
    ayat = jload("ayat.json")[k % len(jload("ayat.json"))]
    couplet = pick_couplet(pool, k)
    wd, nm = words[k % len(words)], names[k % len(names)]
    tag = "AYAT OF THE DAY" if slot == 0 else "AYAT FOR TONIGHT"
    c = [OTHER_STYLES[(k * 3 + j) % len(OTHER_STYLES)] for j in range(3)]
    gender = {"B": "Boy", "G": "Girl"}.get(nm.get("g"), "")
    # Quran1.4.18 order (user): Sher first, then Ayat, Word, Baby name, then the real Home screen, then the app card + tools
    spec = [("u", couplet, MAIN_STYLE), ("sheet", couplet, MAIN_STYLE), ("ayat", ayat, c[2]), ("word", wd, c[0]), ("name", nm, c[1]),
            ("screen", None, MAIN_STYLE), ("promo", None, MAIN_STYLE), ("tools", None, c[2])]
    REEL = {"ayat", "promo", "tools"}  # the reel/story shows the Ayat + app card + tools (the couplet, word and name are only in the carousel)
    feed, reel = [], []
    for i, (kd, data, style) in enumerate(spec, 1):
        for size, bucket in ((dpart.DP, feed), (dpart.STATUS, reel)):
            if size == dpart.STATUS and kd not in REEL:
                continue
            if kd == "ayat":
                img = dpart.render_ayat(size, style, tag, data["ar"], data["sn"], f'{data["s"]}:{data["a"]}', data["ur"])
            elif kd == "promo":
                img = dpart.render_promo(size, style)
            elif kd == "sheet":
                img = colour_sheet(data, size)
            elif kd == "screen":
                img = dpart.render_screen(size, style, os.path.join(ROOT, "data", "home.jpg"), "Home screen",
                                          ["Prayer times, Sehri and Iftar", "Quran, Namaz and Tools", "Search Quran and Hadees", "Quick Surah buttons", "Free  -  No ads"])
            elif kd == "word":
                img = dpart.render_learn(size, style, "ARABIC WORD OF THE DAY", data["ar"], dpart.F_NASKH, "ar", data["roman"], data["en"], data["ur"], badge="2800+ Arabic words in the dictionary", big_size=0.10)
            elif kd == "name":
                img = dpart.render_learn(size, style, "ISLAMIC BABY NAME OF THE DAY" + (f"  -  {gender.upper()}" if gender else ""), data["u"], dpart.F_MEHR, "ur", data["r"], data["en"], data["ur"], badge="3600+ Islamic names in the app", big_size=0.12)
            elif kd == "tools":
                img = dpart.render_feature(size, style, "Everything in one app", TOOLS, tag="Free  -  No ads", step=0.07, top=0.19)
            else:
                img = dpart.render(data, BY, size, style)
            if size == dpart.DP:
                p = os.path.join(out_dir, f"slide{i}.jpg")
                img.save(p, quality=93)
            else:
                p = os.path.join(out_dir, f"_r{i}.png")
                img.save(p)
            bucket.append(p)
    bg, off = pick_bgm(k)
    print("background music", os.path.basename(bg), "from", off, "s")
    make_reel(reel, os.path.join(out_dir, "reel.mp4"), bg, off)
    for p in reel:
        os.remove(p)
    json.dump({"slides": len(spec), "n": k, "day": day, "slot": slot, "word": wd["roman"], "name": nm["r"], "ayat": f'{ayat["s"]}:{ayat["a"]}'}, open(os.path.join(out_dir, "manifest.json"), "w"))
    print("post n", k, "slot", slot, "slides", len(spec), "ayat", ayat["s"], ayat["a"], "word", wd["roman"], "name", nm["r"])


def make_reel(pngs, out, audio=None, start=0):
    per, fade = 3.4, 0.5
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for p in pngs:
        cmd += ["-loop", "1", "-t", str(per + fade), "-framerate", "30", "-i", p]
    if audio:
        cmd += ["-ss", str(start), "-stream_loop", "-1", "-i", audio]
    else:
        cmd += ["-f", "lavfi", "-t", "90", "-i", "anullsrc=r=44100:cl=stereo"]
    f, last = [], "[0:v]"
    for i in range(1, len(pngs)):
        nxt = f"[v{i}]"
        f.append(f"{last}[{i}:v]xfade=transition=fade:duration={fade}:offset={i * per}{nxt}")
        last = nxt
    total = per * len(pngs) + fade
    f.append(f"{last}format=yuv420p,trim=duration={total:.2f}[vout]")
    if audio:  # background music, soft in and out
        f.append(f"[{len(pngs)}:a]atrim=duration={total:.2f},volume={DUROOD_VOLUME},afade=t=in:d=1.5,afade=t=out:st={total - 2.5:.2f}:d=2.5,aformat=sample_rates=44100:channel_layouts=stereo[aout]")
    cmd += ["-filter_complex", ";".join(f), "-map", "[vout]", "-map", "[aout]" if audio else f"{len(pngs)}:a", "-shortest",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
            "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", out + ".tmp.mp4"]
    subprocess.run(cmd, check=True)
    os.replace(out + ".tmp.mp4", out)


def oneshot(out_dir):
    """Quran1.4.57: one-time promo post. If data/oneshot/promo.mp4 exists, ONLY that video is posted (reel + story, no carousel)."""
    import shutil
    src = os.path.join(ROOT, "data", "oneshot", "promo.mp4")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copy(src, os.path.join(out_dir, "reel.mp4"))
    json.dump({"slides": 0, "oneshot": True}, open(os.path.join(out_dir, "manifest.json"), "w"))
    print("ONE-SHOT promo video, no carousel, counter not changed")


if __name__ == "__main__":
    arg = lambda n, dflt: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else dflt
    if os.path.exists(os.path.join(ROOT, "data", "oneshot", "promo.mp4")):
        oneshot(sys.argv[1]); sys.exit(0)
    make(sys.argv[1], int(arg("--offset", 0)), int(arg("--slot", 0)))
