# -*- coding: utf-8 -*-
"""材料库：把画面做成「灯下的档案桌」。
纸（程序生成的旧纸纹理）、扫描件、手绘线（铅笔 / 红笔）、排线、荧光笔、印章、字条、胶带；
再加一盏灯、暗角和胶片颗粒。所有图解都画在纸上，不用扁平图标和圆角卡片。"""
import os, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from style import *
from scenelib import IM, INKIM, KEYED, put, fade, fit_im, kb, wrap

KAI = f"{FD}/LXGWWenKai-Bold.ttf"; KAIR = f"{FD}/LXGWWenKai-Regular.ttf"      # 手写感的楷体：批注
HAND = f"{FD}/LongCang-Regular.ttf"                                            # 行书：随手写的大字
TYPE = f"{FD}/SpecialElite-Regular.ttf"; COUR = f"{FD}/CourierPrime-Regular.ttf"  # 打字机
ABRIL = f"{FD}/AbrilFatface-Regular.ttf"                                       # 大数字
OLD = f"{FD}/OldStandard-Regular.ttf"; OLDB = f"{FD}/OldStandard-Bold.ttf"; OLDI = f"{FD}/OldStandard-Italic.ttf"

PAPER = (233, 224, 203); PAPER2 = (224, 212, 186); CARDW = (240, 235, 220); KRAFT = (196, 170, 128)
INKC = (30, 27, 26); PENCIL = (62, 60, 66); RED = (188, 42, 34); BLUEINK = (38, 62, 120); MARK = (255, 208, 52)
DESK = (17, 16, 21); CHALK = (236, 232, 220); GLOW = (255, 206, 92); CYAN = (120, 200, 255)
SY0, SY1 = 236, 1296          # 舞台（桌面）上下边
SCY = (SY0 + SY1) // 2


# ------------------------------------------------------------------ 噪声、纸
def _noise(h, w, scale, seed):
    rng = np.random.default_rng(seed)
    small = (rng.random((h // scale + 3, w // scale + 3)) * 255).astype(np.uint8)
    return np.asarray(Image.fromarray(small).resize((w, h), Image.BICUBIC), np.float32) / 255.0


@functools.lru_cache(maxsize=256)
def paper(w, h, tone=PAPER, seed=0, aged=1.0, lines=None, edge=1.0):
    """一张旧纸：云状色差、细颗粒、纸边发暗、几处水渍，边缘不齐。lines: None / 'grid' / 'ruled'"""
    w, h = int(w), int(h); rng = np.random.default_rng(seed + 17)
    n1 = _noise(h, w, 110, seed); n2 = _noise(h, w, 18, seed + 1); g = rng.normal(0, 1, (h, w)).astype(np.float32)
    v = 1 + (n1 - 0.5) * 0.11 * aged + (n2 - 0.5) * 0.05 + g * 0.016
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    v *= 1 - 0.15 * aged * np.exp(-dist / 30.0)
    rgb = np.empty((h, w, 3), np.float32)
    for c in range(3): rgb[..., c] = tone[c] * v
    for _ in range(int(round(2 * aged + 0.4))):       # 水渍
        cx, cy, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(40, 150)
        b = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r))) * rng.uniform(0.03, 0.07) * aged
        rgb[..., 0] -= 200 * b * 0.5; rgb[..., 1] -= 200 * b * 0.75; rgb[..., 2] -= 200 * b
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB")
    if lines:
        d = ImageDraw.Draw(im, "RGBA")
        if lines == "grid":
            for x in range(40, w, 40): d.line([(x, 0), (x, h)], fill=(90, 120, 150, 30), width=1)
            for y in range(40, h, 40): d.line([(0, y), (w, y)], fill=(90, 120, 150, 30), width=1)
        elif lines == "ruled":
            for y in range(70, h - 10, 52): d.line([(14, y), (w - 14, y)], fill=(70, 100, 150, 70), width=2)
            d.line([(54, 0), (54, h)], fill=(190, 60, 60, 80), width=2)
    n3 = _noise(h, w, 26, seed + 5)
    al = np.clip((dist - 1.5 + (n3 - 0.5) * edge * 5) / 1.4, 0, 1)
    im.putalpha(Image.fromarray((al * 255).astype(np.uint8)))
    return im


@functools.lru_cache(maxsize=512)
def _rot(key, ang, sh):
    """旋转后的纸片和它的影子。key 是 (生成函数名, 参数…) 元组，由 obj() 解析。"""
    im = _OBJ[key]
    if abs(ang) > 0.05: im = im.rotate(ang, expand=True, resample=Image.BICUBIC)
    shadow = None
    if sh:
        a = im.getchannel("A"); pad = 40
        m = Image.new("L", (im.width + pad * 2, im.height + pad * 2), 0); m.paste(a.point(lambda v: int(v * 0.62)), (pad, pad))
        m = m.filter(ImageFilter.GaussianBlur(13))
        shadow = Image.new("RGBA", m.size, (0, 0, 0, 0)); shadow.putalpha(m)
    return im, shadow

_OBJ = {}
def place(L, im, cx, cy, ang=0.0, a=1.0, sh=True, key=None):
    """把一张纸片（缓存过的 RGBA）放到桌上：中心 (cx, cy)，转 ang 度，带影子。"""
    if a <= 0.003: return
    k = key or id(im); _OBJ[k] = im
    r, s = _rot(k, round(ang, 1), sh)
    if s is not None: put(L, s, (cx - s.width / 2 + 7, cy - s.height / 2 + 12), a)
    put(L, r, (cx - r.width / 2, cy - r.height / 2), a)


def page(S, box=(54, 268, 1026, 1272), kind=None, tone=PAPER, seed=3, a=1.0, ang=0.0):
    """舞台上的一大张纸，图解都画在它上面。"""
    im = paper(box[2] - box[0], box[3] - box[1], tone, seed, 1.0, kind)
    place(S.L, im, (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, ang, a)


@functools.lru_cache(maxsize=128)
def scan(name, w, edge=True):
    """扫描件缩到宽 w，四边压暗一点，像一张真的纸。"""
    im = IM(name); h = int(im.height * w / im.width)
    im = im.resize((int(w), h), Image.LANCZOS).convert("RGB")
    if edge:
        a = np.asarray(im, np.float32); yy, xx = np.mgrid[0:h, 0:int(w)].astype(np.float32)
        dist = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
        a *= (1 - 0.22 * np.exp(-dist / 22.0))[..., None]
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return im.convert("RGBA")


@functools.lru_cache(maxsize=512)
def slip(text, size=40, font=None, fg=INKC, tone=CARDW, padx=26, pady=16, seed=1, aged=0.6, minw=0, lh=1.32, align="l"):
    """一张字条：纸片上印 / 打 / 写一两行字。"""
    font = font or SERIF; f = F(font, size); ls = text.split("\n")
    tw_ = max(f.getlength(l) for l in ls); w = int(max(minw, tw_ + padx * 2)); h = int(len(ls) * size * lh + pady * 2 - size * (lh - 1) * 0.4)
    im = paper(w, h, tone, seed, aged, None, 1.2).copy(); d = ImageDraw.Draw(im)
    for i, l in enumerate(ls):
        x = padx if align == "l" else (w - f.getlength(l)) / 2
        d.text((x, pady + i * size * lh), l, font=f, fill=col(fg, 238))
    return im


@functools.lru_cache(maxsize=64)
def tape(w=120, h=38, seed=0):
    rng = np.random.default_rng(seed); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    left = [(rng.uniform(0, 5), y) for y in range(0, h + 1, 6)]; right = [(w - rng.uniform(0, 5), y) for y in range(h, -1, -6)]
    d.polygon(left + right, fill=(226, 214, 170, 150))
    return im


@functools.lru_cache(maxsize=128)
def seal(text, size=64, color=RED, ang=-10, box=True, font=None):
    """印章 / 戳：红墨，带不匀的墨色。"""
    f = F(font or SERIFB, size); w = int(f.getlength(text)) + 56; h = size + 44
    im = Image.new("RGBA", (w + 8, h + 8), col(color, 0)); d = ImageDraw.Draw(im)
    if box: d.rectangle([5, 5, w + 2, h + 2], outline=col(color, 255), width=7)
    d.text(((w + 8) / 2, (h + 8) / 2 - 3), text, font=f, fill=col(color, 255), anchor="mm")
    n = _noise(h + 8, w + 8, 7, hash(text) % 999); n2 = _noise(h + 8, w + 8, 2, hash(text) % 997 + 1)
    tex = np.clip(0.45 + n * 0.9 + (n2 - 0.5) * 0.5, 0.25, 1.0)
    al = (np.asarray(im.getchannel("A"), np.float32) * tex).astype(np.uint8); im.putalpha(Image.fromarray(al))
    return im.rotate(ang, expand=True, resample=Image.BICUBIC)


def stampi(L, text, center, k, size=64, color=RED, ang=-10, box=True, font=None):
    """盖章动画：k 0→1，先大后落定"""
    if k <= 0: return
    im = seal(text, size, color, ang, box, font)
    s = 1.0 + 0.55 * (1 - eout(k / 0.45))
    if s > 1.01: im = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
    put(L, im, (center[0] - im.width / 2, center[1] - im.height / 2), clamp(k / 0.2) * 0.92)


@functools.lru_cache(maxsize=256)
def _marker(w, h, seed, color, alpha):
    rng = np.random.default_rng(seed); im = Image.new("RGBA", (w + 16, h + 16), col(color, 0)); d = ImageDraw.Draw(im)
    top = [(x + 8, 8 + rng.uniform(-3, 3)) for x in range(0, w + 1, 18)]; bot = [(x + 8, 8 + h + rng.uniform(-3, 3)) for x in range(w, -1, -18)]
    d.polygon([(4, 8 + h * 0.2)] + top + [(w + 12, 8 + h * 0.6)] + bot, fill=col(color, alpha))
    n = _noise(h + 16, w + 16, 5, seed); al = (np.asarray(im.getchannel("A"), np.float32) * (0.78 + 0.22 * n)).astype(np.uint8)
    im.putalpha(Image.fromarray(al)); return im

def marker(L, x, y, w, h, k=1.0, color=MARK, alpha=165, seed=0):
    """荧光笔划一道（画在纸上、字的下面）。k 是划过去的进度。"""
    if k <= 0 or w < 4: return
    im = _marker(int(w), int(h), seed, color, alpha)
    if k < 1: im = im.crop((0, 0, max(2, int(im.width * ease(k))), im.height))
    put(L, im, (x - 8, y - 8))


# ------------------------------------------------------------------ 手绘线
def _smooth(n, seed, k=4):
    rng = np.random.default_rng(seed); x = rng.normal(0, 1, n + 2 * k); ker = np.hanning(2 * k + 1); ker /= ker.sum()
    y = np.convolve(x, ker, "valid")[:n]; return y / (np.abs(y).max() + 1e-6)

@functools.lru_cache(maxsize=30000)
def _hand(pts, seed, amp, step):
    P = np.array(pts, float); seg = np.diff(P, axis=0); Ls = np.hypot(seg[:, 0], seg[:, 1]); tot = float(Ls.sum())
    if tot < 1: return [tuple(P[0]), tuple(P[-1])]
    n = max(3, int(tot / step) + 1); s = np.linspace(0, tot, n); cum = np.concatenate([[0], np.cumsum(Ls)])
    x = np.interp(s, cum, P[:, 0]); y = np.interp(s, cum, P[:, 1])
    dx = np.gradient(x); dy = np.gradient(y); nl = np.hypot(dx, dy) + 1e-6
    off = _smooth(n, seed, 4) * amp
    return list(zip((x - dy / nl * off).tolist(), (y + dx / nl * off).tolist()))

def stroke(d, pts, color=PENCIL, w=5, k=1.0, a=255, seed=0, amp=2.0, step=14):
    """一笔手绘线：沿 pts 走，带一点抖。k 是画出的进度。"""
    if k <= 0 or a <= 0: return
    P = _hand(tuple((round(float(x), 1), round(float(y), 1)) for x, y in pts), seed, amp, step)
    n = len(P); m = clamp(k) * (n - 1); i = int(m); Q = P[:i + 1]
    if i < n - 1: f = m - i; Q = Q + [(lerp(P[i][0], P[i + 1][0], f), lerp(P[i][1], P[i + 1][1], f))]
    if len(Q) < 2: return
    c = col(color, a); d.line(Q, fill=c, width=int(w), joint="curve")
    if w >= 4:
        r = w / 2 - 0.6
        for x, y in (Q[0], Q[-1]): d.ellipse([x - r, y - r, x + r, y + r], fill=c)

def hline(d, p0, p1, color=PENCIL, w=5, k=1.0, a=255, seed=0, amp=1.6):
    stroke(d, [p0, p1], color, w, k, a, seed, amp)

def hcircle(d, c, rx, ry=None, color=RED, w=6, k=1.0, a=255, seed=0, over=40, start=-110):
    """手画的圈：不太圆，收笔时多绕一点"""
    ry = rx if ry is None else ry; n = 30; pts = []
    for i in range(n + 1):
        ang = math.radians(start + (360 + over) * i / n); grow = 1 + 0.06 * i / n
        pts.append((c[0] + rx * grow * math.cos(ang), c[1] + ry * grow * math.sin(ang)))
    stroke(d, pts, color, w, k, a, seed, amp=max(1.5, rx * 0.025), step=10)

def hrect(d, box, color=PENCIL, w=5, k=1.0, a=255, seed=0, amp=1.8):
    x0, y0, x1, y1 = box; o = 7
    sides = [((x0 - o, y0), (x1 + o, y0)), ((x1, y0 - o), (x1, y1 + o)), ((x1 + o, y1), (x0 - o, y1)), ((x0, y1 + o), (x0, y0 - o))]
    for i, (p, q) in enumerate(sides):
        kk = clamp(k * 4 - i)
        if kk > 0: stroke(d, [p, q], color, w, kk, a, seed + i, amp)

def harrow(d, p0, p1, color=PENCIL, w=5, k=1.0, a=255, seed=0, head=22, bend=0.0):
    if k <= 0: return
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2; dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    mid = (mx - dy * bend, my + dx * bend)
    stroke(d, [p0, mid, p1], color, w, clamp(k / 0.75), a, seed, 2.0)
    if k > 0.75:
        ang = math.atan2(p1[1] - mid[1], p1[0] - mid[0]); kk = clamp((k - 0.75) / 0.25)
        for s in (-1, 1):
            q = (p1[0] - head * math.cos(ang + s * 0.5), p1[1] - head * math.sin(ang + s * 0.5))
            stroke(d, [p1, q], color, w, kk, a, seed + 3 + s, 0.8, 8)

def hatch(d, box, color=PENCIL, gap=14, w=3, k=1.0, a=255, seed=0, flip=False):
    """排线：用斜线把一个方块涂满"""
    x0, y0, x1, y1 = box
    if x1 - x0 < 3 or y1 - y0 < 3 or k <= 0: return
    ts = np.arange(x0 + y0 + gap * 0.6, x1 + y1, gap); n = len(ts)
    for i, t in enumerate(ts):
        kk = clamp(k * n - i)
        if kk <= 0: break
        p1 = (t - y0, y0) if t - y0 <= x1 else (x1, t - x1); p2 = (x0, t - x0) if t - x0 <= y1 else (t - y1, y1)
        if flip: p1 = (x0 + x1 - p1[0], p1[1]); p2 = (x0 + x1 - p2[0], p2[1])
        stroke(d, [p1, p2], color, w, kk, a, seed + i, 1.3, 16)

def hunder(d, x0, x1, y, color=RED, w=5, k=1.0, a=255, seed=0, double=False):
    stroke(d, [(x0, y), ((x0 + x1) / 2, y + 3), (x1, y - 1)], color, w, k, a, seed, 2.2)
    if double: stroke(d, [(x0 + 10, y + 11), (x1 - 6, y + 9)], color, w - 1, clamp(k * 2 - 1), a, seed + 1, 1.8)

def htick(d, c, r, k=1.0, color=RED, w=7, a=255, seed=0):
    x, y = c
    stroke(d, [(x - r * 0.55, y), (x - r * 0.12, y + r * 0.45)], color, w, clamp(k * 2.5), a, seed, 1.0, 8)
    stroke(d, [(x - r * 0.12, y + r * 0.45), (x + r * 0.75, y - r * 0.6)], color, w, clamp(k * 2.5 - 1), a, seed + 1, 1.2, 8)

def hcross(d, c, r, k=1.0, color=RED, w=7, a=255, seed=0):
    x, y = c
    stroke(d, [(x - r * 0.5, y - r * 0.5), (x + r * 0.5, y + r * 0.5)], color, w, clamp(k * 2), a, seed, 1.2, 8)
    stroke(d, [(x + r * 0.5, y - r * 0.5), (x - r * 0.5, y + r * 0.5)], color, w, clamp(k * 2 - 1), a, seed + 1, 1.2, 8)

def hstrike(d, x0, x1, y, color=RED, w=7, k=1.0, a=255, seed=0):
    stroke(d, [(x0, y + 4), ((x0 + x1) / 2, y - 3), (x1, y + 2)], color, w, k, a, seed, 2.6)

ZHENG = [((0.08, 0.1), (0.92, 0.1)), ((0.5, 0.1), (0.5, 0.9)), ((0.5, 0.5), (0.86, 0.5)), ((0.22, 0.42), (0.22, 0.9)), ((0.04, 0.9), (0.96, 0.9))]
def tally(d, x, y, n, size=46, color=PENCIL, w=5, seed=0, gapx=14):
    """「正」字计数：n 笔"""
    for i in range(int(n)):
        g, j = divmod(i, 5); (ax, ay), (bx, by) = ZHENG[j]; ox = x + g * (size + gapx)
        stroke(d, [(ox + ax * size, y + ay * size), (ox + bx * size, y + by * size)], color, w, 1.0, 255, seed + i, 1.2, 9)

def hfig(d, cx, cy, s=1.0, color=PENCIL, w=5, k=1.0, a=255, seed=0, fill=None):
    """手画的半身小人：一个不太圆的头，一道肩线"""
    r = 34 * s
    if fill is not None: d.ellipse([cx - r, cy - 2.6 * r, cx + r, cy - 0.6 * r], fill=col(fill, a))
    hcircle(d, (cx, cy - 1.6 * r), r, r * 1.05, color, w, clamp(k * 2), a, seed, 25)
    pts = [(cx - 2.0 * r, cy + 1.5 * r), (cx - 1.8 * r, cy + 0.2 * r), (cx - 0.9 * r, cy - 0.35 * r), (cx, cy - 0.45 * r), (cx + 0.9 * r, cy - 0.35 * r), (cx + 1.8 * r, cy + 0.2 * r), (cx + 2.0 * r, cy + 1.5 * r)]
    stroke(d, pts, color, w, clamp(k * 2 - 1), a, seed + 5, 2.0, 12)

def hscreen(d, box, color=PENCIL, w=5, k=1.0, a=255, seed=0, stand=True):
    """手画的显示器"""
    x0, y0, x1, y1 = box
    hrect(d, box, color, w, clamp(k * 1.5), a, seed)
    hrect(d, (x0 + 14, y0 + 14, x1 - 14, y1 - 14), color, max(2, w - 2), clamp(k * 1.5 - 0.3), a, seed + 9, 1.2)
    if stand and k > 0.6:
        mx = (x0 + x1) / 2
        stroke(d, [(mx, y1 + 4), (mx, y1 + 34)], color, w, 1, a, seed + 20, 1); stroke(d, [(mx - 70, y1 + 38), (mx + 70, y1 + 36)], color, w, 1, a, seed + 21, 1.5)

def hbubble(d, box, color=PENCIL, w=5, k=1.0, a=255, seed=0, tail="l"):
    """手画的对话框轮廓"""
    x0, y0, x1, y1 = box; r = 26
    if tail == "l": tl = [(x0 + 90, y1), (x0 + 44, y1 + 40), (x0 + 50, y1)]
    else: tl = [(x1 - 50, y1), (x1 - 44, y1 + 40), (x1 - 90, y1)]
    pts = [(x0 + r, y0), (x1 - r, y0), (x1, y0 + r), (x1, y1 - r), (x1 - r, y1)]
    pts += (tl[::-1] if tail == "r" else []) + ([] if tail == "r" else [])
    if tail == "l": pts += [(x0 + 90, y1), (x0 + 44, y1 + 40), (x0 + 50, y1)]
    pts += [(x0 + r, y1), (x0, y1 - r), (x0, y0 + r), (x0 + r, y0), (x0 + r + 30, y0 - 2)]
    stroke(d, pts, color, w, k, a, seed, 2.2, 12)


# ------------------------------------------------------------------ 文字
def ink(d, s, xy, size, font=None, fill=INKC, anchor="la", a=255):
    T(d, s, xy, size, font or SERIF, fill, anchor, a)

def note(d, s, xy, size=44, fill=PENCIL, anchor="la", a=255, font=None):
    """手写批注（楷体）"""
    T(d, s, xy, size, font or KAI, fill, anchor, a)

def num(d, s, xy, size, fill=RED, a=255, anchor="lm"):
    """大数字：粗衬线"""
    T(d, s, xy, size, ABRIL, fill, anchor, a)

@functools.lru_cache(maxsize=256)
def _rtext(s, size, font, fill, ang):
    f = F(font, size); w = int(f.getlength(s)) + 16; h = int(size * 1.4) + 8
    im = Image.new("RGBA", (w, h), col(fill, 0)); ImageDraw.Draw(im).text((8, 4), s, font=f, fill=col(fill, 255))
    return im.rotate(ang, expand=True, resample=Image.BICUBIC)

def rtext(L, s, center, size, font=None, fill=PENCIL, ang=-4, a=1.0):
    """斜着写的字"""
    im = _rtext(s, size, font or KAI, fill, ang); put(L, im, (center[0] - im.width / 2, center[1] - im.height / 2), a)

def typed(d, s, xy, size, u, cps=14, fill=INKC, font=None, anchor="la", a=255):
    """打字机一个字一个字打出来；u 是已经过去的秒数"""
    n = int(clamp(u * cps / max(1, len(s))) * len(s)) if u > 0 else 0
    if n > 0: T(d, s[:n], xy, size, font or TYPE, fill, anchor, a)


# ------------------------------------------------------------------ 暗场（第四幕）：发光的点和线
def glow_layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))

def bloom(L, G, strength=1.0):
    """把发光层 G 加一圈光晕后叠到 L 上"""
    small = G.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
    if strength != 1.0: small = fade(small, min(1.0, strength))
    L.alpha_composite(small); L.alpha_composite(G)

def dark_grid(S, a=1.0, step=60):
    d = S.d
    for x in range(0, W + 1, step): d.line([(x, SY0), (x, SY1)], fill=(120, 150, 210, int(16 * a)), width=1)
    for y in range(SY0 + 20, SY1, step): d.line([(0, y), (W, y)], fill=(120, 150, 210, int(16 * a)), width=1)


# ------------------------------------------------------------------ 灯光、颗粒、底
@functools.lru_cache(maxsize=4)
def lamp_map():
    """一盏灯：舞台中间偏上最亮，四角暗下去；略带暖色。"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W * 0.5) / (W * 0.72)) ** 2 + ((yy - (SCY - 60)) / 760.0) ** 2)
    v = np.clip(1.06 - 0.50 * r ** 2.0, 0.38, 1.0)
    rgb = np.dstack([v * 255, v * 249, v * 236]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(rgb, "RGB")

@functools.lru_cache(maxsize=4)
def grains(n=6):
    out = []
    for i in range(n):
        rng = np.random.default_rng(900 + i)
        g = rng.normal(13, 5.5, (H // 2, W // 2)).clip(0, 26).astype(np.uint8)
        im = Image.fromarray(g, "L").resize((W, H), Image.BILINEAR)
        out.append(Image.merge("RGB", (im, im, im)))
    return out

@functools.lru_cache(maxsize=2)
def ink_grain():
    """铅笔 / 印刷的颗粒：乘到墨线层的透明度上"""
    rng = np.random.default_rng(77)
    g = rng.normal(0.9, 0.11, (H, W)); n = _noise(H, W, 6, 5)
    v = np.clip(g * (0.86 + 0.2 * n), 0.52, 1.0)
    return Image.fromarray((v * 255).astype(np.uint8), "L")

@functools.lru_cache(maxsize=2)
def desk():
    """桌面：很暗的毛毡，带一点纹理"""
    rng = np.random.default_rng(5)
    n = _noise(H, W, 3, 9); n2 = _noise(H, W, 160, 10)
    v = 1 + (n - 0.5) * 0.28 + (n2 - 0.5) * 0.25
    rgb = np.dstack([DESK[0] * v + 4, DESK[1] * v + 3, DESK[2] * v + 6]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(rgb, "RGB").convert("RGBA")

@functools.lru_cache(maxsize=2)
def stage_mask():
    """舞台上下边缘羽化"""
    m = np.zeros((H, W), np.float32); f = 30
    for y in range(SY0, SY1):
        m[y] = min(1.0, (y - SY0) / f, (SY1 - 1 - y) / f)
    return Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8), "L")
