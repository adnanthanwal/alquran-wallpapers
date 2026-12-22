"""Quran1.4.47: 'Ayat of the Day' card = the SAME look as the app's Home banner:
green felt patch (9-slice), embossed gold Arabic (Digital Khatt IndoPak, tajweed colours = port of the app's QuranTextStyler), cream Urdu (Mehr).
Rendered with headless Chromium (HarfBuzz) so per-letter colours keep the Arabic shaping."""
import os, json, html
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAJ = {"ghunna": "#FFA028", "idghaam_ghunna": "#A149AD", "idghaam_no_ghunna": "#A6A6A6", "idghaam_meem": "#C0CA33",
       "iqlaab": "#0076D6", "ikhfaa": "#D93941", "ikhfaa_shafawi": "#F980CF", "qalqala": "#1BA11A", "madd": "#00A6A6"}
NOON, MEEM, BAA, LAM, RAA, WAW, YAA, KAF, ALIF, ALIF_MAK, SHADDA, SMALL_MEEM = "نمبلرويكاى", None, None, None, None, None, None, None, None, None, None, None
NOON, MEEM, BAA, LAM, RAA, WAW, YAA, KAF = "\u0646", "\u0645", "\u0628", "\u0644", "\u0631", "\u0648", "\u064A", "\u0643"
ALIF, ALIF_MAK, SHADDA, SMALL_MEEM = "\u0627", "\u0649", "\u0651", "\u06E2"
MADD = {"\u0653", "\u06E4"}; SUKOON = {"\u0652", "\u06E1"}; TANWEEN = {"\u064B", "\u064C", "\u064D"}
ALT_TANWEEN = {"\u0656", "\u0657", "\u065E"}; VOWEL = {"\u064E", "\u064F", "\u0650"}
QALQALA = {"\u0642", "\u0637", BAA, "\u062C", "\u062F"}
IKHFAA = set("\u062A\u062B\u062C\u062F\u0630\u0632\u0633\u0634\u0635\u0636\u0637\u0638\u0641\u0642") | {KAF}
import unicodedata

def norm(c):
    if c in "\u06CC\u0649": return YAA
    if c == "\u06A9": return KAF
    if c in "\u06C1\u06BE\u06C2": return "\u0647"
    if c == "\u0671": return ALIF
    return c

def is_mark(c):
    if c in "\u06E5\u06E6": return True
    if "\uE000" <= c <= "\uF8FF": return True
    return unicodedata.category(c) in ("Mn", "Me", "Mc")

def is_letter(c):
    return c.isalpha() and c not in "\u0640\u06E5\u06E6"

def next_letter(t, j, skip_carrier):
    n, k, crossed = len(t), j, False
    if skip_carrier and k < n and t[k] in (ALIF, ALIF_MAK): k += 1
    while k < n:
        c = t[k]
        if is_letter(c): return k, crossed
        if is_mark(c) or c == "\u0640": k += 1; continue
        crossed = True; k += 1
    return None

def word_final(t, j):
    n, k = len(t), j
    if k < n and t[k] in (ALIF, ALIF_MAK): k += 1
    while k < n and is_mark(t[k]): k += 1
    return k >= n or not is_letter(t[k])

def analyze(t):
    out, n, i = [], len(t), 0
    while i < n:
        c = t[i]
        if not is_letter(c): i += 1; continue
        j = i + 1
        while j < n and is_mark(t[j]): j += 1
        marks = t[i + 1:j]; nc = norm(c)
        sukoon = any(m in SUKOON for m in marks); shadda = SHADDA in marks; smallm = SMALL_MEEM in marks
        tanween = any(m in TANWEEN for m in marks) or (any(m in ALT_TANWEEN for m in marks) and word_final(t, j))
        vowel = any(m in VOWEL for m in marks)
        bare = not vowel and not shadda and not tanween and not smallm
        if any(m in MADD for m in marks): out.append((i, j, "madd"))
        elif nc in (NOON, MEEM) and shadda: out.append((i, j, "ghunna"))
        elif nc in QALQALA and sukoon: out.append((i, j, "qalqala"))
        elif (nc == NOON and (sukoon or bare or smallm)) or (tanween and not shadda) or (smallm and nc != NOON):
            nx = next_letter(t, j, tanween)
            if nx:
                nl = norm(t[nx[0]]); crossed = nx[1]
                if nl == BAA: r = "iqlaab"
                elif smallm: r = None
                elif nl in (YAA, NOON, MEEM, WAW) and crossed: r = "idghaam_ghunna"
                elif nl in (LAM, RAA) and crossed: r = "idghaam_no_ghunna"
                elif nl in IKHFAA: r = "ikhfaa"
                else: r = None
                if r: out.append((i, j, r))
        elif nc == MEEM and (sukoon or bare):
            nx = next_letter(t, j, False)
            if nx:
                nl = norm(t[nx[0]])
                if nl == MEEM: out.append((i, j, "idghaam_meem"))
                elif nl == BAA: out.append((i, j, "ikhfaa_shafawi"))
        i = j
    return out

def plain(raw):  # QuranRepository.plainAyahArabic
    t = raw.replace("\uF654", "\u06DA").replace("\u08D8", "\u06E8").replace("\u08D9", "\u06E8").replace("\u08EA", "\u06EC").replace("\u08EC", "\u06EC")
    return "".join(c for c in t if not ("\uE000" <= c <= "\uF8FF")).strip()

def dk(t):  # DkText: IndoPak Unicode -> Digital Khatt codes
    sign = {"\u06EA": "\u08D5", "\u06EB": "\u08DE", "\u06E5": "\u08DF", "\u06EC": "\u08E2", "\u065A": "\u08DD", "\u06E0": "\u08D6",
            "\u06E4": "\u0653", "\u06E1": "\u0652", "\u06D7": "\u08D7"}
    out = []
    for i, c in enumerate(t):
        if c == "\u06CC":
            nxt = t[i + 1] if i + 1 < len(t) else " "
            k = i + 1
            while k < len(t) and is_mark(t[k]): k += 1
            end = k >= len(t) or t[k] == " "
            out.append("\u0649" if end else "\u064A")
        else:
            out.append(sign.get(c, c))
    return "".join(out)

def colored_html(raw):
    t = plain(raw)
    cols = {}
    for s, e, r in analyze(t):
        for k in range(s, e): cols[k] = TAJ[r]
    d = dk(t)  # 1:1 char map (dk never changes length)
    out, cur = [], None
    for k, c in enumerate(d):
        col = cols.get(k)
        if col != cur:
            if cur: out.append("</span>")
            if col: out.append(f'<span style="color:{col}">')
            cur = col
        out.append(html.escape(c))
    if cur: out.append("</span>")
    return "".join(out)

def card_png(raw_ar, surah_name, ref, urdu, out_png, width=960):
    from playwright.sync_api import sync_playwright
    f = lambda p: "file://" + os.path.join(ROOT, p)
    page = f"""<html><meta charset=utf-8><style>
@font-face{{font-family:DK;src:url('{f("fonts/ar_digital_khatt_indopak.otf")}')}}
@font-face{{font-family:Mehr;src:url('{f("fonts/style_ur_mehr.ttf")}')}}
@font-face{{font-family:Mont;src:url('{f("fonts/style_en_montserrat.ttf")}');font-weight:100 900}}
body{{margin:0;background:transparent}}
#c{{width:{width}px;box-sizing:border-box;padding:96px 100px 104px;border:150px solid transparent;border-width:150px;margin:0;
  border-image:url('{f("assets/felt_patch_ayat.webp")}') 150 fill / 150px stretch;text-align:center;position:relative}}
#in{{margin:-96px -54px -70px}}
.emb{{text-shadow:0 -1.5px 0 rgba(255,255,255,.28),0 3px 2px rgba(0,0,0,.65),0 6px 10px rgba(0,0,0,.35)}}
h1{{font:800 46px Mont;letter-spacing:3px;margin:0;color:#e9c46a}}
.hr{{height:2px;background:rgba(233,196,106,.45);margin:14px 0 18px;box-shadow:0 2px 2px rgba(0,0,0,.4)}}
.row{{display:flex;justify-content:space-between;font:700 25px Mont;color:#fff4d6;margin-bottom:10px;white-space:nowrap}}
.ar{{font-family:DK;color:#f0cf7a;direction:rtl;font-size:84px;line-height:1.55;-webkit-text-stroke:.9px currentColor;margin:6px 0 12px}}
.ur{{font-family:Mehr;color:#fff4d6;direction:rtl;font-size:50px;line-height:1.55}}
</style><div id=c><div id=in>
<h1 class=emb>AYAT OF THE DAY</h1><div class=hr></div>
<div class="row emb"><span>Surah {html.escape(surah_name)} ({html.escape(ref)})</span><span>Tarjuma Kanzul-Iman</span></div>
<div class="ar emb" id=ar>{colored_html(raw_ar)}</div>
<div class="ur emb" id=ur>{html.escape(urdu)}</div></div></div>
<script>
// shrink the text until the card is not taller than 1100px
let ar=document.getElementById('ar'),ur=document.getElementById('ur'),sa=84,su=50;
while(document.getElementById('c').offsetHeight>1100&&sa>34){{sa-=3;su=Math.max(26,su-1.6);ar.style.fontSize=sa+'px';ur.style.fontSize=su+'px';}}
</script></html>"""
    p = out_png + ".html"; open(p, "w", encoding="utf-8").write(page)
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": width + 40, "height": 1400}); pg.goto("file://" + p); pg.wait_for_timeout(600)
        pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
        pg.locator("#c").screenshot(path=out_png, omit_background=True); b.close()
    os.remove(p)
    return Image.open(out_png).convert("RGBA")
