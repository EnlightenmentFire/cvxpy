# -*- coding: utf-8 -*-
"""场景用的小工具：素材裁切与缓存、推近摇移、名字卡、气泡、印章、箭头等。"""
import os, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageChops
from style import *

Image.MAX_IMAGE_PIXELS = None
RAW = f"{WORK}/assets/raw"; SCR = f"{WORK}/assets/screens"; PREP = f"{WORK}/assets/prep"
os.makedirs(PREP, exist_ok=True)

# 名字 -> (文件, 裁切比例 x0,y0,x1,y1, 最长边像素)
ASSETS = {
    "paper_full":   (f"{RAW}/nyt1907_alt_san_antonio_daily_light_1907-03-11_p1.jpg", (0.02, 0.02, 0.98, 0.98), 2600),
    "paper_art":    (f"{RAW}/nyt1907_alt_san_antonio_daily_light_1907-03-11_p1_article_crop.jpg", (0, 0, 1, 1), 1480),
    "am_title":     (f"{RAW}/american_medicine_1907_title_page.jpg", (0.0, 0.0, 1.0, 0.62), 1600),
    "am_mac":       (f"{RAW}/american_medicine_1907_macdougall_article_p240.jpg", (0.0, 0.0, 0.53, 0.72), 1700),
    "am_clarke":    (f"{RAW}/american_medicine_1907_clarke_rebuttal_p275.jpg", (0.0, 0.62, 1.0, 0.97), 1700),
    "scale":        (f"{RAW}/scale_fairbanks_1882_*leaf48.jpg", (0.13, 0.15, 0.87, 0.77), 1700),
    "bat":          (f"{RAW}/bat_brehms_thierleben_1876_*leaf351.jpg", (0.08, 0.10, 0.92, 0.915), 1900),
    "bat2":         (f"{RAW}/bat_brehms_thierleben_1876_*leaf368.jpg", (0.07, 0.25, 0.93, 0.66), 1700),
    "descartes":    (f"{RAW}/descartes_pineal_de_homine_1677_*leaf220.jpg", (0.07, 0.13, 0.80, 0.83), 1700),
    "vesalius":     (f"{RAW}/vesalius_brain_fabrica_1543_*leaf630.jpg", (0.10, 0.235, 0.66, 0.535), 1500),
    "vesalius_top": (f"{RAW}/vesalius_brain_fabrica_1543_*leaf632.jpg", (0.13, 0.40, 0.67, 0.705), 1400),
    "cajal_pyr":    (f"{RAW}/cajal_pyramidal_neuron_fig344_histologie_1911_leaf*.jpg", (0.40, 0.085, 0.80, 0.775), 1900),
    "cajal_betz":   (f"{RAW}/cajal_betz_pyramidal_cell_fig369_histologie_*.jpg", (0.18, 0.08, 0.92, 0.80), 1900),
    "earth":        (f"{RAW}/earth_night_black_marble_2012_asia_australia.jpg", (0.04, 0.04, 0.96, 0.96), 1700),
    "flywire":      (f"{RAW}/flywire_nature2024_fig1a_brain_crop.png", (0, 0, 1, 1), 1640),
    "scr_turing":   (f"{SCR}/arxiv_turing.png", (0.0, 0.045, 0.70, 0.52), 1700),
    "scr_butlin":   (f"{SCR}/arxiv_butlin.png", (0.0, 0.045, 0.86, 0.60), 1700),
    "scr_nature":   (f"{SCR}/nature_cogitate.png", (0.0, 0.0, 1.0, 0.72), 1700),
    "scr_reason":   (f"{SCR}/anthropic_reasoning.png", (0.0, 0.07, 1.0, 0.80), 1700),
    "scr_intro":    (f"{SCR}/anthropic_introspection.png", (0.0, 0.07, 1.0, 0.80), 1700),
    "worm":         (f"{RAW}/celegans_nasa_KSC-03pd1358.jpg", (0.20, 0.20, 0.74, 0.82), 1300),
    "nat_title":    (f"{SCR}/nature_cogitate.png", (0.0, 0.245, 1.0, 0.425), 1640),
    "ti_reason":    (f"{SCR}/anthropic_reasoning.png", (0.04, 0.165, 0.96, 0.30), 1640),
    "ti_intro":     (f"{SCR}/anthropic_introspection.png", (0.04, 0.165, 0.96, 0.30), 1640),
    "ti_emotion":   (f"{SCR}/anthropic_emotion.png", (0.04, 0.175, 0.96, 0.335), 1640),
    "scr_emotion":  (f"{SCR}/anthropic_emotion.png", (0.0, 0.07, 1.0, 0.84), 1700),
}


@functools.lru_cache(maxsize=None)
def IM(name):
    import glob
    path, (x0, y0, x1, y1), mx = ASSETS[name]
    cache = f"{PREP}/{name}.png"
    if os.path.exists(cache): return Image.open(cache).convert("RGBA")
    p = glob.glob(path)[0]
    im = Image.open(p).convert("RGB"); w, h = im.size
    im = im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))
    s = mx / max(im.size)
    if s < 1: im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    im = im.convert("RGBA"); im.save(cache)
    return im


@functools.lru_cache(maxsize=None)
def INKIM(name, color=INK, gamma=1.0, thr=245):
    """线刻版画转成「墨线」：白底变透明，墨色统一，可以叠在米白面板上。"""
    g = np.asarray(IM(name).convert("L"), np.float32)
    a = np.clip((thr - g) / thr, 0, 1) ** gamma * 255
    out = np.zeros(g.shape + (4,), np.uint8); out[..., 0], out[..., 1], out[..., 2] = color; out[..., 3] = a.astype(np.uint8)
    return Image.fromarray(out)


@functools.lru_cache(maxsize=None)
def KEYED(name, thr=28):
    """白底的科学图（FlyWire）抠成透明底，放到暗色面板上。"""
    a = np.asarray(IM(name).convert("RGB"), np.int32)
    dist = np.sqrt(((255 - a) ** 2).sum(-1))
    al = np.clip((dist - thr) / 60.0, 0, 1) * 255
    out = np.dstack([a.astype(np.uint8), al.astype(np.uint8)])
    return Image.fromarray(out, "RGBA")


@functools.lru_cache(maxsize=256)
def _mask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255); return m


@functools.lru_cache(maxsize=64)
def _shadow(w, h, r, blur=18, strength=120):
    pad = blur * 3
    m = Image.new("L", (w + pad * 2, h + pad * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle([pad, pad + 8, pad + w, pad + h + 8], r, fill=strength)
    m = m.filter(ImageFilter.GaussianBlur(blur))
    s = Image.new("RGBA", m.size, (10, 10, 24, 0)); s.putalpha(m); return s, pad


def fade(im, a):
    if a >= 0.999: return im
    r, g, b, al = im.split(); al = al.point(lambda v: int(v * a)); return Image.merge("RGBA", (r, g, b, al))


def put(L, im, xy, a=1.0):
    """把 RGBA 小图贴到层上，a 是整体透明度。"""
    if a <= 0.003: return
    x, y = int(round(xy[0])), int(round(xy[1]))
    im = fade(im, a)
    # 裁到画布内
    sx0, sy0 = max(0, -x), max(0, -y); sx1, sy1 = min(im.width, W - x), min(im.height, H - y)
    if sx1 <= sx0 or sy1 <= sy0: return
    if (sx0, sy0, sx1, sy1) != (0, 0, im.width, im.height): im = im.crop((sx0, sy0, sx1, sy1))
    L.alpha_composite(im, (x + sx0, y + sy0))


def kb(L, im, box, zoom=1.0, focus=(0.5, 0.5), a=1.0, radius=18, shadow=True, border=None, fit="cover"):
    """推近摇移：把 im 的一个窗口放进 box=(x0,y0,x1,y1)。zoom=1 时刚好铺满（cover）或放全（contain）。focus 是窗口中心在原图里的比例位置。"""
    if a <= 0.003: return
    x0, y0, x1, y1 = [int(round(v)) for v in box]; bw, bh = x1 - x0, y1 - y0
    iw, ih = im.size
    s = (max(bw / iw, bh / ih) if fit == "cover" else min(bw / iw, bh / ih)) * zoom
    cw, ch = min(iw, bw / s), min(ih, bh / s)
    cx = min(max(focus[0] * iw, cw / 2), iw - cw / 2); cy = min(max(focus[1] * ih, ch / 2), ih - ch / 2)
    ow, oh = int(round(cw * s)), int(round(ch * s))
    tile = im.resize((ow, oh), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), reducing_gap=2.0)
    ox, oy = x0 + (bw - ow) // 2, y0 + (bh - oh) // 2
    if shadow:
        sh, pad = _shadow(ow, oh, radius); put(L, sh, (ox - pad, oy - pad), a)
    if radius:
        m = _mask(ow, oh, radius)
        if tile.mode == "RGBA": m = ImageChops.multiply(m, tile.getchannel("A"))
        tile = tile.copy(); tile.putalpha(m)
    put(L, tile, (ox, oy), a)
    if border:
        ImageDraw.Draw(L).rounded_rectangle([ox, oy, ox + ow - 1, oy + oh - 1], radius, outline=col(border, 255 * a), width=3)
    return (ox, oy, ox + ow, oy + oh)


def fit_im(im, box, a=1.0, L=None, anchor="mm"):
    """整张图等比放进 box（不裁），返回实际矩形。用于墨线版画。"""
    x0, y0, x1, y1 = box; bw, bh = x1 - x0, y1 - y0
    s = min(bw / im.width, bh / im.height); ow, oh = int(im.width * s), int(im.height * s)
    key = (id(im), ow, oh)
    t = _resized(im, ow, oh)
    ox = x0 + (bw - ow) // 2 if anchor[0] == "m" else (x0 if anchor[0] == "l" else x1 - ow)
    oy = y0 + (bh - oh) // 2 if anchor[1] == "m" else (y0 if anchor[1] == "t" else y1 - oh)
    if L is not None: put(L, t, (ox, oy), a)
    return (ox, oy, ox + ow, oy + oh)


_RS = {}
def _resized(im, ow, oh):
    k = (id(im), ow, oh)
    if k not in _RS: _RS[k] = im.resize((ow, oh), Image.LANCZOS)
    return _RS[k]


# ------------------------------------------------------------------ 文字块
def wrap(s, size, font, maxw):
    f = F(font, size); out = []; cur = ""
    for para in s.split("\n"):
        cur = ""
        for ch in para:
            if f.getlength(cur + ch) > maxw and cur:
                if ch in "，。、？！：；」》）" : cur += ch; out.append(cur); cur = ""; continue
                out.append(cur); cur = ch
            else: cur += ch
        if cur: out.append(cur)
    return out


def para(d, s, xy, size, font=SANS, fill=INK, a=255, maxw=800, lh=1.45, anchor="l"):
    lines = wrap(s, size, font, maxw); y = xy[1]
    for ln in lines:
        T(d, ln, (xy[0], y), size, font, fill, anchor + "a", a); y += size * lh
    return y


def namecard(d, x, y, name, sub=None, a=255, en=None, size=84, light=False):
    """名字卡：宋体名字，黄短线，灰蓝小字。人物不用照片。"""
    fg = WHITE if light else INK; sg = (190, 194, 230) if light else SLATE
    T(d, name, (x, y), size, SERIFB, fg, "la", a)
    wn = tw(name, size, SERIFB)
    if en: T(d, en, (x + wn + 22, y + size * 0.72), 30, MED, sg, "ls", a)
    d.rectangle([x, y + size * 1.32, x + 96 * (a / 255), y + size * 1.32 + 7], fill=col(SUN, a))
    if sub: T(d, sub, (x, y + size * 1.32 + 28), 36, SANS, sg, "la", a)


def chip(d, s, xy, a=255, fill=INK, fg=WHITE, size=34, pad=22, anchor="l", font=SANS):
    w = tw(s, size, font) + pad * 2; h = size + 26
    x = xy[0] if anchor == "l" else (xy[0] - w / 2 if anchor == "m" else xy[0] - w)
    d.rounded_rectangle([x, xy[1], x + w, xy[1] + h], h / 2, fill=col(fill, a))
    T(d, s, (x + w / 2, xy[1] + h / 2 - 1), size, font, fg, "mm", a)
    return w


def bubble(d, box, lines, a=255, fill=(228, 229, 236), fg=INK, size=44, tail="l", font=SANS, lh=1.4, pad=30):
    """评论气泡：中性灰，不仿任何真实平台。"""
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, 30, fill=col(fill, a))
    if tail == "l": d.polygon([(x0 + 40, y1 - 4), (x0 + 30, y1 + 34), (x0 + 84, y1 - 4)], fill=col(fill, a))
    elif tail == "r": d.polygon([(x1 - 40, y1 - 4), (x1 - 30, y1 + 34), (x1 - 84, y1 - 4)], fill=col(fill, a))
    if isinstance(lines, str): lines = wrap(lines, size, font, x1 - x0 - pad * 2)
    y = y0 + pad - 4
    for ln in lines:
        T(d, ln, (x0 + pad, y), size, font, fg, "la", a); y += size * lh


@functools.lru_cache(maxsize=64)
def _stamp(text, size, color, angle):
    f = F(SERIFB, size); w = int(f.getlength(text)) + 56; h = size + 44
    im = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, w + 3, h + 3], 12, outline=col(color, 235), width=7)
    d.text(((w + 8) / 2, (h + 8) / 2 - 3), text, font=f, fill=col(color, 235), anchor="mm")
    return im.rotate(angle, expand=True, resample=Image.BICUBIC)


def stamp(L, text, center, k, size=64, color=CORAL, angle=-12):
    """印章：k 从 0 到 1，先大后落定。"""
    if k <= 0: return
    im = _stamp(text, size, color, angle)
    s = 1.0 + 0.5 * (1 - eout(k / 0.5))
    if s > 1.01: im = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
    put(L, im, (center[0] - im.width / 2, center[1] - im.height / 2), clamp(k / 0.25))


def arrow(d, p0, p1, k=1.0, fill=INK, width=6, head=22, a=255):
    if k <= 0 or a <= 0: return
    x = lerp(p0[0], p1[0], k); y = lerp(p0[1], p1[1], k)
    d.line([p0, (x, y)], fill=col(fill, a), width=width)
    if k > 0.6:
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        for s in (-1, 1):
            d.line([(x, y), (x - head * math.cos(ang + s * 0.5), y - head * math.sin(ang + s * 0.5))], fill=col(fill, a), width=width)


def tick(d, c, r, k=1.0, fill=MINT, width=9, a=255):
    if k <= 0: return
    x, y = c; pts = [(x - r * 0.55, y), (x - r * 0.12, y + r * 0.42), (x + r * 0.6, y - r * 0.45)]
    k2 = clamp(k * 2); d.line([pts[0], (lerp(pts[0][0], pts[1][0], k2), lerp(pts[0][1], pts[1][1], k2))], fill=col(fill, a), width=width)
    if k > 0.5:
        k3 = clamp(k * 2 - 1); d.line([pts[1], (lerp(pts[1][0], pts[2][0], k3), lerp(pts[1][1], pts[2][1], k3))], fill=col(fill, a), width=width)


def cross(d, c, r, k=1.0, fill=CORAL, width=9, a=255):
    if k <= 0: return
    x, y = c; k2 = clamp(k * 2); k3 = clamp(k * 2 - 1)
    d.line([(x - r * 0.5, y - r * 0.5), (x - r * 0.5 + r * k2, y - r * 0.5 + r * k2)], fill=col(fill, a), width=width)
    if k3 > 0: d.line([(x + r * 0.5, y - r * 0.5), (x + r * 0.5 - r * k3, y - r * 0.5 + r * k3)], fill=col(fill, a), width=width)


def hl(d, x, y, w, h, k, fill=SUN, a=255, r=10):
    """黄底扫过"""
    if k <= 0: return
    d.rounded_rectangle([x, y, x + w * ease(k), y + h], r, fill=col(fill, a))


def bignum(d, s, xy, size, fill=INK, a=255, anchor="mm"):
    T(d, s, xy, size, DISPLAY, fill, anchor, a)


def person(d, cx, cy, s=1.0, fill=INK, a=255, head=True):
    """极简人形（头加肩），不指向任何真人。"""
    r = 34 * s
    if head: d.ellipse([cx - r, cy - 2.6 * r, cx + r, cy - 0.6 * r], fill=col(fill, a))
    d.pieslice([cx - 2.0 * r, cy - 0.35 * r, cx + 2.0 * r, cy + 3.4 * r], 180, 360, fill=col(fill, a))


def screen(d, box, a=255, fill=(40, 44, 86), frame=INK, r=18):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, r, fill=col(frame, a))
    d.rounded_rectangle([x0 + 10, y0 + 10, x1 - 10, y1 - 10], r - 6, fill=col(fill, a))
