"""Python copy of the app's picture maker (DpArt.kt): same colours, frame, text box, sizes, footer.
kind: DP = 1080x1080, STATUS = 1080x1920. Urdu font = Mehr Nastaliq (as in the app), Roman = Montserrat Medium.
(Texture styles are made with the same recipe as the app: ellipse colours + cloudy edge + blotches + grain + weave + specks + fibres.)"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F_MEHR = os.path.join(ROOT, "fonts", "style_ur_mehr.ttf")
F_ROMAN = os.path.join(ROOT, "fonts", "style_en_montserrat_medium.ttf")
F_NASKH = os.path.join(ROOT, "fonts", "ar_noto_naskh.ttf")
F_SMALL = os.path.join(ROOT, "fonts", "style_en_montserrat_medium.ttf")
APP_NAME = "Al-Quran (Kanzul-Iman)"

DP, STATUS, WALLPAPER = 0, 1, 2
SIZES = {DP: (1080, 1080), STATUS: (1080, 1920), WALLPAPER: (1080, 2340)}
STYLE_NAMES = ["Navy Blue", "Emerald", "Paper", "Maroon", "Teal", "Black", "Purple", "Gold", "Brown", "Slate",
               "Parchment", "Old Paper", "Navy Grunge", "Maroon Grunge", "Emerald Grunge"]


def rgb(v):
    return ((v >> 16) & 255, (v >> 8) & 255, v & 255)


def lum(c):
    def ch(v):
        f = v / 255.0
        return f / 12.92 if f <= 0.03928 else ((f + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])


class Look:
    def __init__(self, top, bot, glow, text, accent, sub, dots, light=False, foot=None, tex=None):
        self.top, self.bot, self.glow, self.text, self.accent, self.sub, self.dots = top, bot, glow, text, accent, sub, dots
        self.light, self.foot, self.tex = light, foot or accent, tex


def tex_look(center, mid, edge, frame, seed):
    t = dict(center=rgb(center), mid=rgb(mid), edge=rgb(edge), frame=rgb(frame), seed=seed)
    if (lum(t["center"]) + lum(t["mid"])) / 2 > 0.22:
        return Look(t["center"], t["edge"], None, rgb(0x3A2008), t["frame"], rgb(0x5A3A18), None, True, rgb(0x4A2A08), t)
    return Look(t["center"], t["edge"], None, rgb(0xFFF1C9), t["frame"], rgb(0xE6D6B0), None, False, rgb(0xE2BC5A), t)


def A(argb):  # (rgb, alpha)
    return rgb(argb & 0xFFFFFF), (argb >> 24) & 255


def look(style):
    if style == 10: return tex_look(0xEACB90, 0xC98C48, 0x5C2E0E, 0xE0BA66, 21)
    if style == 11: return tex_look(0xF6EAC8, 0xE4CC92, 0x9A7438, 0x8A6414, 22)
    if style == 12: return tex_look(0x2A4A8C, 0x142C62, 0x050D25, 0xE2BC5A, 23)
    if style == 13: return tex_look(0x8A2434, 0x58101E, 0x1E040A, 0xE8C26A, 24)
    if style == 14: return tex_look(0x1E7A62, 0x0E4A3C, 0x031A14, 0xE8C26A, 25)
    L = lambda t, b, g, tx, ac, sb, dt, light=False: Look(rgb(t), rgb(b), A(g), rgb(tx), rgb(ac), rgb(sb), A(dt), light)
    if style == 1: return L(0x0E4A3C, 0x05261F, 0x3342C9A2, 0xFFF6DC, 0xE2BC5A, 0xCDE8DF, 0x55FFE9A8)
    if style == 2: return L(0xF7EBC6, 0xE7D29A, 0x33FFFFFF, 0x4A2F12, 0x8A6414, 0x6B4E26, 0x228A6414, True)
    if style == 3: return L(0x6B1020, 0x33060F, 0x33E0506A, 0xFFF1D6, 0xE8C26A, 0xF0D2D6, 0x55FFD9A8)
    if style == 4: return L(0x0E5A63, 0x052D33, 0x3340D0D0, 0xFFF6DC, 0xF0CC6A, 0xCFEBEC, 0x55FFF0C0)
    if style == 5: return L(0x1A1A1A, 0x000000, 0x22FFFFFF, 0xFFF3D0, 0xE2BC5A, 0xBDBDBD, 0x44FFFFFF)
    if style == 6: return L(0x4A1D7A, 0x220A42, 0x33B58CFF, 0xFFF3D8, 0xEBC862, 0xDCCBF2, 0x55FFE9A8)
    if style == 7: return L(0xE8C45A, 0xB8892A, 0x44FFFFFF, 0x3B2508, 0x5A3A08, 0x5E4313, 0x225A3A08, True)
    if style == 8: return L(0x5A3A22, 0x2A180B, 0x33D2A070, 0xFFF1D8, 0xE6C070, 0xE5D2BC, 0x55FFE0A0)
    if style == 9: return L(0x3B4A5E, 0x1B2431, 0x33A8C0E0, 0xFFF4DA, 0xE8C46A, 0xD3DBE6, 0x55FFFFFF)
    return L(0x10285F, 0x071533, 0x334A74D6, 0xFFF1C9, 0xE2BC5A, 0xC9D4F0, 0x66FFE9A8)


def fbm(fw, fh, seed):
    rng = np.random.default_rng(seed)
    out = np.zeros((fh, fw), np.float32)
    for (gx, gy), wt in zip(((5, 7), (13, 17), (40, 50)), (0.5, 0.3, 0.2)):
        g = rng.random((gy + 1, gx + 1)).astype(np.float32)
        v = np.arange(fh) / (fh - 1) * gy
        u = np.arange(fw) / (fw - 1) * gx
        y0 = np.minimum(v.astype(int), gy - 1)[:, None]
        x0 = np.minimum(u.astype(int), gx - 1)[None, :]
        fy = v[:, None] - y0
        fx = u[None, :] - x0
        fy = fy * fy * (3 - 2 * fy)
        fx = fx * fx * (3 - 2 * fx)
        a, b, c, d = g[y0, x0], g[y0, x0 + 1], g[y0 + 1, x0], g[y0 + 1, x0 + 1]
        top = a + (b - a) * fx
        out += wt * (top + ((c + (d - c) * fx) - top) * fy)
    return out


def up(field, w, h):
    return np.asarray(Image.fromarray(field).resize((w, h), Image.BILINEAR), np.float32)


def texture_bg(w, h, t):
    s = w / 1080.0
    fw, fh = 96, max(8, int(96 * h / w))
    cloud = up(fbm(fw, fh, t["seed"] * 7 + 1), w, h)
    blot = up(fbm(fw, fh, t["seed"] * 13 + 5), w, h)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - w / 2) / (0.62 * w)
    ny = (yy - h * 0.47) / (0.62 * h)
    d = np.sqrt(nx * nx + ny * ny) + (cloud - 0.5) * 0.35
    c, m, e = (np.array(t[k], np.float32) for k in ("center", "mid", "edge"))
    k1 = np.clip((d - 0.15) / 0.6, 0, 1)[..., None]
    k2 = np.clip((d - 0.75) / 0.45, 0, 1)[..., None]
    col = np.where((d <= 0.75)[..., None], c + (m - c) * k1, m + (e - m) * k2)
    col = np.where((d <= 0.15)[..., None], c, col)
    col = col * (1 + (blot - 0.5) * 0.14)[..., None]
    rng = np.random.default_rng(t["seed"])
    col += (rng.random((h, w, 1), dtype=np.float32) - 0.5) * 14
    col += (np.sin(2 * math.pi * xx / (5 * s)) + np.sin(2 * math.pi * yy / (5 * s)))[..., None]
    img = Image.fromarray(np.clip(col, 0, 255).astype("uint8"), "RGB").convert("RGBA")
    # specks + fibres
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    k = h / w
    dark = (60, 36, 10) if lum(t["center"]) > 0.22 else (0, 0, 0)
    for _ in range(int(500 * k)):
        x, y, r = rng.random() * w, rng.random() * h, (0.5 + rng.random() * 1.1) * s
        od.ellipse([x - r, y - r, x + r, y + r], fill=dark + (28 + int(rng.random() * 50),))
    for _ in range(int(180 * k)):
        x, y = rng.random() * w, rng.random() * h
        ln = (12 + rng.random() * 34) * s
        a = rng.random() * 6.2832
        od.line([(x, y), (x + math.cos(a) * ln, y + math.sin(a) * ln)], fill=(255, 248, 225, 18 + int(rng.random() * 24)), width=max(1, int((0.6 + rng.random() * 0.8) * s)))
    return Image.alpha_composite(img, ov).convert("RGB")


def paper_texture(img):
    w, h = img.size
    s = w / 1080.0
    rng = np.random.default_rng(11)
    base = img.convert("RGBA")
    for _ in range(38):
        x, y, r = rng.random() * w, rng.random() * h, (90 + rng.random() * 220) * s
        a = 10 + int(rng.random() * 16)
        col = (120, 84, 30, a) if rng.random() < 0.5 else (255, 250, 232, a + 4)
        R = int(r * 1.5)
        m = Image.new("L", (R * 2, R * 2), 0)
        ImageDraw.Draw(m).ellipse([R - r, R - r, R + r, R + r], fill=col[3])
        m = m.filter(ImageFilter.GaussianBlur(r * 0.35))
        base.paste(Image.new("RGBA", m.size, col[:3] + (255,)), (int(x - R), int(y - R)), m)
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for _ in range(260):
        x, y = rng.random() * w, rng.random() * h
        ln, ang = (14 + rng.random() * 40) * s, rng.random() * 6.2832
        col = (255, 255, 240, 40) if rng.integers(3) == 0 else (140, 100, 50, 18 + int(rng.random() * 22))
        od.line([(x, y), (x + math.cos(ang) * ln, y + math.sin(ang) * ln)], fill=col, width=max(1, int((0.6 + rng.random() * 0.9) * s)))
    for _ in range(380):
        x, y, r = rng.random() * w, rng.random() * h, (0.5 + rng.random() * 0.9) * s
        od.ellipse([x - r, y - r, x + r, y + r], fill=(110, 74, 24, 30 + int(rng.random() * 40)))
    base = Image.alpha_composite(base, ov)
    # aged edges: vignette + darker band
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt((xx - w / 2) ** 2 + (yy - h / 2) ** 2) / (max(w, h) * 0.78)
    va = np.clip((d - 0.55) / 0.45, 0, 1) * 0x58
    band = w * 0.07
    e = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    ba = np.clip(1 - e / band, 0, 1) * 0x40
    al = np.clip(va + ba, 0, 255).astype("uint8")
    shade = Image.new("RGBA", (w, h), (98, 62, 19, 0))
    shade.putalpha(Image.fromarray(al, "L"))
    return Image.alpha_composite(base, shade).convert("RGB")


def flat_bg(w, h, L):
    t = np.array(L.top, np.float32)
    b = np.array(L.bot, np.float32)
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    col = (t * (1 - y) + b * y) * np.ones((1, w, 1), np.float32)
    (gc, ga) = L.glow
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt((xx - w / 2) ** 2 + (yy - h * 0.42) ** 2) / (h * 0.55)
    a = (np.clip(1 - r, 0, 1) * ga / 255.0)[..., None]
    col = col * (1 - a) + np.array(gc, np.float32) * a
    rng = np.random.default_rng(99)
    col += rng.integers(-2, 3, (h, w, 1)).astype(np.float32)
    return Image.fromarray(np.clip(col, 0, 255).astype("uint8"), "RGB")


def font(path, size, rtl=False):
    return ImageFont.truetype(path, max(8, int(size)), layout_engine=ImageFont.Layout.RAQM)


def ink(d, text, f, rtl):
    kw = dict(direction="rtl", language="ur") if rtl else {}
    return d.textbbox((0, 0), text, font=f, anchor="ls", **kw)  # relative to baseline


def base_canvas(kind, style):
    w, h = SIZES[kind]
    L = look(style)
    if L.tex:
        img = texture_bg(w, h, L.tex)
    else:
        img = flat_bg(w, h, L)
    d = ImageDraw.Draw(img, "RGBA")
    if style == 2:
        img = paper_texture(img)
        d = ImageDraw.Draw(img, "RGBA")
    elif not L.tex:
        rng = np.random.default_rng(7)
        n = 420 if L.light else 90
        dc, da = L.dots
        for _ in range(n):
            x, y = rng.random() * w, rng.random() * h
            r = (0.8 + rng.random() * 1.6 if L.light else 0.8 + rng.random() * 2.2) * w / 1080
            d.ellipse([x - r, y - r, x + r, y + r], fill=dc + (da,))
    if kind != WALLPAPER:
        m1, m2 = w * 0.035, w * 0.055
        d.rounded_rectangle([m1, m1, w - m1, h - m1], radius=w * 0.03, outline=L.accent, width=max(1, round(w * 0.006)))
        d.rounded_rectangle([m2, m2, w - m2, h - m2], radius=w * 0.02, outline=L.accent, width=max(1, round(w * 0.0025)))
    return img, d, L, w, h


IG_NAME = "@alquran_kanzuliman"
LOGO = os.path.join(ROOT, "data", "app_logo.png")
_logo_cache = {}


def logo_img(px):
    if px not in _logo_cache:
        _logo_cache[px] = Image.open(LOGO).convert("RGBA").resize((px, px), Image.LANCZOS)
    return _logo_cache[px]


def ig_glyph(d, cx, cy, size, col):
    """Plain outline camera glyph (rounded square, lens, dot) used before the Instagram name."""
    r = size / 2
    lw = max(2, round(size * 0.1))
    d.rounded_rectangle([cx - r, cy - r, cx + r, cy + r], radius=size * 0.28, outline=col, width=lw)
    q = size * 0.24
    d.ellipse([cx - q, cy - q, cx + q, cy + q], outline=col, width=lw)
    dr = size * 0.065
    d.ellipse([cx + r * 0.52 - dr, cy - r * 0.52 - dr, cx + r * 0.52 + dr, cy - r * 0.52 + dr], fill=col)


PLAY_NAME = "Al-Quran (Kanzul-iman)"  # title as shown on the Play Store


PLAYLOGO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "play_logo.png")


def play_logo_img(px):
    im = Image.open(PLAYLOGO).convert("RGBA")
    r = px / im.height
    return im.resize((max(1, round(im.width * r)), px), Image.LANCZOS)


def brand_rows(d, img, L, w, h):
    """One line at the bottom: LEFT [Instagram] @alquran_kanzuliman | CENTRE app logo | RIGHT [Play] app name as on Play Store."""
    cy = h - w * 0.092
    lg = int(w * 0.046)
    gap = w * 0.011
    wide = w * 0.034  # space between a side block and the centre logo
    fi = font(F_ROMAN, w * 0.0178)
    iw = d.textlength(IG_NAME, font=fi)
    pw = d.textlength(PLAY_NAME, font=fi)
    gs = w * 0.026
    img.paste(logo_img(lg), (int(w / 2 - lg / 2), int(cy - lg / 2)), logo_img(lg))
    # left block, ends before the logo
    lx_end = w / 2 - lg / 2 - wide
    tx = lx_end - iw
    d.text((tx, cy), IG_NAME, font=fi, fill=L.foot, anchor="lm", stroke_width=1, stroke_fill=L.foot)
    ig_glyph(d, tx - gap - gs / 2, cy, gs, L.foot)
    # right block, starts after the logo
    rx = w / 2 + lg / 2 + wide
    pl = play_logo_img(int(gs * 1.15))
    img.paste(pl, (int(rx), int(cy - pl.height / 2)), pl)
    d.text((rx + pl.width + gap, cy), PLAY_NAME, font=fi, fill=L.foot, anchor="lm", stroke_width=1, stroke_fill=L.foot)
    return cy


def footer(d, L, w, h, kind, by, img):
    row = h - w * 0.092
    if by.strip():
        l2y = row - w * 0.040
        l1y = l2y - w * 0.022
        dy = l1y - w * 0.030
    else:
        dy = row - w * 0.052
    d.rectangle([w / 2 - w * 0.07, dy, w / 2 + w * 0.07, dy + w * 0.004], fill=L.accent)
    if by.strip():
        cut = by.find(" (")
        a, b = (by[:cut].strip(), by[cut:].strip()) if cut > 0 else (by, "")
        fs = font(F_SMALL, w * 0.0145)
        mw = max(d.textlength(a, font=fs), d.textlength(b, font=fs) if b else 0)
        if mw > w * 0.8:
            fs = font(F_SMALL, w * 0.0145 * w * 0.8 / mw)
        if b:
            d.text((w / 2, l1y), a, font=fs, fill=L.sub, anchor="ms")
            d.text((w / 2, l2y), b, font=fs, fill=L.sub, anchor="ms")
        else:
            d.text((w / 2, l2y), a, font=fs, fill=L.sub, anchor="ms")
    brand_rows(d, img, L, w, h)


def render_promo(kind, style, heading="Quran Kanzul-Iman"):
    """App card in the same design: Urdu title, app name, short list, 'Download on Google Play' button."""
    img, d, L, w, h = base_canvas(kind, style)
    cy = h * (0.30 if kind != DP else 0.20)
    fu = font(F_MEHR, w * 0.085)
    bb = ink(d, "قرآنِ کریم  –  کنزالایمان", fu, True)
    d.text((w / 2 - (bb[0] + bb[2]) / 2, cy), "قرآنِ کریم  –  کنزالایمان", font=fu, fill=L.text, anchor="ls", direction="rtl", language="ur")
    d.rectangle([w / 2 - w * 0.07, cy + w * 0.06, w / 2 + w * 0.07, cy + w * 0.064], fill=L.accent)
    ft = font(F_ROMAN, w * 0.058)
    d.text((w / 2, cy + w * 0.16), heading, font=ft, fill=L.accent, anchor="ms", stroke_width=1, stroke_fill=L.accent)
    fl = font(F_ROMAN, w * 0.032)
    for i, t in enumerate(["Quran with Kanzul-Iman translation", "Namaz guide  -  Hifz  -  Islamic baby names", "Wallpapers  -  Naat  -  Arabic words"]):
        d.text((w / 2, cy + w * 0.26 + i * w * 0.055), t, font=fl, fill=L.text, anchor="ms")
    bw, bh = w * 0.62, w * 0.10
    bx, by = (w - bw) / 2, cy + w * 0.43
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=bh / 2, outline=L.accent, width=4)
    d.text((w / 2, by + bh / 2), "Download on Google Play", font=font(F_ROMAN, w * 0.034), fill=L.text, anchor="mm")
    d.text((w / 2, by + bh + w * 0.06), "Search:  Al-Quran (Kanzul-Iman)", font=font(F_ROMAN, w * 0.027), fill=L.sub, anchor="ms")
    footer(d, L, w, h, kind, "", img)
    return img


def render_feature(kind, style, title, bullets, tag="", step=0.075, top=None):
    """Feature card for promotion posts (same design, English text from the Play Store listing)."""
    img, d, L, w, h = base_canvas(kind, style)
    cy = h * (0.30 if kind != DP else 0.22) if top is None else h * (top if kind == DP else top + 0.08)
    if tag:
        d.text((w / 2, cy - w * 0.09), tag, font=font(F_ROMAN, w * 0.028), fill=L.sub, anchor="ms")
    ft = font(F_ROMAN, w * 0.066)
    tw_ = d.textlength(title, font=ft)
    if tw_ > w * 0.78:
        ft = font(F_ROMAN, w * 0.066 * w * 0.78 / tw_)
    d.text((w / 2, cy), title, font=ft, fill=L.accent, anchor="ms", stroke_width=1, stroke_fill=L.accent)
    d.rectangle([w / 2 - w * 0.07, cy + w * 0.03, w / 2 + w * 0.07, cy + w * 0.034], fill=L.accent)
    fl = font(F_ROMAN, w * 0.036)
    y = cy + w * 0.13
    for t in bullets:
        if d.textlength(t, font=fl) > w * 0.78:
            f2 = font(F_ROMAN, w * 0.036 * w * 0.78 / d.textlength(t, font=fl))
        else:
            f2 = fl
        d.text((w / 2, y), t, font=f2, fill=L.text, anchor="ms")
        y += w * step
    footer(d, L, w, h, kind, "", img)
    return img


def wrap(d, text, f, maxw, rtl=False, lang="en"):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        kw = dict(direction="rtl", language=lang) if rtl else {}
        if d.textlength(t, font=f, **kw) > maxw and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


def _fit(d, text, path, size, maxw, rtl, lang):
    f = font(path, size, rtl)
    kw = dict(direction="rtl", language=lang) if rtl else {}
    tw_ = d.textlength(text, font=f, **kw)
    if tw_ > maxw:
        f = font(path, size * maxw / tw_, rtl)
    return f


def _centre_rtl(d, cx, y, text, f, fill, lang):
    bb = ink(d, text, f, True)
    d.text((cx - (bb[0] + bb[2]) / 2, y), text, font=f, fill=fill, anchor="ls", direction="rtl", language=lang)


def render_learn(kind, style, tag, big, big_font, big_lang, roman, en, ur, small="", badge="", big_size=0.15):
    """'Arabic word of the day' / 'Baby name of the day' card."""
    img, d, L, w, h = base_canvas(kind, style)
    cy = h * (0.125 if kind == DP else 0.27)
    d.text((w / 2, cy), tag, font=font(F_ROMAN, w * 0.03), fill=L.sub, anchor="ms")
    fb = _fit(d, big, big_font, w * big_size, w * 0.60, True, big_lang)
    y = cy + w * 0.20
    _centre_rtl(d, w / 2, y, big, fb, L.text, big_lang)
    y += w * 0.125
    fr = _fit(d, roman, F_ROMAN, w * 0.06, w * 0.8, False, "en")
    d.text((w / 2, y), roman, font=fr, fill=L.accent, anchor="ms", stroke_width=1, stroke_fill=L.accent)
    y += w * 0.04
    d.rectangle([w / 2 - w * 0.07, y, w / 2 + w * 0.07, y + w * 0.004], fill=L.accent)
    y += w * 0.06
    en = en.replace("\ufdfa", "(SAW)")
    fe = font(F_ROMAN, w * 0.034)
    for ln in wrap(d, en, fe, w * 0.76)[:2]:
        d.text((w / 2, y), ln, font=fe, fill=L.text, anchor="ms")
        y += w * 0.05
    y += w * 0.03
    fu = font(F_MEHR, w * 0.046, True)
    for ln in wrap(d, ur, fu, w * 0.74, True, "ur")[:2]:
        _centre_rtl(d, w / 2, y, ln, fu, L.text, "ur")
        y += w * 0.085
    if small:
        d.text((w / 2, y + w * 0.01), small, font=font(F_ROMAN, w * 0.026), fill=L.sub, anchor="ms")
    if badge:
        fb_ = font(F_ROMAN, w * 0.029)
        bw_ = d.textlength(badge, font=fb_) + w * 0.07
        bh_ = w * 0.062
        cyb = h - w * 0.218
        d.rounded_rectangle([w / 2 - bw_ / 2, cyb - bh_ / 2, w / 2 + bw_ / 2, cyb + bh_ / 2], radius=bh_ / 2, outline=L.accent, width=3)
        d.text((w / 2, cyb), badge, font=fb_, fill=L.accent, anchor="mm", stroke_width=1, stroke_fill=L.accent)
    footer(d, L, w, h, kind, "", img)
    return img


def render_ayat(kind, style, tag, ar, surah, num, ur):
    """Quran1.4.18: 'Ayat of the day' = Arabic ayat + Urdu translation (Kanzul-Iman), sizes shrink until everything fits."""
    try:  # Quran1.4.47: same look as the app's Home banner (felt patch, embossed gold Arabic, tajweed colours)
        import json as _j, felt_ayat
        s_, a_ = [int(x) for x in num.split(":")]
        raw = _j.load(open(os.path.join(ROOT, "data", "indopak_ayahs.json"), encoding="utf-8"))[str(s_)][a_ - 1]
        card = felt_ayat.card_png(raw, surah, num, ur, "/tmp/_ayat_card.png")
        img, d, L, w, h = base_canvas(kind, style)
        cw = int(w * 0.92); ch = int(card.height * cw / card.width)
        if ch > h * 0.62:
            ch = int(h * 0.62); cw = int(card.width * ch / card.height)
        card = card.resize((cw, ch), Image.LANCZOS)
        y = int(h * 0.50 - ch / 2) if kind != DP else int((h - ch) / 2)
        img.paste(card, (int((w - cw) / 2), y), card)
        footer(ImageDraw.Draw(img, "RGBA"), L, w, h, kind, "", img)
        return img
    except Exception as _e:
        print("felt ayat failed, using plain card:", _e)
    img, d, L, w, h = base_canvas(kind, style)
    top = h * (0.10 if kind == DP else 0.16)
    bottom = h - w * 0.27
    d.text((w / 2, top), tag, font=font(F_ROMAN, w * 0.03), fill=L.sub, anchor="ms")
    y0 = top + w * 0.03
    sa, su = 0.075, 0.05
    while True:
        fa, fu = font(F_NASKH, w * sa), font(F_MEHR, w * su, True)
        la = wrap(d, ar, fa, w * 0.84, True, "ar")
        lu = wrap(d, ur, fu, w * 0.80, True, "ur")
        ha, hu = len(la) * w * sa * 1.75, len(lu) * w * su * 1.9
        if y0 + ha + hu + w * 0.14 <= bottom or (sa <= 0.03 and su <= 0.026):
            break
        if sa > 0.03: sa -= 0.003
        if su > 0.026: su -= 0.002
    y = y0 + w * sa * 1.3
    for ln in la:
        _centre_rtl(d, w / 2, y, ln, fa, L.text, "ar")
        y += w * sa * 1.75
    y += w * 0.01
    ref = f"Surah {surah}  -  {num}"
    d.text((w / 2, y), ref, font=font(F_ROMAN, w * 0.034), fill=L.accent, anchor="ms", stroke_width=1, stroke_fill=L.accent)
    y += w * 0.03
    d.rectangle([w / 2 - w * 0.07, y, w / 2 + w * 0.07, y + w * 0.004], fill=L.accent)
    y += w * 0.07
    for ln in lu:
        _centre_rtl(d, w / 2, y, ln, fu, L.text, "ur")
        y += w * su * 1.9
    d.text((w / 2, y - w * 0.02), "Urdu translation: Kanzul-Iman", font=font(F_ROMAN, w * 0.024), fill=L.sub, anchor="ms")
    footer(d, L, w, h, kind, "", img)
    return img


def render_screen(kind, style, shot_path, title, lines):
    """The real Home screen of the app (cropped: no status bar, no navigation bar) with a few lines next to / under it."""
    img, d, L, w, h = base_canvas(kind, style)
    shot = Image.open(shot_path).convert("RGB")
    shot = shot.crop((0, 100, shot.width, 2215))
    if kind == DP:
        sh = int(h * 0.68)
        sw = int(sh * shot.width / shot.height)
        x, y = int(w * 0.11), int(h * 0.09)
    else:
        sh = int(h * 0.58)
        sw = int(sh * shot.width / shot.height)
        x, y = int((w - sw) / 2), int(h * 0.07)
    shot = shot.resize((sw, sh), Image.LANCZOS)
    r = int(w * 0.035)
    m = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, sw - 1, sh - 1], radius=r, fill=255)
    bw_ = max(4, int(w * 0.006))
    d.rounded_rectangle([x - bw_, y - bw_, x + sw + bw_, y + sh + bw_], radius=r + bw_, fill=L.accent)
    img.paste(shot, (x, y), m)
    d = ImageDraw.Draw(img, "RGBA")
    ft = font(F_ROMAN, w * 0.046)
    fl = font(F_ROMAN, w * 0.03)
    if kind == DP:
        cx = (x + sw + w * 0.045 + w - w * 0.075) / 2
        maxw = (w - w * 0.075) - (x + sw + w * 0.045)
        ty = y + sh * 0.22
        d.text((cx, ty), title, font=ft, fill=L.accent, anchor="ms", stroke_width=1, stroke_fill=L.accent)
        d.rectangle([cx - w * 0.05, ty + w * 0.02, cx + w * 0.05, ty + w * 0.024], fill=L.accent)
        yy = ty + w * 0.09
        for t in lines:
            for ln in wrap(d, t, fl, maxw):
                d.text((cx, yy), ln, font=fl, fill=L.text, anchor="ms")
                yy += w * 0.045
            yy += w * 0.025
    else:
        ty = y + sh + w * 0.10
        d.text((w / 2, ty), title, font=ft, fill=L.accent, anchor="ms", stroke_width=1, stroke_fill=L.accent)
        yy = ty + w * 0.075
        for t in lines:
            d.text((w / 2, yy), t, font=fl, fill=L.text, anchor="ms")
            yy += w * 0.055
    footer(d, L, w, h, kind, "", img)
    return img


def render(lines, by, kind, style, roman=False):
    img, d, L, w, h = base_canvas(kind, style)
    tall = kind != DP
    path = F_ROMAN if roman else F_MEHR
    box_w = int(w * 0.68)
    box_h = h * (0.44 if tall else 0.47)
    size = w * ((0.040 if kind == WALLPAPER else 0.046) if roman else (0.050 if kind == WALLPAPER else 0.068))
    n = len(lines)
    spacing = (1.6 if n <= 2 else 1.4 if n <= 4 else 1.25) if roman else (1.55 if n <= 2 else 1.25 if n <= 4 else 1.0)
    min_size = w * 0.03 if n <= 2 else w * 0.02
    rtl = not roman

    def layout(sz, sp):
        f = font(path, sz)
        asc, desc = f.getmetrics()
        lh = (asc + desc) * sp
        return f, asc, lh

    def widest(f):
        return max(ink(d, t, f, rtl)[2] - ink(d, t, f, rtl)[0] for t in lines)

    def tight(sz):
        if n > 2:
            return spacing
        m = 0.70
        while m < spacing:
            f, asc, lh = layout(sz, m)
            ok = True
            for i in range(n - 1):
                a = ink(d, lines[i], f, rtl)
                b = ink(d, lines[i + 1], f, rtl)
                if (lh + b[1]) - a[3] < sz * 0.07:
                    ok = False
            if ok:
                return m
            m += 0.02
        return spacing

    while True:
        sp = tight(size)
        f, asc, lh = layout(size, sp)
        height = lh * n
        if (height <= box_h and widest(f) <= box_w) or size <= min_size:
            break
        size *= 0.94
    top = h * (0.47 if tall else 0.46) - height / 2
    kw = dict(direction="rtl", language="ur") if rtl else {}
    for i, t in enumerate(lines):
        base = top + i * lh + (lh - (asc + f.getmetrics()[1])) + asc  # baseline: line box bottom aligned like StaticLayout
        base = top + i * lh + lh - f.getmetrics()[1]
        bb = ink(d, t, f, rtl)
        d.text((w / 2 - (bb[0] + bb[2]) / 2, base), t, font=f, fill=L.text, anchor="ls", **kw)
    footer(d, L, w, h, kind, by, img)
    return img
