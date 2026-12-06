# -*- coding: utf-8 -*-
"""第二幕（人脑也就是几百亿个神经元？）。真版画、真手稿做底，图解都是纸上手画的。"""
import math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from render import scene
from style import *
from mat import *
from mat import _noise
from scenelib import IM, KEYED, kb, put
from desk_a import label, chalk, neq, camp_notes, MID

PG = (236, 229, 208)       # 图解用纸的颜色


def numzh(d, s, xy, size, fill=INKC, a=255, zh=0.62, font=None):
    """数字用粗衬线，汉字用宋体，排在一条基线上。xy 是左下角。"""
    x, y = xy
    run = ""; kind = None
    def flush():
        nonlocal x, run
        if not run: return
        if kind:
            f = F(ABRIL, size); d.text((x, y), run, font=f, fill=col(fill, a), anchor="ls"); x += f.getlength(run) + size * 0.06
        else:
            f = F(font or SERIFB, int(size * zh)); d.text((x, y - size * 0.02), run, font=f, fill=col(fill, a), anchor="ls"); x += f.getlength(run) + size * 0.06
        run = ""
    for ch in s:
        k = ch.isascii() and ch != " "
        if ch == " ": flush(); x += size * 0.18; continue
        if kind is not None and k != kind: flush()
        kind = k; run += ch
    flush(); return x


@functools.lru_cache(maxsize=64)
def num_slip(s, size=150, fill=RED, tone=CARDW, seed=50, sub=None, zh=0.62):
    tmp = ImageDraw.Draw(Image.new("RGBA", (8, 8))); w = int(numzh(tmp, s, (0, 0), size, fill, 0, zh)) + 64
    h = int(size * 1.08) + (58 if sub else 20)
    im = paper(w, h, tone, seed, 0.7, None, 1.2).copy(); d = ImageDraw.Draw(im)
    if sub: d.text((32, 20), sub, font=F(SERIF, 36), fill=col(INKC, 235))
    numzh(d, s, (30, h - 26), size, fill, 240, zh)
    return im


# ------------------------------------------------------------------ 44–45 那句话
@scene(44, 45)
def s_claim(S):
    c = chalk(S)
    n2 = slip("“人脑不也就是\n  几百亿个神经元？”", 72, KAI, INKC, (220, 226, 232), 46, 34, 72, 0.7, lh=1.5)
    a = S.on(44, 0.5)
    k45 = S.on(45, 0.5) if S.u(45) > 0 else 0
    y = lerp(700, 520, k45)
    place(S.L, n2, MID, y + 60 * (1 - a), -2.0, a)
    T(c, "先看第二派那句", (MID, y - 210), 46, KAI, (200, 196, 184), "mm", 255 * a)
    if k45 > 0:
        hcircle(S.d, (MID + 40, y + 50), 330, 80, RED, 7, S.kk(45, "三个地方", 0.7), 255, 4, 30)
        for i, s in enumerate(["① 数字", "② 单个的神经元", "③ 接线图"]):
            kk = eout((S.t_kw(45, "三个地方") - 0.3 - i * 0.25) / 0.35)
            place(S.U, slip(s, 56, KAI, RED, CARDW, 30, 16, 45 + i, 0.5), 300 + i * 150, 830 + i * 130 + 30 * (1 - kk), [-2, 1.5, -1][i], kk)
        rtext(S.U, "三个地方，想当然", (700, 800), 50, KAI, CHALK, 4, S.at_kw(45, "想当然", 0.4))


# ------------------------------------------------------------------ 46–49 数字
_r = np.random.default_rng(48)
SOUP = [(_r.uniform(0.08, 0.92), _r.uniform(0.30, 0.94), _r.uniform(3, 6)) for _ in range(170)]
NUC = [(_r.uniform(0.12, 0.88), _r.uniform(0.12, 0.88)) for _ in range(40)]
NUC = [p for i, p in enumerate(NUC) if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > 0.022 for q in NUC[:i])][:14]

@scene(46, 49, ink=PG, cam=0.02)
def s_count(S):
    L, d = S.L, S.d
    off = S.on(48, 0.5)
    if off < 1:
        k = S.span(46, 47)
        kb(L, IM("vesalius_top"), (0, SY0, W, SY1), lerp(1.0, 1.18, ease(k)), (0.5, lerp(0.5, 0.42, k)), 1.0, radius=0, shadow=False)
        place(S.U, slip("第一 · 数字", 48, KAI, RED, CARDW, 28, 16, 46, 0.5), 250, 320, -2.5, S.on(46) * (1 - off))
        a = S.at_kw(46, "一千亿", 0.4)
        place(S.U, num_slip("1000 亿", 170, INKC, CARDW, 51, "很多书上写：人脑的神经元"), 400, lerp(SY1 + 200, 1080, a), -2.0, 1 - off)
        if S.u(47) > 0:
            place(S.U, slip("半个世纪，人人都在引用", 44, KAI, (44, 42, 48), (236, 230, 212), 26, 16, 47, 0.6), 700, 780, 2.0, S.on(47) * (1 - off))
            kk47 = S.kk(47, "没人真数过", 0.35) * (1 if off == 0 else 0)
            if kk47 > 0:      # 印章盖在版画的黑线上看不清，先垫一张纸条
                place(S.U, slip("没人真数过", 64, SERIFB, RED, CARDW, 34, 20, 471, 0.5), 770, 925 - 30 * (1 - kk47), -6, kk47)
        label(S, "维萨里《人体的构造》，1543", 780, 300, 1.5, S.on(46, 0.4, 0.6) * (1 - off), 26)
    if off > 0:
        al = 255 * off
        page(S, (50, 270, 1030, 1272), "grid", PG, 48, off)
        place(S.U, slip("2009 · 巴西", 42, KAI, RED, CARDW, 24, 14, 49, 0.5), 840, 300, 2.5, off)
        note(d, "把脑组织打成一锅均匀的汤", (110, 320), 46, INKC, "la", al * S.at_kw(48, "一锅", 0.3))
        # 烧杯
        bx0, by0, bx1, by1 = 120, 440, 470, 850
        kbk = S.kk(48, "一锅", 0.8)
        stroke(d, [(bx0 - 14, by0), (bx0, by0 + 8), (bx0, by1 - 20), (bx0 + 20, by1), (bx1 - 20, by1), (bx1, by1 - 20), (bx1, by0 + 8), (bx1 + 14, by0)], INKC, 6, kbk, al, 3, 2.0)
        stroke(d, [(bx0 + 6, by0 + 110), (bx0 + 120, by0 + 104), (bx0 + 230, by0 + 112), (bx1 - 6, by0 + 106)], BLUEINK, 3, clamp(kbk * 2 - 1), al, 5, 3.0)
        nd = int(len(SOUP) * clamp(kbk * 1.4 - 0.3))
        for i, (fx, fy, r) in enumerate(SOUP[:nd]):
            x = bx0 + fx * (bx1 - bx0) + 3 * math.sin(S.t * 1.3 + i); y = by0 + fy * (by1 - by0) + 2 * math.cos(S.t * 1.1 + i * 2)
            d.ellipse([x - r, y - r, x + r, y + r], fill=col(INKC, al * 0.8))
        ks = S.kk(48, "抽样", 0.5)
        if ks > 0:
            hrect(d, (250, 610, 330, 690), RED, 5, ks, al, 7)
            note(d, "抽样", (490, 610), 38, RED, "la", al * clamp(ks * 2))
            harrow(d, (340, 640), (560, 560), RED, 5, clamp(ks * 1.5 - 0.5), al, 9, 20, -0.12)
        kn = S.kk(48, "细胞核", 2.2)
        if kn > 0 or S.u(49) > 0:
            mx0, my0, mx1, my1 = 580, 420, 950, 790
            hrect(d, (mx0, my0, mx1, my1), RED, 5, clamp(kn * 4) if S.u(49) < 0 else 1, al, 11)
            cnt = int(round(len(NUC) * (kn if S.u(49) < 0 else 1)))
            for i, (fx, fy) in enumerate(NUC):
                x = mx0 + fx * (mx1 - mx0); y = my0 + fy * (my1 - my0)
                hcircle(d, (x, y), 17, 16, INKC, 4, 1.0, al, 30 + i, 20)
                d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=col(INKC, al))
                if i < cnt: htick(d, (x + 4, y - 4), 30, 1.0, RED, 5, al, 60 + i)
            tally(d, 590, 830, cnt, 46, INKC, 5, 80)
            note(d, "一个细胞核一个细胞核地数", (590, 895), 30, PENCIL, "la", al * clamp(kn * 3))
        if S.u(49) > 0:
            numzh(d, "1000 亿", (110, 1090), 90, INKC, 200 * S.on(49))
            hstrike(d, 100, 400, 1058, RED, 9, S.kk(49, "八百六十亿", 0.4), 255, 13)
            a = S.at_kw(49, "八百六十亿", 0.35)
            harrow(d, (420, 1058), (490, 1058), INKC, 6, S.kk(49, "八百六十亿", 0.4, 0.2), 255, 14, 20)
            numzh(d, "约 860 亿", (510, 1100), 124, RED, 255 * a)
            note(d, "少了一成多", (600, 1150), 54, RED, "la", 255 * S.at_kw(49, "一成多", 0.3))
        label(S, "示意", 110, 1220, -1, off, 26)


# ------------------------------------------------------------------ 50–54 单个的神经元
def art_neuron(d, x, y, k, al, t):
    """铅笔画的人工「神经元」：几个输入 → 加一加 → 一道开关 → 输出"""
    for i, dy in enumerate((-90, 0, 90)):
        harrow(d, (x, y + dy), (x + 150, y + dy * 0.35), INKC, 5, clamp(k * 3 - i * 0.3), al, 20 + i, 18)
        ph = (t * 0.8 + i * 0.33) % 1.0
        if k >= 1: px = x + 150 * ph; py = y + dy + (dy * 0.35 - dy) * ph; d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=col(RED, al))
    hcircle(d, (x + 215, y), 58, 56, INKC, 6, clamp(k * 3 - 1), al, 24, 25)
    kk = clamp(k * 3 - 1.4)
    stroke(d, [(x + 188, y), (x + 242, y)], INKC, 7, kk, al, 25, 1); stroke(d, [(x + 215, y - 27), (x + 215, y + 27)], INKC, 7, kk, al, 26, 1)
    harrow(d, (x + 275, y), (x + 330, y), INKC, 5, clamp(k * 3 - 1.6), al, 27, 16)
    hrect(d, (x + 340, y - 52, x + 450, y + 52), INKC, 6, clamp(k * 3 - 1.8), al, 28)
    stroke(d, [(x + 356, y + 26), (x + 392, y + 26), (x + 398, y - 26), (x + 434, y - 26)], RED, 6, clamp(k * 3 - 2.2), al, 29, 1.0, 8)
    harrow(d, (x + 458, y), (x + 520, y), INKC, 5, clamp(k * 3 - 2.4), al, 30, 16)

def pnet(d, x0, y0, w, h, n, al, k=1.0, seed=0, color=INKC):
    """铅笔画的多层网络：n 列小圆点，列与列之间连细线"""
    rows = 4; cols = n + 1
    P = [[(x0 + (w * c / max(1, cols - 1) if cols > 1 else w / 2), y0 + h * (r + 0.5) / rows) for r in range(rows)] for c in range(cols)]
    for c in range(cols - 1):
        if k * cols < c + 0.5: break
        for i, p in enumerate(P[c]):
            for j, q in enumerate(P[c + 1]):
                stroke(d, [p, q], color, 2, 1.0, al * 0.45, seed + c * 16 + i * 4 + j, 1.0, 20)
    for c in range(cols):
        if k * cols < c: break
        for i, (x, y) in enumerate(P[c]):
            d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=col(PG, al)); hcircle(d, (x, y), 10, 10, color, 4, 1.0, al, seed + 300 + c * 4 + i, 20)

@scene(50, 54, ink=PG)
def s_neuron(S):
    L, d = S.L, S.d
    page(S, (40, 262, 1040, 1280), "grid", PG, 50)
    place(S.U, slip("第二 · 单个的神经元", 44, KAI, RED, CARDW, 26, 14, 52, 0.5), 300, 300, -2.0, S.on(50))
    real = S.on(51, 0.5) if S.u(51) > 0 else 0
    k = S.kk(50, "人工神经网络", 1.6)
    note(d, "人工的「神经元」", (90, 370), 42, INKC, "la", 255 * S.at_kw(50, "人工神经网络", 0.3))
    art_neuron(d, 90, 560, k, 255, S.t)
    label(S, "示意", 520, 394, 1.5, S.at_kw(50, "人工神经网络", 0.3))
    note(d, "加一加", (305, 640), 38, BLUEINK, "ma", 255 * S.at_kw(50, "加一加", 0.3))
    note(d, "一道开关", (485, 640), 38, BLUEINK, "ma", 255 * S.at_kw(50, "开关", 0.3))
    if real > 0:
        im = scan("cajal_pyr", 330)
        place(S.U, im, 830 + 300 * (1 - real), 760, 2.0, 1.0)
        label(S, "真神经元 · 卡哈尔绘，1911", 816, 1222, 1, real, 26)
        place(S.U, slip("耶路撒冷希伯来大学 · 2021", 32, KAI, RED, CARDW, 20, 12, 53, 0.5), 400, 730, -1.5, S.at_kw(51, "耶路撒冷", 0.4))
        note(d, "拿深度网络，去模仿这一个", (90, 800), 40, INKC, "la", 255 * S.at_kw(51, "深度网络", 0.3))
    if S.u(52) > 0:
        one = S.on(53, 0.5, max(0.0, S.rows[53]["start"] and 0)) if S.u(53) > 0 else 0
        k1 = S.at_kw(53, "一层就够了", 0.5) if S.u(53) > 0 else 0
        k52 = S.kk(52, "五到八层", 1.0)
        if k1 < 1: pnet(d, 100, 880, 520, 230, 7, 255 * (1 - k1), k52, 5)
        if k1 > 0: pnet(d, 280, 880, 140, 230, 1, 255 * k1, 1.0, 9, RED)
        a = S.at_kw(52, "五到八层", 0.35)
        numzh(d, "5–8 层", (110, 1235), 110, INKC, 255 * a * (1 - 0.6 * k1))
        if S.u(53) > 0:
            kr = S.kk(53, "受体", 0.6)
            for i, (px, py) in enumerate([(790, 560), (880, 640), (770, 700)]):
                hcircle(ImageDraw.Draw(S.U), (px, py), 34, 30, RED, 5, clamp(kr * 2 - i * 0.4), 255, 70 + i, 30)
            place(S.U, slip("拿掉一种受体", 40, KAI, RED, CARDW, 22, 12, 54, 0.5), 820, 430, 3, S.at_kw(53, "受体", 0.4))
            hstrike(d, 100, 400, 1196, RED, 8, S.kk(53, "一层就够了", 0.4), 255, 15)
            numzh(d, "1 层", (430, 1235), 130, RED, 255 * k1)
    if S.u(54) > 0:
        a = S.at_kw(54, "生物零件", 0.4)
        im = slip("复杂，藏在这些生物零件里", 50, KAI, INKC, CARDW, 30, 20, 55, 0.5)
        place(S.U, im, 420, lerp(SY1 + 80, 822, a), -1.0)
        marker(S.U, 420 - im.width / 2 + 30 + 50 * 7, 822 - 20, 204, 46, S.kk(54, "生物零件", 0.5, 0.2), MARK, 120, 6)


# ------------------------------------------------------------------ 55–57 线虫
def _worm_pts(n=302):
    rng = np.random.default_rng(302); out = []
    for i in range(n):
        u = rng.beta(0.75, 1.25) if i % 3 else rng.uniform(0, 1)
        w = 36 * math.sin(math.pi * min(1, u * 1.06 + 0.04)) ** 0.6 + 6
        out.append((u, rng.uniform(-1, 1) * w * 0.72))
    return out
WORM = _worm_pts()
WX0, WX1, WY = 120, 960, 900
def _wxy(u, off):
    L_ = WX1 - WX0; x = WX0 + u * L_; y = WY + 120 * math.sin(u * 2 * math.pi * 1.05 + 0.4)
    dydx = 120 * math.cos(u * 2 * math.pi * 1.05 + 0.4) * 2 * math.pi * 1.05 / L_
    nx, ny = -dydx, 1.0; nl = math.hypot(nx, ny)
    return x + off * nx / nl, y + off * ny / nl
_rg = np.random.default_rng(1986)
WEDGE = []
for _ in range(460):
    i = int(_rg.integers(0, 302)); cand = sorted(range(302), key=lambda j: abs(WORM[j][0] - WORM[i][0]) + (0 if j != i else 9))[:14]
    WEDGE.append((i, int(_rg.choice(cand))))
WP = [_wxy(u, o) for u, o in WORM]

@scene(55, 57, ink=PG)
def s_worm(S):
    L, d = S.L, S.d
    page(S, (40, 600, 1040, 1280), None, PG, 55)
    a = S.at_kw(55, "线虫", 0.5)
    im = scan("worm", 560)
    place(S.L, im, 330, lerp(SY0 - 300, 500, a), -3.0)
    label(S, "线虫显微照片 · NASA", 300, 770, -3.0, a, 24, S.L)
    place(S.U, slip("第三 · 接线图", 44, KAI, RED, CARDW, 26, 14, 56, 0.5), 800, 310, 2.5, S.on(55))
    # 手画的虫身
    ko = S.kk(55, "线虫", 1.2)
    up = [_wxy(u, -(38 * math.sin(math.pi * min(1, u * 1.06 + 0.04)) ** 0.6 + 8)) for u in np.linspace(0, 1, 40)]
    dn = [_wxy(u, (38 * math.sin(math.pi * min(1, u * 1.06 + 0.04)) ** 0.6 + 8)) for u in np.linspace(1, 0, 40)]
    stroke(d, up + dn + [up[0]], INKC, 4, ko, 255, 3, 1.5, 12)
    kd = S.kk(55, "三百零二", 1.2)
    nd = int(302 * kd)
    label(S, "接线图为示意", 180, 1220, -1, S.at_kw(55, "线虫", 0.4), 26)      # 跟着手画的线虫一起出，不等到下一句
    if S.u(56) > 0:
        ke = S.kk(56, "一根一根", 2.4) if S.u(57) < 0 else 1
        for (i, j) in WEDGE[:int(len(WEDGE) * ke)]:
            d.line([WP[i], WP[j]], fill=col(BLUEINK, 150), width=2)
    for i in range(nd):
        x, y = WP[i]; d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=col(INKC, 255))
    a3 = S.at_kw(55, "三百零二", 0.35)
    x = numzh(d, "302", (634, 716), 130, RED, 255 * a3)
    note(d, "个神经元", (x + 2, 668), 32, INKC, "la", 255 * a3)
    if S.u(56) > 0:
        place(S.U, slip("1986 · 一根一根画出来", 40, KAI, INKC, CARDW, 24, 14, 57, 0.5), 740, 1130, 1.5, S.at_kw(56, "一九八六年", 0.4) * (1 - (S.on(57) if S.u(57) > 0 else 0)))
    if S.u(57) > 0:
        kq = S.kk(57, "还远没解释全", 0.5)
        T(d, "？", (900, 1110), 190, KAI, RED, "mm", 255 * clamp(kq * 2))
        note(d, "它怎么动、为什么这么动", (120, 1090), 44, RED, "la", 255 * S.at_kw(57, "这条虫怎么动", 0.3))
        place(S.U, slip("四十年过去，还远没解释全", 44, KAI, RED, CARDW, 26, 14, 58, 0.5), 610, 1206, -1.5, S.at_kw(57, "还远没解释全", 0.4))


# ------------------------------------------------------------------ 58–59 果蝇（暗场）
@scene(58, 59, dark=True, cam=0.06)
def s_fly(S):
    L = S.L; c = chalk(S)
    im = KEYED("flywire"); w = 1040; h = int(im.height * w / im.width)
    a = S.on(58, 0.8)
    key = ("fly", w)
    if key not in _FC: _FC[key] = im.resize((w, h), Image.LANCZOS)
    put(L, _FC[key], (MID - w / 2, 300), a)
    label(S, "FlyWire，普林斯顿大学（Dorkenwald 等，《自然》2024）", MID, 890, 0, a, 26)
    T(c, "果蝇整颗脑的接线图 · 2024", (70, 960), 44, KAI, CHALK, "la", 255 * S.at_kw(58, "果蝇", 0.35))
    a1 = S.at_kw(58, "十三万九千", 0.35)
    x = numzh(c, "139,255", (70, 1110), 120, GLOW, 255 * a1); T(c, "个神经元", (x + 10, 1070), 44, KAI, CHALK, "la", 255 * a1)
    a2 = S.at_kw(58, "五千四百", 0.35)
    x = numzh(c, "5450 万", (70, 1240), 120, GLOW, 255 * a2); T(c, "个连接", (x + 10, 1200), 44, KAI, CHALK, "la", 255 * a2)
    if S.u(59) > 0:
        k = S.at_kw(59, "第一步", 0.4)
        rtext(S.U, "这只是第一步", (820, 1180), 52, KAI, CHALK, 3, k)
        stroke(c, [(640, 1232), (820, 1224), (1000, 1212)], SUN, 7, S.kk(59, "第一步", 0.5, 0.2), 255, 4, 2.5)
_FC = {}


# ------------------------------------------------------------------ 60–61 同构
def hgraph(d, cx, cy, al, k=1.0, sq=False, color=INKC, seed=0, r=22):
    P = [(cx - 100, cy - 80), (cx + 100, cy - 80), (cx + 130, cy + 70), (cx - 20, cy + 110), (cx - 130, cy + 40)]
    E = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (0, 3)]
    for i, (a, b) in enumerate(E): stroke(d, [P[a], P[b]], color, 4, clamp(k * 8 - i), al, seed + i, 1.5)
    for i, (x, y) in enumerate(P):
        if k * 6 < i: break
        if sq: d.rectangle([x - r, y - r, x + r, y + r], fill=col(PG, al)); hrect(d, (x - r, y - r, x + r, y + r), color, 4, 1.0, al, seed + 20 + i, 1.0)
        else: d.ellipse([x - r, y - r, x + r, y + r], fill=col(PG, al)); hcircle(d, (x, y), r, r, color, 4, 1.0, al, seed + 20 + i, 20)
    return P

@scene(60, 61, ink=PG)
def s_iso(S):
    L, d = S.L, S.d
    page(S, (40, 262, 1040, 1280), None, PG, 60)
    off = S.on(61, 0.4) if S.u(61) > 0 else 0
    al = 255 * (1 - off * 0.65)
    note(d, "“数学上，是一回事”", (100, 320), 64, INKC, "la", al * S.on(60))
    hstrike(d, 130, 700, 366, RED, 8, S.kk(60, "说不上", 0.4), al, 3)
    stampi(S.U, "说不上", (860, 370), S.kk(60, "说不上", 0.5, 0.1) * (1 - off), 68, RED, 8)
    ki = S.at_kw(60, "同构", 0.4)
    T(d, "同构", (100, 520), 110, SERIFB, INKC, "lm", al * ki)
    note(d, "数学上的说法", (360, 510), 38, PENCIL, "la", al * ki)
    kg = S.kk(60, "同构", 1.2)
    P1 = hgraph(d, 290, 780, al, kg, False, INKC, 5)
    P2 = hgraph(d, 760, 780, al, kg, True, BLUEINK, 45)
    k1 = S.kk(60, "一一对应", 0.9)
    for i, (p, q) in enumerate(zip(P1, P2)):
        kk = clamp(k1 * 5 - i)
        if kk > 0:
            n = 14
            for s in range(int(n * kk)):
                if s % 2 == 0:
                    a0 = (lerp(p[0], q[0], s / n), lerp(p[1], q[1], s / n) - 18 * math.sin(math.pi * s / n)); a1 = (lerp(p[0], q[0], (s + 1) / n), lerp(p[1], q[1], (s + 1) / n) - 18 * math.sin(math.pi * (s + 1) / n))
                    d.line([a0, a1], fill=col(RED, al * 0.8), width=3)
    note(d, "一一对应", (MID, 980), 52, RED, "ma", al * S.at_kw(60, "一一对应", 0.3))
    note(d, "结构不变", (MID, 1060), 52, RED, "ma", al * S.at_kw(60, "结构不变", 0.3))
    if off > 0:
        im = slip("人工神经网络：\n只借了神经元的一点灵感", 58, KAI, INKC, CARDW, 40, 30, 61, 0.5, lh=1.5)
        y = lerp(SY1 + 160, 1090, off); place(S.U, im, MID, y, -1.5)
        marker(S.U, MID - im.width / 2 + 40 + 58 * 7.2, y + 14, 240, 56, S.kk(61, "一点灵感", 0.5, 0.15), MARK, 120, 8)


# ------------------------------------------------------------------ 62–63 真脑 vs 冻住的参数
@functools.lru_cache(maxsize=2)
def matrix_card():
    w, h = 470, 560; rng = np.random.default_rng(63)
    im = paper(w, h, (232, 232, 226), 63, 0.5, None, 1.2).copy(); d = ImageDraw.Draw(im)
    d.text((30, 26), "大模型的参数", font=F(SERIFB, 40), fill=col(INKC, 235))
    d.line([(28, 84), (w - 28, 84)], fill=col(INKC, 150), width=2)
    for r in range(8):
        s = "  ".join(f"{rng.normal(0, 0.4):+.2f}" for _ in range(4))
        d.text((30, 108 + r * 48), s, font=F(COUR, 26), fill=col((50, 52, 60), 230))
    d.text((w - 30, h - 40), "数字为示意", font=F(MED, 30), fill=col((70, 66, 62), 235), anchor="rm")
    return im

@scene(62, 63, ink=PG)
def s_real(S):
    L, d = S.L, S.d
    page(S, (40, 262, 700, 1280), "ruled", PG, 62, 1.0, -0.8)
    T(d, "真脑", (90, 330), 84, SERIFB, INKC, "lm", 255 * S.on(62))
    hunder(d, 90, 260, 384, RED, 6, S.kk(62, "真脑", 0.4, 0.2), 255, 3)
    items = [("放电的时机", "放电的时机"), ("各种化学物质", "化学物质"), ("一边用，一边学", "一边用一边学"), ("连着一整个身体", "身体"), ("功率：约 20 瓦", "二十瓦")]
    for i, (s, kw) in enumerate(items):
        k = S.at_kw(62, kw, 0.35); y = 470 + i * 150
        d.ellipse([92, y - 8, 108, y + 8], fill=col(RED, 255 * k))
        note(d, s, (130, y), 54, INKC if i < 4 else RED, "lm", 255 * k)
        hunder(d, 130, 130 + 54 * len(s) * 0.92, y + 40, PENCIL, 3, S.kk(62, kw, 0.4, 0.1), 160, 20 + i)
    if S.u(63) > 0:
        a = S.on(63, 0.5)
        place(S.U, matrix_card(), 800, lerp(SY1 + 320, 800, a), 3.0)
        stampi(S.U, "冻住不动", (800, 880), S.kk(63, "冻住不动", 0.5), 78, BLUEINK, -10)
        place(S.U, slip("回答你的时候", 38, KAI, (44, 42, 48), CARDW, 22, 12, 64, 0.5), 820, 470, -2, S.at_kw(63, "回答你", 0.4))


# ------------------------------------------------------------------ 64–69 换芯片
def _brain_pts(n=150):
    rng = np.random.default_rng(64); out = []
    while len(out) < n:
        x, y = rng.uniform(-1, 1), rng.uniform(-1, 1)
        inside = (x / 0.98) ** 2 + ((y + 0.08) / 0.78) ** 2 < 1 and not (x > 0.25 and y > 0.42) and not (x < -0.55 and y > 0.5)
        inside = inside or ((x + 0.5) / 0.3) ** 2 + ((y - 0.62) / 0.2) ** 2 < 1
        if inside and all((x - a) ** 2 + (y - b) ** 2 > 0.012 for a, b in out): out.append((x, y))
    return out
BRAIN = _brain_pts()
BORD = list(np.random.default_rng(66).permutation(len(BRAIN)))
BEDGE = [(i, j) for i in range(len(BRAIN)) for j in range(i + 1, len(BRAIN)) if (BRAIN[i][0] - BRAIN[j][0]) ** 2 + (BRAIN[i][1] - BRAIN[j][1]) ** 2 < 0.035]

def dot_brain(d, cx, cy, sc, nrep, al=255, t=0.0, bg=PG, chipc=BLUEINK, dotc=INKC, linec=PENCIL):
    """点阵脑：圆点是神经元，方块是换上去的芯片。手画的不匀感来自每个点大小、位置的小抖动。"""
    rep = set(BORD[:nrep])
    P = [(cx + x * sc + 2.0 * math.sin(i * 7.1), cy + y * sc * 0.86 + 2.0 * math.cos(i * 5.3)) for i, (x, y) in enumerate(BRAIN)]
    for i, j in BEDGE: d.line([P[i], P[j]], fill=col(linec, al * 0.35), width=2)
    for i, (x, y) in enumerate(P):
        r = 9.5 + 1.2 * math.sin(i * 3.3)
        if i in rep:
            d.rectangle([x - r, y - r, x + r, y + r], fill=col(chipc, al)); d.line([x - r - 4, y, x + r + 4, y], fill=col(chipc, al), width=2); d.line([x, y - r - 4, x, y + r + 4], fill=col(chipc, al), width=2)
        else:
            d.ellipse([x - r, y - r, x + r, y + r], fill=col(bg, al), outline=col(dotc, al), width=3); d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=col(dotc, al))
    return P

@scene(64, 64)
def s_hard(S):
    c = chalk(S)
    T(c, "不过，这一派背后", (96, 600), 56, KAI, (200, 196, 184), "la", 255 * S.on(64))
    s = "有个很硬的道理"; k = S.at_kw(64, "很硬的道理", 0.4)
    T(c, s, (96, 760), 110, SERIFB, CHALK, "lm", 255 * k)
    w = tw(s, 110, SERIFB)
    stroke(c, [(96, 838), (96 + w / 2, 846), (96 + w, 834)], SUN, 9, S.kk(64, "很硬的道理", 0.5, 0.2), 255, 5, 3)
    T(c, "得替它说足", (96, 960), 60, KAI, (200, 196, 184), "la", 255 * S.at_kw(64, "说足", 0.35))

@scene(65, 69, ink=PG)
def s_chips(S):
    L, d = S.L, S.d
    page(S, (40, 262, 1040, 1280), "grid", PG, 65)
    a = S.on(65, 0.45)
    place(S.U, slip("查默斯", 76, SERIFB, INKC, CARDW, 34, 22, 65, 0.6), 230, lerp(SY0 - 100, 330, a), -2.5)
    place(S.U, slip("David Chalmers · 哲学家", 32, MED, (60, 56, 52), CARDW, 24, 14, 66, 0.5), 610, lerp(SY0 - 100, 345, a), 1.2, S.on(65, 0.4, 0.3))
    place(S.U, slip("一个思想实验", 40, KAI, RED, CARDW, 22, 12, 67, 0.5), 860, 440, 3, S.at_kw(65, "思想实验", 0.4) * (1 - (S.on(68) if S.u(68) > 0 else 0)))
    # 换了几个
    if S.u(66) < 0: n = 0
    elif S.u(67) < 0: n = 1 if S.t_kw(66, "换成") > 0.3 else 0
    elif S.u(68) < 0: n = 10 if S.t_kw(67, "换十个") > 0.1 else 1
    else: n = int(lerp(10, 75, ease(S.frac(68) / 0.85))) if S.u(69) < 0 else 75
    dot_brain(d, MID, 760, 400, n, 255 * S.on(65, 0.6, 0.3), S.t)
    if S.u(66) > 0:
        note(d, "神经元", (110, 1150), 36, INKC, "la", 255 * S.on(66)); d.ellipse([70, 1160, 96, 1186], outline=col(INKC, 255 * S.on(66)), width=3)
        k = S.at_kw(66, "芯片", 0.3)
        note(d, "功能完全一样的芯片", (110, 1200), 36, BLUEINK, "la", 255 * k); d.rectangle([72, 1212, 94, 1234], fill=col(BLUEINK, 255 * k))
        x = numzh(d, f"{n}", (740, 1230), 110, BLUEINK, 255 * S.on(66))
        note(d, "已换", (640, 1170), 40, INKC, "la", 255 * S.on(66)); note(d, "个", (x + 4, 1170), 40, INKC, "la", 255 * S.on(66))
    if S.u(67) > 0 and S.u(68) < 0:
        place(S.U, slip("你还是你", 50, KAI, BLUEINK, CARDW, 26, 14, 68, 0.5), 820, 560, 3, S.at_kw(67, "还是你", 0.35))
    if S.u(68) > 0:
        k = S.at_kw(68, "第几个", 0.4)
        place(S.U, slip("换到第几个，\n感觉会消失？", 60, KAI, RED, CARDW, 36, 24, 69, 0.5, lh=1.45), 700, lerp(SY1 + 150, 560, k), 2.5)
    if S.u(69) > 0:
        place(S.U, slip("很难说出是第几个", 50, KAI, RED, CARDW, 26, 14, 70, 0.5), 340, 1050, -2.5, S.on(69))
    label(S, "示意", 960, 1222, 1, a, 26)


# ------------------------------------------------------------------ 70–71 算什么 vs 拿什么算
@functools.lru_cache(maxsize=4)
def big_card(title, w=820, h=300, seed=70, tone=CARDW, size=110):
    im = paper(w, h, tone, seed, 0.7, None, 1.2).copy(); d = ImageDraw.Draw(im)
    d.text((44, h / 2), title, font=F(SERIFB, size), fill=col(INKC, 240), anchor="lm")
    return im

@scene(70, 71)
def s_func(S):
    c = chalk(S); d = S.d
    k1 = S.at_kw(70, "在算什么", 0.4); k2 = S.at_kw(70, "材料", 0.4)
    up = S.on(71, 0.5) if S.u(71) > 0 else 0
    y1 = lerp(560, 480, up); y2 = lerp(930, 800, up)
    T(c, "这个思想实验的意思是", (96, y1 - 230), 44, KAI, (200, 196, 184), "la", 255 * S.on(70) * (1 - up))
    place(S.L, big_card("在算什么"), 470 - 200 * (1 - k1), y1, -1.5, k1)
    place(S.L, big_card("拿什么材料来算", 820, 240, 71, (214, 208, 192), 84), 600 + 200 * (1 - k2), y2, 1.5, k2 * 0.8)
    stampi(S.U, "要紧", (800, y1 - 60), S.kk(70, "在算什么", 0.5, 0.25), 80, RED, 10)
    rtext(S.U, "倒在其次", (860, y2 + 150), 54, KAI, (200, 196, 184), 3, S.at_kw(70, "在其次", 0.35) * (1 - up))
    if up > 0:
        place(S.U, slip("主流的意识理论，大多默认这一点", 44, KAI, INKC, CARDW, 28, 16, 72, 0.5), 480, lerp(SY1 + 100, 1050, S.at_kw(71, "默认", 0.4)), -1.5)
        place(S.U, slip("可反对的人，也一直都有", 48, KAI, RED, CARDW, 28, 16, 73, 0.5), 640, lerp(SY1 + 100, 1180, S.at_kw(71, "反对", 0.4)), 1.5)


# ------------------------------------------------------------------ 72 塞尔：模拟的暴雨
_rr = np.random.default_rng(72)
RAIN = [(_rr.uniform(0, 1), _rr.uniform(0, 1), _rr.uniform(0.7, 1.3)) for _ in range(46)]

@scene(72, 72, ink=PG)
def s_rain(S):
    L, d = S.L, S.d
    page(S, (40, 262, 1040, 1280), "grid", PG, 72)
    a = S.on(72, 0.45)
    place(S.U, slip("塞尔", 84, SERIFB, INKC, CARDW, 36, 22, 74, 0.6), 200, lerp(SY0 - 100, 340, a), -2.5)
    place(S.U, slip("John Searle · 哲学家 · 1980", 32, MED, (60, 56, 52), CARDW, 24, 14, 75, 0.5), 590, lerp(SY0 - 100, 350, a), 1.2, S.on(72, 0.4, 0.3))
    k = S.kk(72, "模拟", 1.0)
    sx0, sy0, sx1, sy1 = 110, 520, 640, 940
    hscreen(d, (sx0, sy0, sx1, sy1), INKC, 7, k, 255, 3)
    if k > 0.5:
        al = 255 * clamp(k * 2 - 1)
        # 云
        cl = [(375 + 150 * math.cos(th) * (1 + 0.16 * abs(math.sin(3.5 * th))), 625 + 52 * math.sin(th) * (1 + 0.30 * abs(math.sin(3.5 * th)))) for th in np.linspace(0, 2 * math.pi, 60)]
        d.polygon(cl, fill=col((120, 124, 136), al * 0.5)); stroke(d, cl, INKC, 5, 1.0, al, 30, 1.2, 10)
        for i, (fx, fy, sp) in enumerate(RAIN):
            y = (fy + S.t * 0.9 * sp) % 1.0; x = sx0 + 50 + fx * (sx1 - sx0 - 100); yy = 680 + y * (sy1 - 700)
            d.line([(x, yy), (x - 8, yy + 26)], fill=col(BLUEINK, al * 0.9), width=4)
        note(d, "电脑里：模拟一场暴雨", (sx0, 1010), 42, BLUEINK, "la", al)
    kf = S.kk(72, "淋湿", 0.8)
    hfig(d, 850, 800, 2.2, INKC, 7, S.kk(72, "模拟", 1.0, 0.4), 255, 60)
    a2 = S.at_kw(72, "淋湿", 0.35)
    place(S.U, slip("谁也不会被淋湿", 54, KAI, RED, CARDW, 28, 16, 76, 0.5), 720, lerp(SY1 + 100, 1150, a2), -2)
    harrow(d, (840, 1090), (850, 940), RED, 5, kf, 255, 70, 20, 0.1)
    label(S, "示意", 960, 430, 1, a, 26)


# ------------------------------------------------------------------ 73 另一派：看物理结构
@scene(73, 73, ink=PG)
def s_iit(S):
    L, d = S.L, S.d
    page(S, (40, 262, 1040, 1280), None, PG, 73)
    place(S.U, slip("还有一派：整合信息理论", 44, KAI, RED, CARDW, 26, 14, 77, 0.5), 360, 310, -2, S.on(73))
    k = S.at_kw(73, "物理结构", 0.4)
    note(d, "意识，看的是", (100, 420), 54, INKC, "la", 255 * S.on(73, 0.4, 0.2))
    marker(S.L, 96, 520, 720, 100, S.kk(73, "物理结构", 0.6), MARK, 130, 9)
    T(d, "实打实的物理结构", (100, 570), 88, SERIFB, INKC, "lm", 255 * k)
    k2 = S.kk(73, "模拟得再像", 1.0)
    # 左：一块真的硬件（排线的方块）；右：屏幕里的模拟
    hrect(d, (130, 760, 430, 1000), INKC, 6, clamp(k * 1.2), 255, 3); hatch(d, (140, 770, 420, 990), INKC, 16, 3, clamp(k * 1.2 - 0.3), 200, 10)
    note(d, "东西本身", (280, 1030), 40, INKC, "ma", 255 * k)
    hscreen(d, (600, 760, 930, 990), INKC, 6, k2, 255, 20)
    if k2 > 0.6:
        hrect(d, (700, 820, 830, 930), BLUEINK, 4, 1.0, 255, 25); hatch(d, (706, 826, 824, 924), BLUEINK, 18, 2, 1.0, 180, 40)
    note(d, "普通电脑里的模拟", (765, 1060), 40, BLUEINK, "ma", 255 * clamp(k2 * 2))
    stampi(S.U, "不算", (790, 880), S.kk(73, "不算", 0.5), 96, RED, -12)
    note(d, "模拟得再像，也不算", (MID, 1160), 56, RED, "ma", 255 * S.at_kw(73, "不算", 0.35))
    label(S, "示意", 110, 1220, -1, k)


# ------------------------------------------------------------------ 74–75 推不出
@scene(74, 75, ink=PG)
def s_infer(S):
    L, d = S.L, S.d
    page(S, (40, 262, 1040, 1280), "ruled", PG, 74)
    note(d, "退一步说", (100, 310), 42, PENCIL, "la", 255 * S.on(74))
    k1 = S.at_kw(74, "人脑也是", 0.4)
    note(d, "就算：人脑也是一种计算", (100, 410), 62, INKC, "la", 255 * k1)
    harrow(d, (200, 510), (200, 620), INKC, 6, S.kk(74, "只能说明", 0.5), 255, 3, 22)
    note(d, "只能说明", (240, 540), 40, PENCIL, "la", 255 * S.at_kw(74, "只能说明", 0.3))
    k2 = S.at_kw(74, "可能算得出来", 0.4)
    note(d, "意识，可能算得出来", (100, 650), 66, BLUEINK, "la", 255 * k2)
    htick(d, (860, 690), 60, S.kk(74, "可能算得出来", 0.4, 0.2), BLUEINK, 8, 255, 5)
    if S.u(75) > 0:
        kk = S.kk(75, "推不出", 0.5)
        harrow(d, (200, 770), (200, 940), RED, 6, kk, 255, 7, 22)
        hcross(d, (200, 850), 70, S.kk(75, "推不出", 0.4, 0.3), RED, 9, 255, 9)
        stampi(S.U, "推不出", (480, 850), S.kk(75, "推不出", 0.5, 0.2), 84, RED, -6)
        k3 = S.at_kw(75, "眼前这个模型", 0.4)
        note(d, "眼前这个模型，", (100, 990), 62, INKC, "la", 255 * k3)
        note(d, "算的就是那一种", (100, 1090), 70, INKC, "la", 255 * S.at_kw(75, "那一种", 0.4))
        hunder(d, 100, 600, 1180, RED, 6, S.kk(75, "那一种", 0.4, 0.2), 255, 11, True)


# ------------------------------------------------------------------ 76 两边都在打比方
@scene(76, 76)
def s_both(S):
    c = chalk(S)
    camp_notes(S, S.on(76, 0.4), S.on(76, 0.4, 0.2), S.kk(76, "统计模型", 0.5, 0.5), S.kk(76, "打比方", 0.5), 480, 800, 1.0)
    s = "两边，都在打比方"; k = S.at_kw(76, "打比方", 0.4)
    T(c, s, (MID, 1170), 84, SERIFB, CHALK, "mm", 255 * k)
    w = tw(s, 84, SERIFB)
    stroke(c, [(MID - w / 2, 1228), (MID, 1236), (MID + w / 2, 1226)], SUN, 8, S.kk(76, "打比方", 0.5, 0.2), 255, 5, 3)
