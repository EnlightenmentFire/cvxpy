# -*- coding: utf-8 -*-
"""「新刊」外观：夜蓝底、米白面板、顶栏、章节进度条、字幕、金句卡、片名卡、片尾。
规范见 Drive《视觉风格规范「新刊」v1》。场景画在 scenes.py。"""
import os, re, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

WORK = os.environ.get("WORK", "/home/user/work")
FD = f"{WORK}/fonts"
SANS = f"{FD}/NotoSansSC-Bold.otf"; BLACK = f"{FD}/NotoSansSC-Black.otf"; MED = f"{FD}/NotoSansSC-Medium.otf"
SERIF = f"{FD}/NotoSerifSC-Bold.otf"; SERIFB = f"{FD}/NotoSerifSC-Black.otf"
BRUSH = f"{FD}/MaShanZheng-Regular.ttf"; DISPLAY = f"{FD}/SmileySans-Oblique.otf"

W, H, FPS = 1080, 1920, 30
CX = 540
PX0, PY0, PX1, PY1 = 56, 236, 1024, 1296          # 中间面板
PW, PH = PX1 - PX0, PY1 - PY0
NAVY = (12, 14, 32); NAVY2 = (22, 25, 56); INK = (26, 27, 46); SLATE = (88, 90, 118)
OFFW = (244, 241, 235); WHITE = (255, 255, 255)
SUN = (255, 196, 46); CORAL = (240, 70, 90); INDIGO = (86, 96, 240); MINT = (20, 168, 128)
CARDBG = (34, 38, 122)
PAPER = (236, 228, 208); SEPIA = (92, 72, 48)
TITLE = "AI 有灵魂吗？"
CHAPTERS = ["21 克", "说清楚", "神经元", "人自己", "打开看", "落点"]
ACT_INDEX = {"开场": 0, "第一幕": 1, "第二幕": 2, "第三幕": 3, "第四幕": 4, "落点": 5}
ACT_TITLE = ["21 克", "先把话说清楚", "几百亿个神经元", "人自己也说不清", "打开看看", "落点"]


@functools.lru_cache(maxsize=None)
def F(path, size):
    return ImageFont.truetype(path, int(size))


def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def ein(x): x = clamp(x); return x ** 3
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, t0, d=0.3): return clamp((t - t0) / d) if d > 0 else (1.0 if t >= t0 else 0.0)
def col(c, a=255): return tuple(c[:3]) + (int(clamp(a, 0, 255)),)
def mix(c1, c2, k): return tuple(int(lerp(a, b, k)) for a, b in zip(c1, c2))


def T(d, s, xy, size, font=SANS, fill=INK, anchor="mm", a=255, stroke=0, sc=NAVY, spacing=8):
    if a <= 0: return
    kw = dict(font=F(font, size), fill=col(fill, a), anchor=anchor)
    if stroke: kw.update(stroke_width=stroke, stroke_fill=col(sc, a))
    if "\n" in s:
        kw.pop("anchor"); al = {"l": "left", "m": "center", "r": "right"}[anchor[0]]
        d.multiline_text(xy, s, anchor=anchor[0] + "a" if anchor[1] == "a" else anchor, align=al, spacing=spacing, **kw)
    else:
        d.text(xy, s, **kw)


def tw(s, size, font=SANS): return F(font, size).getlength(s)


# ------------------------------------------------------------------ 背景
def make_bg():
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    img = np.zeros((H, W, 3), np.float32)
    for i in range(3): img[..., i] = NAVY[i] * (1 - y) + NAVY2[i] * y
    for (cx, cy, r, c, k) in ((0.92, 0.08, 0.55, INDIGO, 0.22), (0.05, 0.92, 0.6, CORAL, 0.10)):
        g = np.exp(-(((x - cx) ** 2 + ((y - cy) * H / W) ** 2) / (r * r)))
        for i in range(3): img[..., i] += c[i] * k * g
    rng = np.random.default_rng(7); img += rng.normal(0, 1.6, img.shape)
    bg = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(bg)
    for yy in range(18, H, 40):
        for xx in range(20, W, 40):
            d.ellipse([xx - 1.3, yy - 1.3, xx + 1.3, yy + 1.3], fill=(255, 255, 255, 16))
    d.rounded_rectangle([340, 34, 470, 84], 25, fill=col(SUN))
    d.text((405, 59), "AI知识", font=F(BLACK, 28), fill=col(NAVY), anchor="mm")
    d.text((490, 59), TITLE, font=F(SANS, 32), fill=col(WHITE), anchor="lm")
    d.ellipse([W - 262, 122, W - 250, 134], fill=col(CORAL))
    d.text((W - 240, 128), "明雨在硅谷", font=F(SANS, 30), fill=(214, 216, 236, 255), anchor="lm")
    return bg


def make_panel(fill=OFFW):
    """面板层（带投影），单独一层，场景可以选择不要面板（整屏暗底）。"""
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).rounded_rectangle([PX0, PY0 + 22, PX1, PY1 + 26], 30, fill=200)
    sh = sh.filter(ImageFilter.GaussianBlur(26)); L.paste((4, 4, 14, 255), (0, 0), sh)
    ImageDraw.Draw(L).rounded_rectangle([PX0, PY0, PX1, PY1], 28, fill=col(fill))
    return L


def progress(d, si, frac):
    x0, x1, y, gap = 340, 760, 128, 8; n = len(CHAPTERS); w = (x1 - x0 - gap * (n - 1)) / n
    for i in range(n):
        a = x0 + i * (w + gap)
        d.rounded_rectangle([a, y - 4, a + w, y + 4], 4, fill=(255, 255, 255, 46))
        f = 1.0 if i < si else (frac if i == si else 0.0)
        if f > 0: d.rounded_rectangle([a, y - 4, a + max(8, w * f), y + 4], 4, fill=col(SUN))
    d.text((x0, y + 30), CHAPTERS[si], font=F(SANS, 24), fill=(214, 216, 236, 200), anchor="lm")


RNG = np.random.default_rng(11)
PART = [(RNG.uniform(320, W - 20), RNG.uniform(0, 1), RNG.uniform(2, 4.2), RNG.uniform(0.012, 0.03), int(RNG.integers(0, 3)), RNG.uniform(0, 6.28))
        for _ in range(30)]
def particles(d, t):
    for (x, ph, r, sp, ci, w) in PART:
        c = (SUN, INDIGO, CORAL)[ci]
        yy = 1920 - ((ph + t * sp) % 1.0) * 420; xx = x + 18 * math.sin(t * 0.6 + w)
        a = 0.55 + 0.45 * math.sin(t * 1.3 + w)
        d.ellipse([xx - r * 3, yy - r * 3, xx + r * 3, yy + r * 3], fill=col(c, 28 * a))
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=col(c, 200 * a))


def pill(d, si, a=255, dark=False):
    """面板左上角章节胶囊"""
    t = ACT_TITLE[si]; num = f"{si:02d}"; f1 = F(DISPLAY, 40); f2 = F(SANS, 32)
    w = 36 + f1.getlength(num) + 16 + f2.getlength(t) + 36
    x0, y0 = PX0 + 36, PY0 + 34
    d.rounded_rectangle([x0, y0, x0 + w, y0 + 60], 30, fill=col(INK if not dark else (40, 44, 86), a))
    d.text((x0 + 36, y0 + 31), num, font=f1, fill=col(SUN, a), anchor="lm")
    d.text((x0 + 36 + f1.getlength(num) + 16, y0 + 30), t, font=f2, fill=col(WHITE, a), anchor="lm")


def tag(d, s, a=255, dark=False, y=None):
    """面板右下角小标注：【复原示意】【据论文数据重绘】等"""
    f = F(MED, 26); w = f.getlength(s) + 28; x1 = PX1 - 30; yy = (PY1 - 62) if y is None else y
    d.rounded_rectangle([x1 - w, yy, x1, yy + 40], 20, fill=col((255, 255, 255) if dark else (226, 222, 212), a * (0.16 if dark else 1)))
    d.text((x1 - w / 2, yy + 20), s, font=f, fill=col((210, 212, 232) if dark else SLATE, a), anchor="mm")


# ------------------------------------------------------------------ 卡片
def draw_gold_card(d, u, lines, si, dur):
    """金句卡：靛蓝色块从左擦进面板，宋体大字，第二行黄底扫过。lines: 一到两行。"""
    k = eout(u / 0.32); x1 = PX0 + PW * k
    kout = 1.0
    d.rounded_rectangle([PX0, PY0, max(PX0 + 60, x1), PY1], 28, fill=col(CARDBG))
    if k < 0.6: return
    d.text((PX1 - 40, PY0 + 40), f"{si:02d}", font=F(DISPLAY, 300), fill=(255, 255, 255, int(34 * ramp(u, 0.2, 0.3))), anchor="ra")
    lx = PX0 + 84
    T(d, ACT_TITLE[si], (lx, 520), 44, SANS, (196, 200, 255), "lm", 255 * ramp(u, 0.25, 0.3))
    d.rectangle([lx, 568, lx + 90 * ease((u - 0.3) / 0.3), 574], fill=col(SUN))
    n = len(lines)
    for i, s in enumerate(lines):
        size = 104 if len(s) <= 7 else (92 if len(s) <= 8 else 80)
        y = 760 + i * 170; t0 = 0.45 + i * 0.45; a = 255 * ramp(u, t0, 0.3)
        dy = 18 * (1 - eout((u - t0) / 0.3))
        if i == n - 1:
            f = F(SERIF, size); wl = f.getlength(s); sw = ease((u - t0 - 0.3) / 0.25)
            if sw > 0: d.rounded_rectangle([lx - 18, y - size * 0.62, lx - 18 + (wl + 36) * sw, y + size * 0.62], 14, fill=col(SUN))
            T(d, s, (lx, y + dy), size, SERIF, NAVY if sw > 0.4 else WHITE, "lm", a)
        else:
            T(d, s, (lx, y + dy), size, SERIF, WHITE, "lm", a)
    T(d, f"明雨在硅谷 · {TITLE}", (lx, PY1 - 70), 28, SANS, (170, 176, 230), "lm", 255 * ramp(u, 0.6, 0.4))


def draw_title_card(d, u):
    """片名卡：宋体片名，底下一道黄线，小字「不打比方，一样一样查」不出（旁白已说）。"""
    k = eout(u / 0.32); x1 = PX0 + PW * k
    d.rounded_rectangle([PX0, PY0, max(PX0 + 60, x1), PY1], 28, fill=col(CARDBG))
    if k < 0.6: return
    a = 255 * ramp(u, 0.3, 0.35); dy = 22 * (1 - eout((u - 0.3) / 0.4))
    T(d, "AI", (CX, 640 + dy), 190, DISPLAY, SUN, "mm", a)
    T(d, "有灵魂吗？", (CX, 840 + dy), 150, SERIFB, WHITE, "mm", 255 * ramp(u, 0.5, 0.35))
    w = 260 * ease((u - 0.8) / 0.4)
    d.rectangle([CX - w, 960, CX + w, 968], fill=col(SUN))
    T(d, "明雨在硅谷", (CX, PY1 - 80), 30, SANS, (170, 176, 230), "mm", 255 * ramp(u, 0.9, 0.4))


# ------------------------------------------------------------------ 字幕
NUMRE = re.compile(r"百分之[零一二三四五六七八九十百点]+|[零〇一二三四五六七八九十两百千万亿]{2,}(?:多)?(?:年|个人|个|人|倍|篇|岁|克|条|种|瓦|层|位|亿)?|[三四五六七八九十]分之[一二三四五六七八九]|一成[多五]?|两成|四成|\d[\d,.]*%?")


def disp_len(s):
    n = 0.0
    for ch in s:
        n += 0.55 if ord(ch) < 128 else (0.9 if ch in "「」《》" else 0.5 if ch in "，、：" else 1.0)
    return n


_jieba = None
def _tokens(p):
    """分词；「……」和《……》里的短语当成一个词，英文连数字当成一个词。"""
    global _jieba
    if _jieba is None:
        import jieba, logging
        jieba.setLogLevel(logging.WARNING)
        for w in ("麦克杜格尔", "内格尔", "查默斯", "塞尔", "本吉奥", "苏莱曼", "接线图", "大模型", "神经元", "打比方", "全网广播", "拧成一股", "一回事", "思想实验", "提出者", "绕不过去", "对得上", "细胞核", "一个一个", "一条一条", "一根一根"):
            jieba.add_word(w)
        _jieba = jieba
    out = []
    for m in re.finditer(r"「[^」]{1,9}」|《[^》]{1,9}》|[A-Za-z][A-Za-z0-9.\- ]*[A-Za-z0-9]|[^「《A-Za-z]+|.", p):
        g = m.group(0)
        if g[0] in "「《" or re.match(r"[A-Za-z]", g): out.append(g)
        else: out.extend(_jieba.lcut(g))
    return [t for t in out if t]


def _balanced(p, n):
    n = n + 1   # 软上限 12 个字（字幕会自动缩到 78px）
    """超过一行的短语，按词边界切成长度尽量平均的几行。"""
    L = disp_len(p)
    if L <= n: return [p]
    k = int(math.ceil(L / n)); toks = _tokens(p)
    best = None
    def rec(i, parts, cur):
        nonlocal best
        if len(parts) > k: return
        if i == len(toks):
            ps = parts + ([cur] if cur else [])
            if len(ps) != k or any(disp_len(x) > n for x in ps): return
            score = max(disp_len(x) for x in ps) - min(disp_len(x) for x in ps)
            score += sum(5.0 for x in ps[1:] if x.lstrip()[0] in "的了着过地得们吗呢个里」》")      # 不在词中间翻页：「几百亿 / 个神经元」这种断法不要
            score += sum(2.0 for x in ps[:-1] if x.rstrip()[-1] in "跟和把被在给对向从是有个")
            if best is None or score < best[0]: best = (score, ps)
            return
        t = toks[i]
        if disp_len(cur + t) <= n: rec(i + 1, parts, cur + t)
        if cur: rec(i + 1, parts + [cur], t)
    rec(0, [], "")
    if best is None:
        k += 1; rec(0, [], "")
    if best is None:   # 兜底：硬切
        out = []; cur = ""
        for ch in p:
            if disp_len(cur + ch) > n: out.append(cur); cur = ""
            cur += ch
        return out + [cur]
    return [x.strip() for x in best[1]]


def split_chunks(s, n=11):
    """一行最多 n 个字：先按标点断开，过长的按词边界平均切，三个字以内的零碎并到相邻一页。"""
    parts, cur = [], ""
    for ch in s:
        cur += ch
        if ch in "，。：！？；、" and len(cur) >= 2: parts.append(cur); cur = ""
    if cur: parts.append(cur)
    out = []
    for p in parts:
        p = p.rstrip("，。；、：").strip()
        if p: out.extend(_balanced(p, n))
    i = 0; merged = []
    while i < len(out):
        p = out[i]
        if disp_len(p) <= 3 and i + 1 < len(out) and disp_len(p) + disp_len(out[i + 1]) + 0.5 <= n and p[-1] not in "？！":
            out[i + 1] = p + "，" + out[i + 1]; i += 1; continue
        if disp_len(p) <= 3 and merged and disp_len(merged[-1]) + disp_len(p) + 0.5 <= n:
            merged[-1] += ("" if merged[-1][-1] in "？！」" else "，") + p; i += 1; continue
        merged.append(p); i += 1
    return merged


def find_keyword(c, kws):
    for k in kws:
        i = c.find(k)
        if i >= 0: return i, k
    m = NUMRE.search(c)
    if m and len(m.group()) >= 2: return m.start(), m.group()
    return None


def draw_sub(d, s, t0, t, kw=None):
    size = 80; f = F(BLACK, size)
    while f.getlength(s) > 940 and size > 64: size -= 2; f = F(BLACK, size)
    a = 255 * ramp(t, t0 - 0.02, 0.08); dy = 6 * (1 - eout((t - t0) / 0.12))
    x0 = CX - f.getlength(s) / 2; yb = 1440 + dy
    stroke = dict(stroke_width=6, stroke_fill=(8, 9, 22, int(a)))
    if not kw:
        d.text((x0, yb), s, font=f, fill=(255, 255, 255, int(a)), anchor="ld", **stroke); return
    i, k = kw; kx0 = x0 + f.getlength(s[:i]); kx1 = kx0 + f.getlength(k); sw = ease((t - t0 - 0.05) / 0.22)
    _, by0, _, by1 = d.textbbox((kx0, yb), k, font=f, anchor="ld")
    by0 = min(by0, yb - size * 0.86)
    if sw > 0:
        d.rounded_rectangle([kx0 - 12, by0 - 10, kx0 - 12 + (kx1 - kx0 + 24) * sw, yb + 12], 14, fill=col(SUN, a))
    if s[:i]: d.text((x0, yb), s[:i], font=f, fill=(255, 255, 255, int(a)), anchor="ld", **stroke)
    if s[i + len(k):]: d.text((kx1, yb), s[i + len(k):], font=f, fill=(255, 255, 255, int(a)), anchor="ld", **stroke)
    if sw > 0.97: d.text((kx0, yb), k, font=f, fill=col(NAVY, a), anchor="ld")
    else: d.text((kx0, yb), k, font=f, fill=(255, 255, 255, int(a)), anchor="ld", **stroke)


# ------------------------------------------------------------------ 片尾
OUTRO = 4.0
def draw_outro(d, u):
    d.rectangle([0, 0, W, H], fill=col(NAVY))
    a = ramp(u, 0.0, 0.5)
    d.ellipse([CX - 150, 640, CX + 150, 940], outline=col(SUN, 255 * a), width=8)
    T(d, "明", (CX, 790), 170, BRUSH, WHITE, a=255 * a)
    T(d, "明雨在硅谷", (CX, 1060), 72, BLACK, WHITE, a=255 * ramp(u, 0.4, 0.5))
    T(d, "白天在硅谷做AI，业余用AI读书", (CX, 1160), 40, SANS, (190, 194, 230), a=255 * ramp(u, 0.8, 0.5))
    for kk in range(6):
        ang = kk * 2 * math.pi / 6 - math.pi / 2 + u * 0.4; c = (SUN, CORAL, INDIGO)[kk % 3]
        x, y = CX + 220 * math.cos(ang), 790 + 220 * math.sin(ang); r = 9 * ramp(u, 0.3 + kk * 0.08, 0.3)
        d.ellipse([x - r * 3, y - r * 3, x + r * 3, y + r * 3], fill=col(c, 40)); d.ellipse([x - r, y - r, x + r, y + r], fill=col(c, 230))
