# -*- coding: utf-8 -*-
"""开场（21 克）和第一幕（先把话说清楚）。画面都是「灯下的档案桌」：真报纸、真版画，加手写批注。"""
import math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from render import scene
from style import *
from mat import *
from mat import _noise

X0, X1 = 84, 996
MID = 540


def label(S, s, cx, cy, ang=0.0, a=1.0, size=30, layer=None, seed=4):
    """小标注（【复原示意】之类）：一小条打字纸"""
    size = max(size, 30)        # 标注再小，缩到手机一半宽也得认得出
    place(layer or S.U, slip(s, size, MED, (70, 66, 62), (228, 222, 206), 16, 9, seed, 0.4), cx, cy, ang, a)


# ------------------------------------------------------------------ 01 报纸
@functools.lru_cache(maxsize=2)
def nyt_clip():
    w, h = 860, 400
    im = paper(w, h, (228, 219, 194), 21, 1.2, None, 3.0).copy(); d = ImageDraw.Draw(im)
    d.text((w / 2, 52), "The New York Times.", font=F(OLDB, 46), fill=col(INKC, 235), anchor="mm")
    d.line([(40, 90), (w - 40, 90)], fill=col(INKC, 220), width=3); d.line([(40, 97), (w - 40, 97)], fill=col(INKC, 220), width=1)
    d.text((w / 2, 122), "NEW YORK, MONDAY, MARCH 11, 1907.", font=F(OLD, 22), fill=col(INKC, 220), anchor="mm")
    d.line([(40, 146), (w - 40, 146)], fill=col(INKC, 220), width=1)
    d.text((w / 2, 220), "SOUL HAS WEIGHT,", font=F(OLDB, 70), fill=col(INKC, 240), anchor="mm")
    d.text((w / 2, 310), "PHYSICIAN THINKS.", font=F(OLDB, 70), fill=col(INKC, 240), anchor="mm")
    return im

@scene(1, 1, cam=0.0)
def s_paper(S):
    L, d = S.L, S.d
    k = ease(S.frac(1) / 0.6)
    # 1907-03-11《圣安东尼奥每日之光》头版（美联社纽约电讯转述《纽约时报》），从整版推到那条消息
    kb(L, IM("paper_full"), (0, SY0, W, SY1), lerp(1.5, 2.7, k), (lerp(0.5, 0.575, k), lerp(0.45, 0.66, k)), 1.0, radius=0, shadow=False)
    a = S.at_kw(1, "纽约时报", 0.5, 0.0)      # 一提到《纽约时报》，剪报就盖上来
    if a > 0:
        place(S.U, nyt_clip(), MID + 6, lerp(SY1 + 240, 800, a), -2.2, 1.0)
        label(S, "报头为复原示意", 860, lerp(SY1 + 240, 800, a) + 222, -2.2, a, 26)
    a2 = S.at_kw(1, "灵魂有重量", 0.4)
    if a2 > 0:
        place(S.U, slip("医生认为：灵魂有重量", 62, KAI, RED, (240, 234, 216), 34, 22, 8, 0.5), MID - 40, lerp(SY1 + 100, 1130, a2), 1.6, 1.0)
        place(S.U, tape(130, 40, 2), MID - 330, lerp(SY1 + 100, 1130, a2) - 46, -24, a2, sh=False)


# ------------------------------------------------------------------ 02 麦克杜格尔
@scene(2, 2)
def s_mac(S):
    L, d = S.L, S.d
    kb(L, IM("am_mac"), (0, SY0, W, SY1), 1.0, (0.5, 0.80), 1.0, radius=0, shadow=False)
    k = S.kk(2, "麦克杜格尔", 0.6, 0.3)
    hunder(d, 250, 900, 862, RED, 6, k, 255, 3, double=True)
    a = S.on(2, 0.45, 0.6)
    y = lerp(SY1 + 160, 1060, a)
    place(S.U, slip("麦克杜格尔", 96, SERIFB, INKC, CARDW, 40, 26, 5, 0.5), 360, y, -2.0)
    place(S.U, slip("Duncan MacDougall\n美国麻省黑弗里尔 · 医生", 34, MED, (60, 56, 52), CARDW, 30, 20, 6, 0.5, lh=1.5), 700, y + 140, 1.5, S.on(2, 0.4, 1.0))
    place(S.U, slip("《美国医学》1907 年 4 月号", 34, KAI, RED, CARDW, 22, 12, 7, 0.5), 740, 318, 2.5, S.on(2, 0.4, 1.3))


# ------------------------------------------------------------------ 那杆秤（1882 年 Fairbanks 目录里的版画）
def plate(S, cx=MID, cy=700, w=900, ang=-0.8, a=1.0):
    im = scan("scale", w)
    place(S.L, im, cx, cy, ang, a)
    return (cx - w / 2, cy - im.height / 2, cx + w / 2, cy + im.height / 2)

def pt(r, fx, fy): return (r[0] + fx * (r[2] - r[0]), r[1] + fy * (r[3] - r[1]))

def bed(S, r, k, a=255):
    """秤台上的病床：白底墨线，像有人在版画上补画的。k 是画出来的进度。"""
    if k <= 0: return
    d = S.d
    x0, yb = pt(r, 0.15, 0.685); x1, _ = pt(r, 0.66, 0.685); h = (r[3] - r[1]) * 0.115
    c = (30, 28, 34); pap = (242, 238, 226); al = a * clamp(k * 2.5)
    d.rectangle([x0 - 7, yb - h * 2.3, x0 + 9, yb], fill=col(c, al)); d.rectangle([x1 - 9, yb - h * 1.5, x1 + 7, yb], fill=col(c, al))
    d.rectangle([x0, yb - h * 1.02, x1, yb - h * 0.42], fill=col(pap, al))
    d.rounded_rectangle([x0 + 18, yb - h * 1.46, x0 + 128, yb - h * 1.0], 16, fill=col(pap, al))
    d.ellipse([x0 + 44, yb - h * 1.86, x0 + 102, yb - h * 1.3], fill=col(pap, al))
    pts = [(x0 + 108, yb - h * 1.02)]
    n = 22
    for i in range(n + 1):
        u = i / n; x = lerp(x0 + 108, x1 - 16, u)
        bump = 0.50 * math.exp(-((u - 0.13) / 0.12) ** 2) + 0.30 * math.exp(-((u - 0.5) / 0.3) ** 2) + 0.38 * math.exp(-((u - 0.94) / 0.07) ** 2)
        pts.append((x, yb - h * (1.04 + bump)))
    d.polygon(pts + [(x1 - 16, yb - h * 1.02)], fill=col(pap, al))
    hrect(d, (x0, yb - h * 1.02, x1, yb - h * 0.42), c, 6, clamp(k * 2), a, 1)
    stroke(d, pts, c, 6, clamp(k * 2 - 0.6), a, 5, 1.5, 9)
    hcircle(d, (x0 + 73, yb - h * 1.58), 29, 28, c, 5, clamp(k * 2 - 0.8), a, 6, 20)
    hatch(d, (x0 + 190, yb - h * 1.3, x1 - 70, yb - h * 1.06), c, 14, 3, clamp(k * 2 - 1.0), a * 0.8, 7)


@scene(3, 7)
def s_weigh(S):
    L, d = S.L, S.d
    r = plate(S, MID, 700, 880, -0.6)
    bed(S, r, S.kk(3, "连人带床", 1.4))
    label(S, "床为复原示意", 200, 1150, -2, S.on(3, 0.4, 1.0) * (1 - (S.on(5, 0.3) if S.u(5) > 0 else 0)))
    if S.u(4) > 0:
        k = S.kk(4, "五六克", 0.7)
        hcircle(d, pt(r, 0.80, 0.115), 86, 46, RED, 6, k, 255, 4)
        a = S.at_kw(4, "五六克", 0.35)
        place(S.U, slip("灵敏到五六克", 46, KAI, RED, CARDW, 26, 16, 9, 0.5), 330, 372, -3, a)
    if S.u(5) > 0 and S.u(7) < 0:
        a = S.at_kw(5, "断气", 0.4)
        place(S.U, slip("断气的那一刻\n会不会突然轻一点？", 46, KAI, (44, 42, 48), (236, 230, 212), 30, 20, 11, 0.6, lh=1.45), 360, 1130, -1.5, a)
        if S.u(6) > 0:
            a6 = S.at_kw(6, "少掉的那一点", 0.4)
            place(S.U, slip("少掉的 = 灵魂？", 54, KAI, RED, CARDW, 28, 18, 12, 0.5), 760, 1180, 2.5, a6)
    if S.u(7) > 0:
        a = S.at_kw(7, "轻了四分之三", 0.4)
        place(S.U, slip("轻了 ¾ 盎司", 54, KAI, (44, 42, 48), (236, 230, 212), 30, 20, 13, 0.6), 290, 1010, -3.5, a)
        a2 = S.at_kw(7, "二十一克", 0.3, 0.05)
        if a2 > 0:
            cardim = _card21()
            s = 1 + 0.25 * (1 - a2)
            if s > 1.01: cardim = cardim.resize((int(cardim.width * s), int(cardim.height * s)), Image.BILINEAR)
            place(S.U, cardim, 730, 1110, 3.0, clamp(a2 * 2), key=("c21", round(s, 2)))

@functools.lru_cache(maxsize=2)
def _card21():
    im = paper(520, 330, CARDW, 31, 0.7, None, 2.0).copy(); d = ImageDraw.Draw(im)
    d.text((40, 170), "21", font=F(ABRIL, 250), fill=col(RED, 240), anchor="lm")
    d.text((350, 200), "克", font=F(SERIFB, 120), fill=col(INKC, 240), anchor="lm")
    return im


# ------------------------------------------------------------------ 08 传了一百多年
@functools.lru_cache(maxsize=2)
def film_strip():
    w, h = 560, 300
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, h], fill=(28, 24, 22, 255))
    for i in range(12):
        for yy in (14, h - 40): d.rounded_rectangle([18 + i * 46, yy, 44 + i * 46, yy + 26], 5, fill=(206, 198, 180, 255))
    d.rectangle([24, 56, w - 24, h - 56], fill=(52, 44, 38, 255))
    d.text((w / 2, h / 2 - 18), "21 GRAMS", font=F(OLDB, 76), fill=(236, 224, 196, 255), anchor="mm")
    d.text((w / 2, h / 2 + 52), "电影片名 · 2003", font=F(MED, 30), fill=(190, 180, 160, 255), anchor="mm")
    n = _noise(h, w, 3, 4); a = np.asarray(im, np.float32); a[..., :3] *= (0.86 + 0.28 * n)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")

@scene(8, 8)
def s_spread(S):
    U = S.U
    items = [(slip("灵魂重 21 克", 92, SERIFB, INKC, (232, 222, 196), 44, 28, 41, 1.0), 420, 440, -4, "灵魂重"),
             (slip("21 GRAMS", 88, OLDB, INKC, (224, 214, 190), 40, 24, 42, 1.0), 680, 630, 3, "传开了"),
             (slip("灵魂的重量：二十一克", 58, SERIF, INKC, (236, 228, 206), 34, 22, 43, 0.9), 400, 800, 2, "一百多年")]
    for im, x, y, ang, kw in items:
        a = S.at_kw(8, kw, 0.4)
        place(U, im, x, y + 60 * (1 - a), ang, a)
    a = S.at_kw(8, "电影", 0.45)
    place(U, film_strip(), 650, 1060 + 80 * (1 - a), -5, a)
    rtext(U, "传了一百多年", (896, 838), 48, KAI, CHALK, -4, S.at_kw(8, "一百多年", 0.4))


# ------------------------------------------------------------------ 09–12 六个病人
PAT = ["肺结核", "肺结核", "肺结核", "糖尿病", "肺结核", "病因不明"]
CW, CH = 286, 350
CANG = [-1.6, 0.8, 1.9, 1.2, -0.9, -2.1]
def _cpos(i): return (X0 + 30 + CW / 2 + (i % 3) * (CW + 14), 500 + (i // 3) * (CH + 30))

@functools.lru_cache(maxsize=8)
def pat_card(i):
    im = paper(CW, CH, (238, 232, 214), 50 + i, 0.8, None, 1.6).copy(); d = ImageDraw.Draw(im)
    d.text((22, 20), f"No. {i + 1}", font=F(TYPE, 40), fill=col(INKC, 235))
    d.text((CW - 22, 24), PAT[i], font=F(SERIF, 34), fill=col(INKC, 225), anchor="ra")
    d.line([(20, 80), (CW - 20, 80)], fill=col(INKC, 150), width=2)
    d.text((22, 96), "体重记录", font=F(MED, 24), fill=(110, 104, 96, 255))
    return im

def _curve(d, x, y, w, pts, k, color, a=255, seed=0):
    P = [(x + px * w, y + py * 26) for px, py in pts]
    stroke(d, [(x, y - 40), (x, y + 76)], (120, 116, 110), 3, 1, a * 0.8, seed + 50, 0.8)       # 断气那一刻
    stroke(d, P, color, 6, k, a, seed, 1.4, 8)

@scene(9, 12, ink=(238, 232, 214))
def s_six(S):
    L, d = S.L, S.d
    void = (3, 5)
    for i in range(6):
        cx, cy = _cpos(i); a = S.on(9, 0.4, 0.1 + i * 0.13)
        dim = 1.0
        if S.u(12) > 0 and i != 0: dim = lerp(1.0, 0.45, S.on(12, 0.6))
        place(L, pat_card(i), cx, cy + 50 * (1 - a), CANG[i], a * dim)
        x = cx - CW / 2 + 52; y = cy + 40; al = 255 * dim
        if i == 0 and S.u(12) > 0:
            _curve(d, x, y, CW - 110, [(-0.2, 0), (0, 0), (0.02, 1.7), (1, 1.7)], S.kk(12, "断气那一刻", 0.9), RED, al, 1)
        if i in (1, 2) and S.u(11) > 0:
            _curve(d, x, y, CW - 110, [(-0.2, 0), (0, 0), (0.02, 1.0), (0.5, 1.0), (0.52, 2.2), (1, 2.2)], S.kk(11, "两个轻了", 1.6), PENCIL, al, 2 + i)
        if i == 4 and S.u(11) > 0:
            _curve(d, x, y, CW - 110, [(-0.2, 0), (0, 0), (0.02, 1.2), (0.5, 1.2), (0.52, 0), (1, 0)], S.kk(11, "一个轻了", 1.6), PENCIL, al, 6)
    if S.u(10) > 0:
        for j, i in enumerate(void):
            cx, cy = _cpos(i); kw = "一个是秤" if j == 0 else "人就走了"
            stampi(S.U, "作废", (cx, cy + 40), S.kk(10, kw, 0.5), 76, RED, -14 + j * 6)
    if S.u(11) > 0 and S.u(12) < 0:
        label(S, "竖线：断气那一刻　往下：变轻", MID, 1150, -0.5, S.on(11, 0.4, 0.3), 30)
    if S.u(12) > 0:
        cx, cy = _cpos(0)
        hcircle(S.d, (cx, cy), CW * 0.57, CH * 0.57, RED, 8, S.kk(12, "只有一个人", 0.8), 255, 7)
        a = S.at_kw(12, "只有一个人", 0.4)
        place(S.U, slip("六个人里，对得上的只有一个", 54, KAI, RED, CARDW, 30, 20, 61, 0.5), MID, 1180 + 40 * (1 - a), -1.2, a)
    label(S, "卡片为复原示意", 870, 1246, 1.5, S.on(9, 0.4, 0.8) * (1 - (S.on(12, 0.3) if S.u(12) > 0 else 0)), 26)


# ------------------------------------------------------------------ 13 十五条狗
@functools.lru_cache(maxsize=8)
def dog_stamp(s=1.0, seed=0, color=INKC):
    """一只狗的剪影，像橡皮章盖出来的"""
    w, h = int(170 * s), int(130 * s); m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); x, y = 80 * s, 118 * s
    d.rounded_rectangle([x - 44 * s, y - 62 * s, x + 34 * s, y - 28 * s], 16 * s, fill=255)
    for lx in (-38, -24, 16, 28): d.rounded_rectangle([x + lx * s - 5 * s, y - 34 * s, x + lx * s + 5 * s, y], 4 * s, fill=255)
    d.ellipse([x + 20 * s, y - 88 * s, x + 62 * s, y - 50 * s], fill=255)
    d.rounded_rectangle([x + 46 * s, y - 74 * s, x + 76 * s, y - 58 * s], 7 * s, fill=255)
    d.polygon([(x + 24 * s, y - 80 * s), (x + 22 * s, y - 104 * s), (x + 40 * s, y - 86 * s)], fill=255)
    d.line([(x - 42 * s, y - 56 * s), (x - 62 * s, y - 84 * s)], fill=255, width=int(9 * s))
    a = np.asarray(m.filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255
    n = _noise(h, w, 4, seed); n2 = _noise(h, w, 2, seed + 1)
    a = np.clip((a - 0.5 + (n - 0.5) * 0.5) * 6, 0, 1) * np.clip(0.62 + 0.5 * n2 + 0.2 * n, 0.4, 1.0)
    out = np.zeros((h, w, 4), np.uint8); out[..., 0], out[..., 1], out[..., 2] = color; out[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")

@scene(13, 13)
def s_dogs(S):
    L, d = S.L, S.d
    page(S, (70, 290, 1010, 1250), "ruled", (236, 229, 208), 13)
    note(d, "又称了十五条狗", (150, 318), 56, INKC, "la", 255 * S.on(13))
    for i in range(15):
        a = S.on(13, 0.2, 0.25 + i * 0.07)
        x = 190 + (i % 5) * 168; y = 500 + (i // 5) * 196
        if a > 0:
            im = dog_stamp(1.0, i % 4)
            put(S.L, im, (x - 80, y - 70 + 10 * (1 - a)), a)
            note(d, "—", (x + 4, y + 62), 40, PENCIL, "mm", 255 * S.at_kw(13, "一条都没变轻", 0.3, 0.1 - i * 0.03))
    k = S.kk(13, "一条都没变轻", 0.6)
    note(d, "变轻的：", (560, 1120), 60, RED, "la", 255 * S.at_kw(13, "一条都没变轻", 0.3))
    num(d, "0", (800, 1150), 150, RED, 255 * S.at_kw(13, "一条都没变轻", 0.3))
    hunder(d, 560, 900, 1218, RED, 6, k, 255, 9, double=True)


# ------------------------------------------------------------------ 14 同年的反驳
@scene(14, 14)
def s_rebut(S):
    L, d = S.L, S.d
    im = scan("am_clarke", 1000)
    place(L, im, MID, 470, -1.0)
    hunder(d, 112, 420, 596, RED, 6, S.kk(14, "同年", 0.6, 0.4), 255, 3)
    place(S.U, slip("同年 5 月，同一本期刊", 38, KAI, RED, CARDW, 22, 12, 19, 0.5), 760, 300, 3, S.on(14, 0.4, 0.6))
    pg = paper(940, 520, (236, 229, 208), 14, 0.8, "grid")
    a0 = S.at_kw(14, "体温", 0.45)
    place(L, pg, MID, lerp(SY1 + 300, 1000, a0), 0.8, 1.0)
    if a0 > 0.95:
        steps = [("体温升高", "体温"), ("出一身汗", "出一身汗"), ("汗蒸发", "汗一蒸发"), ("人就轻了", "人就轻了")]
        x = 110; y = 800
        for i, (s, kw) in enumerate(steps):
            a = S.at_kw(14, kw, 0.3); w = tw(s, 44, KAI)
            note(d, s, (x, y), 44, RED if i == 3 else INKC, "la", 255 * a)
            if i < 3: harrow(d, (x + w + 8, y + 30), (x + w + 44, y + 30), PENCIL, 5, S.kk(14, steps[i + 1][1], 0.3), 255, 20 + i, 12)
            x += w + 54
        a = S.at_kw(14, "狗身上", 0.35)
        if a > 0:
            put(L, dog_stamp(1.25, 1), (120, 930), a)
            note(d, "狗几乎没有汗腺", (350, 960), 56, INKC, "la", 255 * a)
            note(d, "所以不轻", (350, 1050), 56, RED, "la", 255 * S.at_kw(14, "所以不轻", 0.3))
            hunder(d, 350, 580, 1126, RED, 5, S.kk(14, "所以不轻", 0.5), 255, 31)


# ------------------------------------------------------------------ 15–17 空秤
@scene(15, 17, cam=0.05)
def s_empty(S):
    L, d = S.L, S.d
    plate(S, MID, 690, 900, 0.6)
    a = S.at_kw(15, "这个实验", 0.45) if S.u(15) > 0 else 0
    if a > 0:
        q = slip("这个实验，得重复很多次，\n才能下结论。", 50, SERIFB, INKC, CARDW, 40, 30, 15, 0.6, lh=1.5)
        place(S.U, q, MID - 20, lerp(SY1 + 200, 1090, a), -1.6)
        label(S, "麦克杜格尔，1907", 800, lerp(SY1 + 200, 1090, a) + 118, -1.6, S.on(15, 0.4, 1.6), 30)
    if S.u(16) > 0:
        k = S.on(16, 0.4)
        place(S.U, slip("一百多年过去", 44, KAI, (44, 42, 48), (236, 230, 212), 26, 16, 16, 0.6), 290, 330 - 60 * (1 - k), -3, k)
        k2 = S.at_kw(16, "没人", 0.4)
        place(S.U, slip("没人重复出来", 54, KAI, RED, CARDW, 28, 18, 17, 0.5), 720, 400 - 60 * (1 - k2), 2.5, k2)


# ------------------------------------------------------------------ 18–19 问题换了个对象
def glow_bubble(S, cx, cy, w, h, a=1.0):
    """秤台上那个发光的对话框（封面母题）"""
    G = S.glow(); d = ImageDraw.Draw(G)
    pulse = 0.5 + 0.5 * math.sin(S.t * 2.2)
    c = col(GLOW, 255 * a)
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 36, fill=c)
    d.polygon([(cx - w * 0.22, cy + h / 2 - 4), (cx - w * 0.30, cy + h / 2 + 46), (cx - w * 0.02, cy + h / 2 - 4)], fill=c)
    for i in range(3):
        r = 14; x = cx - 50 + i * 50; yy = cy - 5 * math.sin(S.t * 3 - i * 0.7)
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=col((60, 40, 10), 255 * a))
    halo = Image.new("RGBA", (int(w + 360), int(h + 360)), (0, 0, 0, 0))
    ImageDraw.Draw(halo).ellipse([90, 90, w + 270, h + 270], fill=col(GLOW, (70 + 40 * pulse) * a))
    put(S.U, halo.filter(ImageFilter.GaussianBlur(60)), (cx - w / 2 - 180, cy - h / 2 - 180))

@scene(18, 19, cam=0.05)
def s_today(S):
    L = S.L; d = ImageDraw.Draw(S.U)
    r = plate(S, MID, 600, 880, 0.6)
    a = S.at_kw(18, "换了个对象", 0.6) if S.u(18) > 0 else 0
    if a > 0:
        cx, cy = pt(r, 0.42, 0.52)
        glow_bubble(S, cx, cy - 40 * (1 - a), 270, 160, a)
    qs = [("有灵魂吗？", "有灵魂吗"), ("有意识吗？", "有意识吗"), ("它会思考吗？", "它会思考吗")]
    x = 110
    for i, (s, kw) in enumerate(qs):
        k = S.at_kw(19, kw, 0.35) if S.u(19) > 0 else 0
        T(d, s, (x, 1140 + 14 * (1 - k)), 54, SERIFB, CHALK, "la", 255 * k); x += tw(s, 54, SERIFB) + 26


# ------------------------------------------------------------------ 20–24 两派
def camp_notes(S, a1, a2, k1=0.0, k2=0.0, y1=520, y2=900, dim=1.0):
    n1 = slip("“它就是个统计模型，\n  算概率而已。”", 58, KAI, INKC, (238, 232, 212), 40, 30, 71, 0.7, lh=1.5)
    n2 = slip("“人脑不也就是\n  几百亿个神经元？\n  数学上，是一回事。”", 58, KAI, INKC, (220, 226, 232), 40, 30, 72, 0.7, lh=1.5)
    place(S.L, n1, 420 - 200 * (1 - a1), y1, -2.6, a1 * dim)
    place(S.L, n2, 640 + 200 * (1 - a2), y2, 2.2, a2 * dim)
    stampi(S.U, "比方", (780, y1 + 70), k1, 84, RED, -12)
    stampi(S.U, "比方", (300, y2 + 130), k2, 84, RED, 9)

@scene(20, 24)
def s_camps(S):
    d = ImageDraw.Draw(S.U)
    if S.u(21) < 0:
        k = S.on(20)
        T(d, "评论区", (MID, 660), 120, SERIFB, CHALK, "mm", 255 * k)
        T(d, "吵成两派", (MID, 840), 70, KAI, (200, 196, 184), "mm", 255 * S.at_kw(20, "吵成两派", 0.35))
        return
    dim = lerp(1.0, 0.5, S.on(24, 0.5)) if S.u(24) > 0 else 1.0
    y1 = lerp(520, 470, S.on(24, 0.5)) if S.u(24) > 0 else 520
    y2 = lerp(900, 800, S.on(24, 0.5)) if S.u(24) > 0 else 900
    camp_notes(S, S.on(21, 0.45), S.on(22, 0.45), S.kk(23, "打比方", 0.5) if S.u(23) > 0 else 0, S.kk(23, "打比方", 0.5, 0.35) if S.u(23) > 0 else 0, y1, y2, dim)
    if S.u(24) > 0:
        s = "一样一样查"; k = S.at_kw(24, "一样一样查", 0.4)
        T(d, "这一期，不打比方", (MID, 1110), 50, KAI, (200, 196, 184), "mm", 255 * S.on(24))
        T(d, s, (MID, 1200), 84, SERIFB, CHALK, "mm", 255 * k)
        w = tw(s, 84, SERIFB)
        stroke(d, [(MID - w / 2, 1256), (MID, 1262), (MID + w / 2, 1254)], SUN, 8, S.kk(24, "一样一样查", 0.5, 0.2), 255, 5, 3)


# ================================================================== 第一幕
def chalk(S): return ImageDraw.Draw(S.U)

def neq(d, c, r, color=RED, k=1.0, a=255, seed=0, w=8):
    """手画的不等号"""
    x, y = c
    stroke(d, [(x - r, y - r * 0.32), (x + r, y - r * 0.36)], color, w, clamp(k * 3), a, seed, 1.5, 10)
    stroke(d, [(x - r, y + r * 0.36), (x + r, y + r * 0.30)], color, w, clamp(k * 3 - 1), a, seed + 1, 1.5, 10)
    stroke(d, [(x + r * 0.5, y - r * 0.95), (x - r * 0.5, y + r * 0.95)], color, w, clamp(k * 3 - 2), a, seed + 2, 1.5, 10)

FOUR = [("能力", "会不会推理、解题"), ("意识", "里面有没有「感觉」"), ("感受", "会不会好受、难受"), ("灵魂", "不靠身体的「我」")]
FW, FH = 430, 400
FANG = [-1.4, 1.1, 0.9, -1.2]
def _fpos(i): return (MID - 226 + (i % 2) * 452, 520 + (i // 2) * 430)

@functools.lru_cache(maxsize=8)
def concept_card(i):
    t, g = FOUR[i]
    im = paper(FW, FH, (238, 232, 214), 80 + i, 0.8, None, 1.2).copy(); d = ImageDraw.Draw(im)
    d.text((30, 26), f"No. {i + 1}", font=F(TYPE, 38), fill=col(RED, 230))
    d.line([(28, 84), (FW - 28, 84)], fill=col(INKC, 140), width=2)
    d.text((30, 110), t, font=F(SERIFB, 128), fill=col(INKC, 240))
    d.text((32, 300), g, font=F(KAI, 38), fill=col((70, 66, 70), 240))
    return im

def four(S, lit=None, appear=None, a=1.0):
    for i in range(4):
        cx, cy = _fpos(i); k = a if appear is None else appear(i)
        if k <= 0: continue
        dim = 1.0 if (lit is None or i in lit) else 0.4
        place(S.L, concept_card(i), cx, cy + 40 * (1 - k), FANG[i], k * dim)

@scene(25, 27, ink=(238, 232, 214))
def s_four(S):
    k4 = S.at_kw(26, "四件事", 0.45) if S.u(26) > 0 else 0
    if k4 < 1:
        ws = [("「会思考」", 380, 520, -5), ("「有意识」", 660, 720, 4), ("「有灵魂」", 420, 930, -2)]
        for i, (s, x, y, ang) in enumerate(ws):
            a = S.on(25, 0.4, 0.2 + i * 0.3) * (1 - k4)
            place(S.L, slip(s, 96, SERIFB, INKC, (236, 229, 208), 36, 26, 90 + i, 0.8), x, y + 40 * (1 - S.on(25, 0.4, 0.2 + i * 0.3)), ang, a)
        rtext(S.U, "吵的，是同一件事吗？", (MID, 1150), 60, KAI, CHALK, -2, S.at_kw(25, "同一件事", 0.4) * (1 - k4))
    if k4 > 0:
        four(S, lit=((0,) if S.u(27) > 0 else None), appear=lambda i: eout((S.t_kw(26, "四件事") - i * 0.13) / 0.4))
        if S.u(27) > 0:
            cx, cy = _fpos(0); hunder(S.d, cx - 180, cx + 80, cy + 60, RED, 7, S.kk(27, "能力", 0.5), 255, 3)


# ------------------------------------------------------------------ 28–29 蝙蝠
@scene(28, 29, cam=0.0)
def s_bat(S):
    L, d = S.L, S.d
    k = S.span(28, 29)
    kb(L, IM("bat"), (0, SY0, W, SY1), lerp(1.0, 1.35, ease(k)), (lerp(0.5, 0.42, k), lerp(0.45, 0.30, k)), 1.0, radius=0, shadow=False)
    a = S.at_kw(28, "感觉", 0.4)
    place(S.U, slip("意识：里面有没有「感觉」", 50, SERIFB, INKC, CARDW, 30, 20, 28, 0.6), 400, lerp(SY0 - 80, 340, a), -1.5)
    a = S.at_kw(28, "内格尔", 0.4)
    place(S.U, slip("内格尔", 76, SERIFB, INKC, CARDW, 34, 22, 29, 0.6), 220, lerp(SY1 + 100, 1000, a), -2.5)
    place(S.U, slip("Thomas Nagel · 哲学家 · 1974", 32, MED, (60, 56, 52), CARDW, 24, 14, 30, 0.5), 720, lerp(SY1 + 100, 1030, a), 1.2, S.at_kw(28, "内格尔", 0.4, -0.3))
    a = S.at_kw(28, "蝙蝠", 0.45)
    if a > 0:
        im = slip("What Is It Like to Be a Bat?", 52, OLDB, INKC, (232, 224, 200), 34, 24, 31, 0.9)
        y = lerp(SY1 + 120, 1170, a); place(S.U, im, MID, y, 1.0)
        if S.u(29) > 0: pass
    if S.u(29) > 0:
        a = S.at_kw(29, "那里头", 0.4)
        place(S.U, slip("那里头，是有滋味的", 56, KAI, RED, CARDW, 30, 18, 32, 0.5), 660, 520, 3, a)


# ------------------------------------------------------------------ 30 感受
@scene(30, 30, ink=(238, 232, 214))
def s_feel(S):
    four(S, lit=(2,))
    cx, cy = _fpos(2)
    hcircle(S.d, (cx - 60, cy - 10), 150, 100, RED, 7, S.kk(30, "道德", 0.7), 255, 4)
    a = S.at_kw(30, "道德", 0.4)
    place(S.U, slip("道德上最要紧", 50, KAI, RED, CARDW, 28, 16, 33, 0.5), cx + 120, cy - 190, 4, a)
    place(S.U, slip("会不会受苦，看的就是它", 44, KAI, (44, 42, 48), (236, 230, 212), 26, 16, 34, 0.6), MID + 150, 1200, -1.5, S.at_kw(30, "受苦", 0.4))


# ------------------------------------------------------------------ 31 灵魂（笛卡尔插图）
@scene(31, 31, cam=0.0)
def s_soul(S):
    L = S.L
    k = ease(S.frac(31))
    kb(L, IM("descartes"), (0, SY0, W, SY1), lerp(1.0, 1.3, k), (lerp(0.5, 0.40, k), lerp(0.45, 0.30, k)), 1.0, radius=0, shadow=False)
    a = S.on(31, 0.45, 0.2)
    place(S.U, slip("灵魂", 110, SERIFB, INKC, CARDW, 40, 24, 35, 0.6), 250, lerp(SY1 + 120, 1000, a), -2)
    a2 = S.at_kw(31, "不靠身体", 0.45)
    place(S.U, slip("不靠身体、能一直延续的「我」", 50, KAI, (44, 42, 48), (236, 230, 212), 28, 18, 36, 0.6), 580, lerp(SY1 + 120, 1160, a2), 1.2)
    label(S, "笛卡尔《论人》插图（1677 年拉丁文版）", 700, 300, 1, S.on(31, 0.4, 0.8), 26)


# ------------------------------------------------------------------ 32–33 各说各话
@scene(32, 33, ink=(238, 232, 214))
def s_talkpast(S):
    d = S.d; c = chalk(S)
    lit = (0,) if S.u(33) > 0 else (0, 1)
    four(S, lit=lit)
    if S.u(33) < 0:
        (x0, y0), (x1, y1) = _fpos(0), _fpos(1)
        hcircle(d, (x0 - 50, y0 + 10), 140, 96, RED, 7, S.kk(32, "能力", 0.6), 255, 3)
        hcircle(d, (x1 - 50, y1 + 10), 140, 96, BLUEINK, 7, S.kk(32, "意识", 0.6), 255, 4)
        k3 = S.kk(32, "越吵越远", 0.7)
        if k3 > 0:
            harrow(c, (MID - 30, 760), (MID - 300, 800), CHALK, 7, k3, 255, 5, 26, 0.12)
            harrow(c, (MID + 30, 760), (MID + 300, 800), CHALK, 7, k3, 255, 6, 26, -0.12)
            place(S.U, slip("越吵越远", 56, KAI, RED, CARDW, 28, 14, 321, 0.5), MID, 716, -2, clamp(k3 * 2))
    else:
        x0, y0 = _fpos(0)
        hcircle(d, (x0 - 50, y0 + 10), 140, 96, RED, 7, 1.0, 255, 3)
        place(S.U, slip("先说这一件", 50, KAI, RED, CARDW, 26, 14, 331, 0.5), x0 + 40, y0 + 268, -3, S.on(33, 0.3))


# ------------------------------------------------------------------ 34–36 图灵
@scene(34, 36, ink=(236, 229, 208))
def s_turing(S):
    L, d = S.L, S.d
    off = S.on(36, 0.4)
    if off < 1:
        al = 255 * (1 - off)
        page(S, (70, 290, 1010, 1130), None, (236, 229, 208), 34, 1 - off)
        T(d, "COMPUTING MACHINERY", (140, 340), 44, TYPE, INKC, "la", al * S.on(34))
        T(d, "AND INTELLIGENCE", (140, 400), 44, TYPE, INKC, "la", al * S.on(34))
        T(d, "A. M. Turing    1950", (140, 480), 32, TYPE, (90, 86, 80), "la", al * S.on(34, 0.4, 0.3))
        stroke(d, [(140, 540), (940, 538)], INKC, 3, S.on(34, 0.4, 0.4), al, 2, 1.0)
        u = S.t_kw(34, "开头就问") - 0.5      # 说「开头就问」时开始打字，说到「机器能思考吗」正好打完
        typed(d, "Can machines think?", (140, 640), 76, u, 16, INKC, TYPE, "la", al)
        note(d, "机器能思考吗？", (146, 770), 58, BLUEINK, "la", al * clamp((u - 1.0) / 0.3))
        if S.u(35) > 0:
            hstrike(d, 130, 930, 684, RED, 8, S.kk(35, "太含糊", 0.5), al, 3)
            rtext(S.U, "太含糊", (800, 800), 70, KAI, RED, 6, S.at_kw(35, "太含糊", 0.3) * (1 - off))
            k = S.kk(35, "能测", 0.5)
            harrow(d, (300, 870), (300, 960), INKC, 6, k, al, 7, 22)
            note(d, "不如换一个能测的问题", (146, 990), 62, INKC, "la", al * S.at_kw(35, "能测", 0.35))
        place(S.U, slip("图灵", 84, SERIFB, INKC, CARDW, 36, 22, 37, 0.6), 830, 1190, 2.5, S.on(34, 0.4, 0.3) * (1 - off))
    if off > 0:
        al = 255 * off
        page(S, (70, 290, 1010, 1250), "grid", (236, 229, 208), 36, off)
        note(d, "图灵的「模仿游戏」", (130, 330), 56, INKC, "la", al)
        # 中间一堵墙，上面两块屏，下面是提问的人
        hline(d, (130, 800), (950, 800), INKC, 7, S.kk(36, "隔着屏幕", 0.6), al, 3, 2.5)
        hatch(d, (130, 800, 950, 830), INKC, 22, 3, S.kk(36, "隔着屏幕", 0.8), al * 0.8, 40)
        for i, kw in enumerate(["真人", "机器"]):
            k = S.kk(36, kw, 0.7); x = 170 + i * 440
            hscreen(d, (x, 450, x + 300, 680), INKC, 6, k, al, 10 + i * 30)
            T(d, "？", (x + 150, 566), 120, HAND, RED, "mm", al * clamp(k * 2 - 1))
        k = S.kk(36, "一个人", 0.8)
        hfig(d, MID, 1040, 1.7, INKC, 6, k, al, 60)
        rtext(S.U, "隔着屏幕", (MID, 870), 44, KAI, PENCIL, 0, S.at_kw(36, "隔着屏幕", 0.3))
        note(d, "猜：哪个是人？", (650, 1004), 46, RED, "la", al * S.at_kw(36, "猜哪个", 0.3))
        label(S, "示意", 930, 320, 2, off, 26)


# ------------------------------------------------------------------ 37–39 圣迭戈的实验
@functools.lru_cache(maxsize=4)
def num_card(big, small, w=560, h=330, color=RED, seed=38, size=230):
    im = paper(w, h, CARDW, seed, 0.7, None, 1.2).copy(); d = ImageDraw.Draw(im)
    d.text((36, 30), small, font=F(SERIF, 38), fill=col(INKC, 235))
    d.text((34, h - 30), big, font=F(ABRIL, size), fill=col(color, 240), anchor="ls")
    return im

@scene(37, 39)
def s_ucsd(S):
    L, d = S.L, S.d
    im = scan("scr_turing", 1000); cy = 250 + im.height / 2
    place(L, im, MID, cy, -0.8)
    y0 = cy - im.height / 2
    if S.u(38) > 0:    # 荧光笔划那一句：GPT-4.5 was judged to be the human 73% of the time
        k = S.kk(38, "百分之七十三", 0.6)
        marker(S.U, 390, y0 + im.height * 0.512, 500, 36, k, MARK, 120, 3)
    place(S.U, slip("加州大学圣迭戈分校 · 2025", 34, KAI, RED, CARDW, 22, 12, 39, 0.5), 720, 290, 2.5, S.at_kw(37, "圣迭戈", 0.4))
    out = S.on(39, 0.4)
    if S.u(38) > 0:
        a = S.at_kw(38, "百分之七十三", 0.35, 0.05)
        place(S.U, num_card("73%", "GPT-4.5 被当成真人"), 370, lerp(SY1 + 200, 1080, a), -2.5, 1 - out * 0.0)
        b = S.at_kw(38, "比真人", 0.4)
        place(S.U, num_card("27%", "同场真人被认出来", 400, 250, INKC, 40, 150), 800, lerp(SY1 + 200, 1150, b), 3)
        label(S, "据论文数据", 905, 958, 3, b * (1 - out), 26)
    if out > 0:
        im2 = slip("emm 我也不太确定诶\n刚才还打错子了…", 48, KAI, INKC, (238, 234, 222), 36, 28, 41, 0.5, lh=1.6)
        y = lerp(SY1 + 200, 700, out)
        place(S.U, im2, 520, y, 1.5)
        label(S, "聊天内容为示意", 790, y + 112, 1.5, out, 26)
        place(S.U, slip("它赢在：会像人一样犯错", 54, KAI, RED, CARDW, 30, 18, 42, 0.5), 560, y - 190, -2, S.at_kw(39, "犯错", 0.4))


# ------------------------------------------------------------------ 40–43 三个圈
@scene(40, 43, ink=(236, 229, 208))
def s_circles(S):
    L, d = S.L, S.d
    page(S, (60, 280, 1020, 1262), None, (236, 229, 208), 40)
    C = [("像人", (300, 540), "像人", 40), ("聪明", (780, 540), "不等于聪明", 40), ("里面有人", (MID, 990), "里面有人", 40)]
    foc = 2 if S.u(42) > 0 else (1 if S.u(41) > 0 else None)
    for i, (s, (cx, cy), kw, n) in enumerate(C):
        k = S.kk(n, kw, 0.7)
        if k <= 0: continue
        on = foc == i; al = 255 * (1.0 if (foc is None or on) else 0.35)
        hcircle(d, (cx, cy), 176, 170, RED if on else INKC, 8 if on else 6, k, al, 10 + i, 30)
        if on: hcircle(d, (cx, cy), 190, 182, RED, 5, S.kk(41 if i == 1 else 42, "思考", 0.8), al, 20 + i, 20, -60)
        T(d, s, (cx, cy - (50 if on else 0)), 84 if len(s) < 3 else 68, SERIFB, INKC, "mm", al * clamp(k * 2))
        if on and i == 1:
            kk = S.kk(41, "长短不齐", 0.8)
            for j, h in enumerate([70, 26, 92, 40, 16, 80, 34]):
                x = cx - 105 + j * 30
                if kk * 7 > j: hatch(d, (x, cy + 110 - h, x + 20, cy + 110), INKC, 7, 3, 1.0, al, 50 + j)
            note(d, "推理的活，能干", (cx, cy + 210), 44, BLUEINK, "ma", al * S.at_kw(41, "能", 0.3))
        if on and i == 2:
            note(d, "= 意识", (cx, cy + 30), 60, RED, "ma", al * S.at_kw(42, "意识", 0.3))
    a1 = S.at_kw(40, "不等于聪明", 0.3); a2 = S.at_kw(40, "里面有人", 0.3)
    dim = 1.0 if foc is None else 0.3
    neq(d, (MID, 540), 44, RED, S.kk(40, "不等于聪明", 0.5), 255 * dim, 61)
    neq(d, (700, 780), 40, RED, S.kk(40, "里面有人", 0.5), 255 * (0 if foc == 1 else dim), 64)
    if S.u(43) > 0:
        harrow(d, (800, 1120), (730, 1050), RED, 6, S.kk(43, "难的", 0.5), 255, 31, 22, 0.2)
        note(d, "难的在这儿", (760, 1130), 48, RED, "la", 255 * S.on(43))
