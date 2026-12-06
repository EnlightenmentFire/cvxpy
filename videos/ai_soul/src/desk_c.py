# -*- coding: utf-8 -*-
"""第三幕（人自己）、第四幕（打开看）、落点。"""
import math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from render import scene
from style import *
from mat import *
from mat import _noise
from scenelib import IM, kb, put
from desk_a import label, chalk, neq, camp_notes, plate, pt, bed, MID
from desk_b import numzh, num_slip, dot_brain, PG

GREY = (200, 196, 184)
FULL = (40, 262, 1040, 1280)


def yline(c, s, x, y, size, k, seed=5, font=None):
    """粉笔大字底下划一道黄线"""
    w = tw(s, size, font or SERIFB)
    stroke(c, [(x, y), (x + w / 2, y + 7), (x + w, y - 3)], SUN, 8, k, 255, seed, 3)


# ================================================================== 第三幕
@scene(77, 78, ink=PG)
def s_compare(S):
    L, d = S.L, S.d
    page(S, FULL, "grid", PG, 77)
    k1 = S.kk(77, "那就去看看人的", 0.9)
    hfig(d, 270, 640, 2.4, INKC, 7, k1, 255, 3)
    note(d, "人的意识", (270, 800), 56, INKC, "ma", 255 * S.at_kw(77, "意识是怎么来的", 0.35))
    k2 = S.kk(77, "拿来一比", 0.8)
    hscreen(d, (640, 470, 940, 700), INKC, 7, k2, 255, 20)
    T(d, "AI", (790, 585), 110, ABRIL, INKC, "mm", 255 * clamp(k2 * 2 - 1))
    harrow(d, (420, 580), (610, 580), RED, 7, S.kk(77, "拿来一比", 0.5, 0.3), 255, 30, 26)
    harrow(d, (610, 630), (420, 630), RED, 7, S.kk(77, "拿来一比", 0.5, 0.5), 255, 34, 26)
    note(d, "拿来一比，不就行了？", (MID, 900), 62, RED, "ma", 255 * S.at_kw(77, "拿来一比", 0.35))
    if S.u(78) > 0:
        c = ImageDraw.Draw(S.U)
        k = S.kk(78, "人的意识", 0.6)
        hcircle(d, (270, 820), 170, 70, RED, 7, k, 255, 40, 30)
        for i, (x, y, s) in enumerate([(120, 440, 90), (420, 400, 70), (90, 620, 60)]):
            T(d, "？", (x, y), s, KAI, RED, "mm", 255 * clamp(k * 3 - i))
        a = S.at_kw(78, "还没吵完", 0.4)
        place(S.U, slip("麻烦在于：\n科学家自己，也还没吵完", 56, KAI, RED, CARDW, 36, 24, 78, 0.5, lh=1.45), MID, lerp(SY1 + 160, 1110, a), -1.5)


# ------------------------------------------------------------------ 79 两套理论
@functools.lru_cache(maxsize=4)
def theory_card(i, w=940, h=450):
    im = paper(w, h, CARDW, 79 + i, 0.7, None, 1.2).copy(); d = ImageDraw.Draw(im)
    d.text((36, 26), f"理论 {'一二'[i]}", font=F(KAI, 38), fill=col(RED, 235))
    d.line([(34, 86), (w - 34, 86)], fill=col(INKC, 140), width=2)
    d.text((36, 130), ["「全网广播」", "「拧成一股」"][i], font=F(SERIFB, 84), fill=col(INKC, 240))
    d.text((48, 260), ["意识 = 信息在大脑里", "意识，看信息"][i], font=F(KAI, 40), fill=col(PENCIL, 240))
    d.text((48, 322), ["传遍全网", "拧得有多紧"][i], font=F(KAI, 40), fill=col(PENCIL, 240))
    cx, cy = w - 210, h / 2 + 30
    if i == 0:       # 中心一点，往四周一圈点广播
        for j in range(10):
            a = 2 * math.pi * j / 10 + 0.2; p = (cx + 150 * math.cos(a), cy + 130 * math.sin(a))
            stroke(d, [(cx, cy), p], INKC, 3, 1.0, 200, 20 + j, 1.5)
            d.ellipse([p[0] - 13, p[1] - 13, p[0] + 13, p[1] + 13], fill=col(CARDW, 255)); hcircle(d, p, 13, 13, INKC, 4, 1.0, 255, 40 + j, 20)
        d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=col(RED, 255))
        for r in (50, 86): hcircle(d, (cx, cy), r, r * 0.9, RED, 3, 1.0, 150, 60 + r, 10)
    else:            # 几股线拧在一起
        for j in range(4):
            pts = [(cx - 180 + 360 * u, cy + 70 * math.sin(u * 9 + j * 1.57) * (0.2 + 0.8 * abs(u - 0.5) * 2)) for u in np.linspace(0, 1, 40)]
            stroke(d, pts, [INKC, RED, BLUEINK, PENCIL][j], 5, 1.0, 235, 80 + j, 1.5, 9)
        hcircle(d, (cx, cy), 46, 40, RED, 4, 1.0, 220, 90, 20)
    return im

@scene(79, 79)
def s_theories(S):
    c = chalk(S)
    T(c, "最有名的两套理论", (96, 296), 46, KAI, GREY, "la", 255 * S.on(79))
    label(S, "图为示意", 890, 322, 1.5, S.on(79, 0.4, 0.4))
    a1 = S.at_kw(79, "一套说", 0.45); a2 = S.at_kw(79, "另一套说", 0.45)
    place(S.L, theory_card(0), MID - 200 * (1 - a1), 590, -1.2, a1)
    place(S.L, theory_card(1), MID + 200 * (1 - a2), 1050, 1.0, a2)


# ------------------------------------------------------------------ 80–81 《自然》那场实验
@scene(80, 81, ink=PG)
def s_cogitate(S):
    L, d = S.L, S.d
    a = S.on(80, 0.5)      # 论文首页一开口就到：原来等到说「《自然》」才出，前 1.3 秒画面是空的
    im = scan("nat_title", 980)
    place(S.L, im, MID, lerp(SY0 - 200, 410, a), -1.2)
    place(S.U, slip("《自然》· 2025", 40, KAI, RED, CARDW, 24, 14, 80, 0.5), 820, 300, 2.5, a)
    page(S, (60, 560, 1020, 1282), "ruled", PG, 81, S.at_kw(80, "两套理论的提出者", 0.4))
    steps = [("两套理论的提出者，坐到一起", "两套理论的提出者"), ("先把各自的预测写下来", "先把各自的预测"), ("公开登记", "公开登记"), ("再让中立的团队去测", "中立")]
    out = S.on(81, 0.4) if S.u(81) > 0 else 0
    for i, (s, kw) in enumerate(steps):
        k = S.at_kw(80, kw, 0.35); y = 640 + i * 96
        al = 255 * k * (1 - 0.0 * out)
        T(d, f"{i + 1}", (110, y), 54, ABRIL, RED, "lm", al)
        note(d, s, (170, y), 48, INKC, "lm", al)
        htick(d, (930, y), 40, S.kk(80, kw, 0.4, 0.5), BLUEINK, 6, al, 10 + i)
    if S.u(81) > 0:
        a1 = S.at_kw(81, "两百五十六", 0.4)
        place(S.U, num_slip("256 人", 150, RED, CARDW, 82), 300, lerp(SY1 + 200, 1130, a1), -2.5)
        for i, s in enumerate(["功能磁共振", "脑磁图", "颅内电极"]):
            k = eout((S.t_kw(81, "三种") - i * 0.2) / 0.35)
            place(S.U, slip(s, 44, KAI, INKC, (236, 230, 212), 26, 14, 83 + i, 0.5), 760 + (i - 1) * 24, 1030 + i * 84 + 30 * (1 - k), [-2, 1.5, -1][i], k)


# ------------------------------------------------------------------ 82–83 账还对不上
@functools.lru_cache(maxsize=4)
def res_card(i, lv=3, w=460, h=560):
    im = paper(w, h, CARDW, 86 + i, 0.7, None, 1.2).copy(); d = ImageDraw.Draw(im)
    d.text((30, 24), f"理论 {'一二'[i]}", font=F(KAI, 34), fill=col(RED, 235))
    d.text((26, 80), ["「全网广播」", "「拧成一股」"][i], font=F(SERIFB, 62), fill=col(INKC, 240))
    d.line([(28, 176), (w - 28, 176)], fill=col(INKC, 140), width=2)
    if lv >= 1: d.text((30, 220), "对了一部分", font=F(KAI, 46), fill=col(BLUEINK, 240))
    if lv >= 2: d.text((30, 350), "最核心的主张：", font=F(KAI, 40), fill=col(INKC, 240))
    if lv >= 3: d.text((30, 420), "很难解释", font=F(KAI, 58), fill=col(RED, 240))
    return im

@scene(82, 83, ink=CARDW)
def s_result(S):
    d = S.d; c = chalk(S)
    up = S.on(83, 0.5) if S.u(83) > 0 else 0
    T(c, "结果", (96, 300), 50, KAI, GREY, "la", 255 * S.on(82) * (1 - up))
    y = lerp(690, 600, up)
    for i in range(2):
        a = S.at_kw(82, "两套理论", 0.45, 0.1 - i * 0.15); cx = 285 + i * 510
        lv = (S.t_kw(82, "对了一部分") > 0) + (S.t_kw(82, "核心的主张") > 0) + (S.t_kw(82, "很难解释") > 0) if S.u(83) < 0 else 3
        place(S.L, res_card(i, int(lv)), cx, y + 60 * (1 - a), [-1.5, 1.2][i], a * (1 - 0.35 * up))
        x0, y0 = cx - 230, y - 280
        htick(d, (cx + 150, y - 40), 50, S.kk(82, "对了一部分", 0.4, 0.2 + i * 0.15), BLUEINK, 7, 255 * (1 - 0.35 * up), 5 + i)
        hunder(d, x0 + 30, x0 + 270, y + 220, RED, 6, S.kk(82, "很难解释", 0.4, 0.2 + i * 0.15), 255 * (1 - 0.35 * up), 9 + i, True)
    if up > 0:
        s = "人的意识，账还对不上"; k = S.at_kw(83, "账还对不上", 0.4)
        T(c, s, (MID, 1100), 84, SERIFB, CHALK, "mm", 255 * S.on(83))
        w = tw(s, 84, SERIFB); yline(c, s, MID - w / 2, 1160, 84, S.kk(83, "账还对不上", 0.5, 0.15))


# ------------------------------------------------------------------ 84–85 人对自己的了解
@scene(84, 85)
def s_self(S):
    c = chalk(S)
    T(c, "再说", (96, 560), 56, KAI, GREY, "la", 255 * S.on(84))
    s = "人对自己的了解"
    T(c, s, (96, 720), 110, SERIFB, CHALK, "lm", 255 * S.on(84, 0.4, 0.2))
    yline(c, s, 96, 800, 110, S.kk(84, "了解", 0.5, 0.5))
    if S.u(85) > 0:
        a = S.at_kw(85, "隆德大学", 0.45)
        place(S.U, slip("2005 · 瑞典隆德大学", 56, KAI, INKC, CARDW, 34, 22, 85, 0.5), 420, lerp(SY1 + 100, 1010, a), -2)
        place(S.U, slip("发表在《科学》", 38, KAI, RED, CARDW, 24, 14, 86, 0.5), 740, lerp(SY1 + 100, 1130, a), 2, S.on(85, 0.4, 0.8))


# ------------------------------------------------------------------ 86–90 选择盲视
PW, PH = 400, 520
@functools.lru_cache(maxsize=4)
def face_card(kind):
    """手画的肖像卡（不是照片）：纸卡上一张铅笔速写。kind 0 长发，1 盘发。"""
    im = paper(PW, PH, CARDW, 90 + kind, 0.7, None, 1.2).copy(); d = ImageDraw.Draw(im)
    d.rectangle([26, 26, PW - 26, PH - 86], fill=col((222, 212, 190), 255))
    hrect(d, (26, 26, PW - 26, PH - 86), INKC, 3, 1.0, 180, 3, 1.2)
    cx, cy = PW / 2, 215; c = (40, 38, 42)
    # 肩、脖子
    stroke(d, [(cx - 150, PH - 90), (cx - 120, 370), (cx - 40, 335), (cx - 30, 300)], c, 5, 1.0, 255, 10, 2.0, 10)
    stroke(d, [(cx + 150, PH - 90), (cx + 120, 370), (cx + 40, 335), (cx + 30, 300)], c, 5, 1.0, 255, 11, 2.0, 10)
    # 脸
    face = [(cx + 78 * math.cos(a) * (1 - 0.12 * max(0, math.sin(a))), cy + 100 * math.sin(a)) for a in np.linspace(-math.pi, math.pi, 40)]
    d.polygon(face, fill=col((236, 228, 208), 255)); stroke(d, face, c, 5, 1.0, 255, 12, 1.4, 9)
    if kind == 0:   # 长发披肩
        for s in (-1, 1):
            stroke(d, [(cx, cy - 104), (cx + s * 60, cy - 100), (cx + s * 96, cy - 30), (cx + s * 104, cy + 80), (cx + s * 92, cy + 150)], c, 6, 1.0, 255, 20 + s, 2.5, 9)
            hatch(d, (min(cx + s * 80, cx + s * 110), cy - 20, max(cx + s * 80, cx + s * 110), cy + 140), c, 9, 2, 1.0, 200, 30 + s, s > 0)
        stroke(d, [(cx - 66, cy - 60), (cx - 20, cy - 86), (cx + 30, cy - 70), (cx + 70, cy - 50)], c, 5, 1.0, 255, 25, 2.0, 9)
    else:           # 盘发
        hcircle(d, (cx + 6, cy - 128), 44, 34, c, 6, 1.0, 255, 26, 30)
        hatch(d, (cx - 30, cy - 154, cx + 44, cy - 104), c, 8, 2, 1.0, 210, 27)
        stroke(d, [(cx - 80, cy - 20), (cx - 70, cy - 80), (cx, cy - 106), (cx + 70, cy - 80), (cx + 80, cy - 20)], c, 6, 1.0, 255, 28, 2.0, 9)
        stroke(d, [(cx - 70, cy - 50), (cx - 10, cy - 66), (cx + 40, cy - 80)], c, 4, 1.0, 230, 29, 2.0, 9)
    # 五官：两道眉眼、鼻、嘴
    for s in (-1, 1):
        stroke(d, [(cx + s * 48, cy - 22), (cx + s * 30, cy - 30), (cx + s * 14, cy - 22)], c, 4, 1.0, 255, 40 + s, 1.0, 6)
        d.ellipse([cx + s * 30 - 6, cy - 8, cx + s * 30 + 6, cy + 5], fill=col(c, 255))
    stroke(d, [(cx + 2, cy + 2), (cx - 6, cy + 36), (cx + 8, cy + 40)], c, 3, 1.0, 230, 50, 0.8, 6)
    if kind == 0: stroke(d, [(cx - 24, cy + 62), (cx, cy + 70), (cx + 24, cy + 62)], c, 4, 1.0, 255, 51, 0.8, 6)
    else: stroke(d, [(cx - 20, cy + 60), (cx, cy + 67), (cx + 22, cy + 58)], c, 4, 1.0, 255, 52, 0.8, 6)
    d.text((PW / 2, PH - 44), "甲乙"[kind], font=F(KAI, 44), fill=col(INKC, 235), anchor="mm")
    return im

@functools.lru_cache(maxsize=2)
def card_back():
    im = paper(PW, PH, KRAFT, 95, 1.0, None, 1.2).copy(); d = ImageDraw.Draw(im)
    hrect(d, (30, 30, PW - 30, PH - 30), (120, 96, 60), 4, 1.0, 200, 3)
    hatch(d, (44, 44, PW - 44, PH - 44), (120, 96, 60), 26, 2, 1.0, 110, 9)
    return im

def flip(L, front, back, cx, cy, ang, k, a=1.0, sc=1.0, key=None):
    """卡片翻面：k 0→1，中间最窄"""
    im = front if k < 0.5 else back; w = abs(math.cos(math.pi * k))
    if sc != 1.0 or w < 0.995:
        im = im.resize((max(4, int(im.width * sc * max(0.04, w))), int(im.height * sc)), Image.BILINEAR)
        place(L, im, cx, cy, ang, a, key=(key, round(k, 3), round(sc, 3)))
    else: place(L, im, cx, cy, ang, a)

@scene(86, 90, ink=CARDW)
def s_choice(S):
    d = S.d; c = chalk(S)
    A, B, BK = face_card(0), face_card(1), card_back()
    label(S, "情景重演 · 人脸为手绘，不是照片", 756, 286, 1, S.on(86, 0.4, 0.5), 26)
    if S.u(88) < 0:
        if S.u(87) < 0:        # 86：两张，你指了一张
            a = S.on(86, 0.45)
            place(S.L, A, 290 - 200 * (1 - a), 700, -3, a); place(S.L, B, 790 + 200 * (1 - a), 700, 2.5, a)
            T(c, "哪张更好看？", (96, 330), 60, KAI, CHALK, "la", 255 * S.at_kw(86, "更好看", 0.35))
            k = S.kk(86, "你指了一张", 0.6)
            hcircle(ImageDraw.Draw(S.U), (290, 700), 222, 286, RED, 8, k, 255, 5, 25)
            place(S.U, slip("你选的", 50, KAI, RED, CARDW, 26, 14, 87, 0.5), 300, 1060, -3, S.at_kw(86, "你指了一张", 0.35, -0.3))
        else:                  # 87：翻面、调包、递回来
            kf = clamp(S.t_kw(87, "魔术手法") / 0.6)             # 两张扣过去
            ks = ease(clamp((S.t_kw(87, "魔术手法") - 0.7) / 0.7))  # 换位置
            kg = clamp(S.t_kw(87, "递给你") / 0.7) if S.t_kw(87, "递给你") > 0 else 0   # 翻回来，递到面前的是乙
            xa = lerp(290, 790, ks); xb = lerp(790, 290, ks)
            if kg <= 0:
                flip(S.L, A, BK, xa, 700 - 60 * math.sin(math.pi * ks), -3, kf * 0.5 * 2 if kf < 1 else 1, key="fa")
                flip(S.L, B, BK, xb, 700 + 60 * math.sin(math.pi * ks), 2.5, kf if kf < 1 else 1, key="fb")
            else:
                g = ease(kg)
                place(S.L, BK, lerp(790, 900, g), lerp(700, 560, g), lerp(-3, 8, g), 1 - 0.6 * g)
                flip(S.L, BK, B, lerp(290, MID - 60, g), lerp(700, 730, g), lerp(2.5, -2, g), kg, 1.0, lerp(1.0, 1.18, g), key="fg")
            T(c, "魔术手法", (96, 330), 60, KAI, CHALK, "la", 255 * S.at_kw(87, "魔术手法", 0.35))
            a = S.at_kw(87, "为什么选她", 0.4)
            place(S.U, slip("“你为什么选她？”", 60, KAI, RED, CARDW, 34, 20, 88, 0.5), 600, lerp(SY1 + 100, 1150, a), 2)
            place(S.U, slip("这张，是你没选的", 38, KAI, INKC, (236, 230, 212), 22, 12, 89, 0.5), 800, 420, 3, S.at_kw(87, "为什么选她", 0.4, -0.4))
    else:                      # 88–90：多少人发现了
        m = S.on(88, 0.5)
        place(S.L, B, lerp(MID - 60, 250, m), lerp(730, 640, m), -2, 1.0, key=None) if m >= 1 else flip(S.L, B, B, lerp(MID - 60, 250, m), lerp(730, 640, m), -2, 0.0, 1.0, lerp(1.18, 1.0, m), key="fm")
        # 15 个小人，2 个当场发现（约 13%）
        for i in range(15):
            x = 560 + (i % 5) * 96; y = 470 + (i // 5) * 150; k = clamp(S.u(88) * 5 - i * 0.2)
            red = i in (3, 11) and S.t_kw(88, "一成多") > 0.2
            hfig(d, x, y, 0.72, (226, 70, 56) if red else (176, 172, 162), 5, k, 255, 100 + i, (226, 70, 56) if red else None)
        a = S.at_kw(88, "一成多", 0.35)
        x = numzh(d, "约 13%", (580, 1010), 110, (226, 70, 56), 255 * a)
        note(d, "当场发现被换了", (586, 1030), 42, (226, 70, 56), "la", 255 * S.at_kw(88, "当场发现", 0.3))
        note(d, "共 120 人 · 据论文数据", (586, 1090), 30, GREY, "la", 255 * a)
        if S.u(89) > 0:
            a9 = S.at_kw(89, "一套理由", 0.4)
            place(S.U, slip("“她笑起来很好看。”", 46, KAI, INKC, CARDW, 28, 18, 91, 0.5), 290, lerp(SY1 + 100, 1000, a9), -2.5)
            label(S, "理由为示意", 400, lerp(SY1 + 100, 1000, a9) + 68, -2.5, a9, 24)
            rtext(S.U, "根本没选的那张", (250, 340), 40, KAI, GREY, -3, S.at_kw(89, "根本没选", 0.35))
        if S.u(90) > 0:
            a0 = S.at_kw(90, "编出理由", 0.4)
            im = slip("编出理由，自己还信", 64, KAI, INKC, CARDW, 36, 22, 92, 0.5)
            place(S.U, im, MID, lerp(SY1 + 100, 1200, a0), 1.2)
            marker(S.U, MID - im.width / 2 + 36 + 64 * 5, 1200 - 20, 64 * 4 + 8, 56, S.kk(90, "自己还信", 0.5, 0.15), MARK, 120, 7)


# ------------------------------------------------------------------ 91 AI 也一样
@scene(91, 91)
def s_aitoo(S):
    c = chalk(S)
    x = 96
    T(c, "AI", (x, 760), 220, ABRIL, CHALK, "ls", 255 * S.on(91))
    T(c, "也一样", (x + tw("AI", 220, ABRIL) + 30, 752), 130, SERIFB, CHALK, "ls", 255 * S.on(91, 0.4, 0.25))
    stroke(c, [(x, 800), (x + 330, 808), (x + 700, 796)], SUN, 9, clamp((S.u(91) - 0.5) / 0.5), 255, 5, 3)


# ------------------------------------------------------------------ 92–94 塞提示
@scene(92, 94, ink=PG)
def s_hint(S):
    L, d = S.L, S.d
    page(S, FULL, "grid", PG, 92)
    p93 = S.on(93, 0.45) if S.u(93) > 0 else 0
    if p93 < 1:
        al = 255 * (1 - p93)
        label(S, "流程为示意", 880, 330, 1.5, S.on(92, 0.4, 0.5) * (1 - p93))
        # 推理模型：一个手画的方盒
        kb_ = S.kk(92, "推理模型", 0.8)
        hrect(d, (360, 520, 720, 800), INKC, 7, kb_, al, 3); hatch(d, (372, 532, 708, 788), PENCIL, 30, 2, clamp(kb_ * 2 - 1), al * 0.35, 9)
        note(d, "推理模型", (MID, 640), 60, INKC, "ma", al * clamp(kb_ * 2 - 0.6))
        # 塞进去的提示条
        ks = ease(clamp(S.t_kw(92, "答案提示") / 0.8)) if S.t_kw(92, "答案提示") > 0 else 0
        if ks > 0:
            place(S.U, slip("提示：答案是 A", 40, KAI, RED, (240, 226, 196), 24, 14, 93, 0.6), lerp(150, 330, ks), lerp(380, 560, ks), lerp(-14, -6, ks), (1 - p93) * (1 - 0.0))
            note(d, "偷偷塞进去", (110, 330), 40, RED, "la", al * clamp(ks * 2))
        ko = S.kk(92, "它用了提示", 0.6)
        harrow(d, (540, 810), (540, 900), INKC, 6, ko, al, 12, 22)
        if ko > 0:
            out = S.at_kw(92, "它用了提示", 0.4)
            hrect(d, (150, 900, 930, 1150), INKC, 5, ko, al, 14)
            note(d, "写出来的思考过程", (180, 915), 36, PENCIL, "la", al * out)
            for i in range(3):
                kk = S.kk(92, "思考过程", 0.5, i * 0.25)
                stroke(d, [(180, 990 + i * 44), (400, 986 + i * 44), (620 - i * 60, 992 + i * 44)], PENCIL, 4, kk, al * 0.8, 20 + i, 3.0)
            note(d, "答案：A", (700, 1030), 60, INKC, "la", al * out)
            hcircle(d, (800, 1066), 130, 56, RED, 5, S.kk(92, "它用了提示", 0.5, 0.4), al, 30, 20)
            note(d, "用了提示", (740, 915), 38, RED, "la", al * S.at_kw(92, "它用了提示", 0.3, -0.5))
        k2 = S.at_kw(92, "不提这件事", 0.4)
        place(S.U, slip("大多数时候：不提这件事", 50, KAI, RED, CARDW, 28, 16, 94, 0.5), 420, lerp(SY1 + 100, 1218, k2), -1.5, 1 - p93)
    if p93 > 0:
        al = 255 * p93
        im = scan("ti_reason", 900); place(S.L, im, MID, 380, -1.0, p93)
        label(S, "Anthropic，2025", 860, 300, 2, p93, 26)
        note(d, "思考过程里，提到那条提示的时候", (110, 500), 42, INKC, "la", al)
        rows = [("Claude 3.7 Sonnet", 25, "四分之一", "25%"), ("DeepSeek R1", 39, "四成", "39%")]
        for i, (nm, v, kw, s) in enumerate(rows):
            y = 620 + i * 230; k = S.kk(93, kw, 0.8)
            T(d, nm, (110, y), 44, OLDB, INKC, "la", al)
            hrect(d, (110, y + 70, 910, y + 150), PENCIL, 4, 1.0, al * 0.7, 40 + i)
            hatch(d, (114, y + 74, 110 + 800 * v / 100 * k, y + 146), RED if i == 0 else BLUEINK, 11, 4, 1.0, al, 50 + i * 80)
            numzh(d, s, (110 + 800 * v / 100 + 24, y + 150), 80, RED if i == 0 else BLUEINK, al * clamp(k * 2 - 1))
        label(S, "据论文数据重绘", 880, 524, 1, p93, 26)
        if S.u(94) > 0:
            a = S.on(94, 0.45)
            im2 = slip("嘴上说的理由\n      真正的原因", 62, KAI, INKC, CARDW, 40, 26, 96, 0.5, lh=1.6)
            y = lerp(SY1 + 200, 1120, a); place(S.U, im2, 400, y, -1.5)
            neq(ImageDraw.Draw(S.U), (400 - im2.width / 2 + 100, y + 44), 30, RED, S.kk(94, "不一定", 0.5), 255, 60, 7)
            place(S.U, slip("人和 AI，都这样", 44, KAI, RED, CARDW, 26, 14, 97, 0.5), 820, y + 80, 3, S.at_kw(94, "都这样", 0.4))


# ------------------------------------------------------------------ 95–96 训练出来的话
SAY = ["我有感受。", "我没有感受。", "我很高兴。", "我只是程序。", "我有感受。", "我没有感受。"]
@functools.lru_cache(maxsize=16)
def printout(n):
    w, h = 560, 700
    im = paper(w, h, (240, 238, 228), 95, 0.5, None, 1.0).copy(); d = ImageDraw.Draw(im)
    for y in range(26, h, 44): d.ellipse([14, y, 28, y + 14], fill=col(DESK, 200)); d.ellipse([w - 28, y, w - 14, y + 14], fill=col(DESK, 200))
    d.text((60, 30), "模型怎么谈论自己", font=F(MED, 30), fill=col(PENCIL, 220))
    d.line([(60, 80), (w - 60, 80)], fill=col(INKC, 120), width=2)
    for i, s in enumerate(SAY[:n]):
        d.text((64, 108 + i * 94), "> " + s, font=F(SERIF, 52), fill=col(INKC if i % 2 == 0 else (90, 86, 90), 240))
    return im

@scene(95, 96)
def s_trained(S):
    c = chalk(S); d = S.d
    n = int(clamp(S.u(95) / 3.0) * len(SAY)) + 1 if S.u(96) < 0 else len(SAY)
    place(S.L, printout(min(len(SAY), n)), 360, 720, -2.0, S.on(95, 0.4))
    T(c, "AI 还多一层", (700, 420), 50, KAI, GREY, "la", 255 * S.on(95))
    a = S.at_kw(95, "训练出来的", 0.4)
    harrow(c, (860, 660), (660, 720), CHALK, 6, S.kk(95, "训练出来的", 0.5), 255, 5, 24, 0.15)
    T(c, "怎么说", (720, 520), 64, SERIFB, CHALK, "la", 255 * S.at_kw(95, "怎么谈论自己", 0.35))
    rtext(S.U, "本身就是", (840, 790), 48, KAI, GREY, 0, a)
    rtext(S.U, "训练出来的", (850, 870), 64, KAI, CHALK, 0, a)
    stroke(c, [(700, 920), (850, 928), (1000, 916)], SUN, 7, S.kk(95, "训练出来的", 0.5, 0.2), 255, 7, 2.5)
    if S.u(96) > 0:
        stampi(S.U, "不能当证据", (360, 760), S.kk(96, "当证据", 0.5), 84, RED, -10)
        place(S.U, slip("研究模型福利的人，自己都这么说", 38, KAI, INKC, CARDW, 24, 14, 98, 0.5), 620, lerp(SY1 + 100, 1168, S.at_kw(96, "模型福利", 0.4)), 1.5)
        label(S, "模型福利：研究 AI 本身会不会有好受、难受", 560, 1236, 0, S.at_kw(96, "模型福利", 0.4, -0.4), 26)
    k2 = S.at_kw(95, "最硬的道理", 0.4) * (1 - (S.on(96, 0.3) if S.u(96) > 0 else 0))      # 第一派最站得住的道理，就在这一条上
    place(S.U, slip("「统计模型」那一派\n最硬的道理", 40, KAI, RED, CARDW, 26, 16, 95, 0.5, lh=1.4, align="c"), 846, 1004 + 30 * (1 - k2), -1.5, k2)      # 两行，放在右栏：不压打印纸的末行，不顶右边
    label(S, "这几句为示意", 190, 1066, -1.5, S.on(95, 0.4, 1.0))
    label(S, "出处：IEEE Spectrum", 870, 1100, 1.0, S.on(95, 0.4, 0.6))      # 出处标在话旁边，不挂在那张示意的打印纸上


# ------------------------------------------------------------------ 97–98 我们凭什么认定别人有意识
@scene(97, 98, ink=PG)
def s_other(S):
    L, d = S.L, S.d; c = chalk(S)
    p = S.on(98, 0.5) if S.u(98) > 0 else 0
    if p < 1:
        T(c, "凭什么认定", (96, 600), 70, KAI, GREY, "la", 255 * S.on(97) * (1 - p))
        s = "身边的人有意识？"
        T(c, s, (96, 780), 110, SERIFB, CHALK, "lm", 255 * S.at_kw(97, "身边的人", 0.4) * (1 - p))
        yline(c, s, 96, 860, 110, S.kk(97, "身边的人", 0.5, 0.3) * (1 if p == 0 else 0))
    if p > 0:
        al = 255 * p
        label(S, "示意", 110, 1222, -1, p)
        page(S, FULL, "grid", PG, 98, p)
        hfig(d, 190, 560, 1.7, INKC, 7, 1.0, al, 3); note(d, "我", (190, 680), 64, INKC, "ma", al)
        hfig(d, 890, 560, 1.7, INKC, 7, S.kk(98, "他跟我", 0.7), al, 13); note(d, "他", (890, 680), 64, INKC, "ma", al * S.at_kw(98, "他跟我", 0.3))
        for i, (s, kw) in enumerate([("一样的身体", "一样的身体"), ("一样的脑子", "一样的脑子"), ("一样会哭会笑", "会哭会笑")]):
            k = S.at_kw(98, kw, 0.3); y = 420 + i * 86
            note(d, s, (MID - 30, y), 44, INKC, "ma", al * k)
            htick(d, (MID + 140, y + 26), 40, S.kk(98, kw, 0.4, 0.15), BLUEINK, 6, al, 20 + i)
        k4 = S.kk(98, "那他里面", 0.6)
        harrow(d, (MID, 800), (MID, 900), RED, 7, k4, al, 30, 26)
        note(d, "他里面，应该也有", (MID, 930), 56, INKC, "ma", al * S.at_kw(98, "那他里面", 0.35))
        note(d, "跟我差不多的感觉", (MID, 1020), 64, RED, "ma", al * S.at_kw(98, "差不多的感觉", 0.35))
        hcircle(d, (890, 506), 46, 44, RED, 5, S.kk(98, "差不多的感觉", 0.6), al, 40, 30)
        stampi(S.U, "也是比方", (800, 1180), S.kk(98, "差不多的感觉", 0.5, 0.5), 76, RED, -8)
        place(S.U, slip("说穿了", 40, KAI, RED, CARDW, 22, 12, 99, 0.5), 180, 310, -3, S.on(98))


# ------------------------------------------------------------------ 99–101 尺子失灵
@scene(99, 101, ink=PG)
def s_ruler(S):
    L, d = S.L, S.d
    page(S, FULL, "grid", PG, 99)
    hfig(d, 230, 480, 1.8, INKC, 7, 1.0, 255, 3); note(d, "人", (230, 580), 56, INKC, "ma", 255)
    label(S, "示意", MID, 318, 1.2, S.on(99, 0.4, 0.3))
    k = S.kk(99, "到了 AI 这里", 0.7)
    hscreen(d, (700, 340, 960, 540), INKC, 7, k, 255, 20); T(d, "AI", (830, 440), 90, ABRIL, INKC, "mm", 255 * clamp(k * 2 - 1))
    rows = [("会说会笑", "会说会笑", True), ("身体", "身体", False), ("脑子", "脑子", False), ("来历", "来历", False)]
    for i, (s, kw, ok) in enumerate(rows):
        a = S.at_kw(99, kw, 0.3); y = 660 + i * 76; kk = S.kk(99, kw, 0.4, 0.15)
        note(d, s, (MID, y), 46, INKC, "ma", 255 * a)
        stroke(d, [(330, y + 30), (430, y + 28)], PENCIL, 3, a, 160, 30 + i, 1.5); stroke(d, [(650, y + 30), (750, y + 28)], PENCIL, 3, a, 160, 40 + i, 1.5)
        if ok: htick(d, (790, y + 26), 44, kk, BLUEINK, 7, 255, 50 + i)
        else: hcross(d, (800, y + 28), 44, kk, RED, 7, 255, 60 + i)
    note(d, "全都不一样", (1000, 950), 46, RED, "ra", 255 * S.at_kw(99, "全都不一样", 0.3))
    if S.u(100) > 0:
        # 一把手画的尺子，在中间断开
        br = ease(S.kk(100, "失灵", 0.5)); y = 1160
        for s, (xa, xb) in zip((-1, 1), ((120, 520), (560, 960))):
            off = s * 16 * br; dy = s * 12 * br
            k0 = S.kk(100, "尺子", 0.7)
            hrect(d, (xa + off, y + dy, xb + off, y + 70 + dy), INKC, 6, k0, 255, 70 + s)
            if k0 >= 1:
                for j in range(9):
                    x = xa + off + 20 + j * (xb - xa - 40) / 8
                    stroke(d, [(x, y + dy + 4), (x, y + dy + (34 if j % 2 == 0 else 20))], INKC, 4, 1.0, 255, 80 + j + s * 10, 0.6, 8)
        if br > 0: stroke(d, [(530, 1130), (548, 1170), (532, 1200), (550, 1250)], RED, 6, br, 255, 99, 3, 8)
        place(S.U, slip("唯一的那把尺子，在这儿失灵了", 44, KAI, RED, CARDW, 26, 14, 100, 0.5), 430, 1068, -1.2, S.at_kw(100, "失灵", 0.4))
    if S.u(101) > 0:
        a = S.on(101, 0.45)
        place(S.U, slip("这个问题难，\n不是因为大家笨", 70, SERIFB, INKC, CARDW, 44, 56, 101, 0.6, minw=860, lh=1.45, align="c"), 572, lerp(SY1 + 260, 884, a), -1.0)      # 整张盖住下面三行，不留半个字


# ================================================================== 第四幕
_rn = np.random.default_rng(102)
NODES = [(_rn.uniform(0.08, 0.92), _rn.uniform(0.1, 0.9)) for _ in range(60)]
NODES = [p for i, p in enumerate(NODES) if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > 0.012 for q in NODES[:i])][:30]
NEDGE = [(i, j) for i in range(len(NODES)) for j in range(i + 1, len(NODES)) if (NODES[i][0] - NODES[j][0]) ** 2 + (NODES[i][1] - NODES[j][1]) ** 2 < 0.075]

def glow_net(S, box, a=1.0, hot=None, hotc=(255, 120, 70), act=1.0):
    """暗场里发光的一张网：模型里面在跑的东西（示意）"""
    G = S.glow(); g = ImageDraw.Draw(G); x0, y0, x1, y1 = box
    P = [(x0 + fx * (x1 - x0), y0 + fy * (y1 - y0)) for fx, fy in NODES]
    for n, (i, j) in enumerate(NEDGE):
        ph = 0.5 + 0.5 * math.sin(S.t * 2.0 + n * 1.7)
        g.line([P[i], P[j]], fill=col(CYAN, a * (40 + 90 * ph * act)), width=2)
    for i, (x, y) in enumerate(P):
        ph = 0.5 + 0.5 * math.sin(S.t * 2.6 + i * 2.3); r = 7 + 3 * ph
        g.ellipse([x - r, y - r, x + r, y + r], fill=col(GLOW if i % 4 else CYAN, a * (150 + 105 * ph * act)))
    if hot is not None:
        k, idx = hot; x, y = P[idx]; r = 18 + 4 * math.sin(S.t * 5)
        g.ellipse([x - r, y - r, x + r, y + r], fill=col(hotc, 255 * k))
        for j in [e[1] if e[0] == idx else e[0] for e in NEDGE if idx in e]:
            g.line([P[idx], P[j]], fill=col(hotc, 200 * k), width=4)
    return P

@scene(102, 102, dark=True, cam=0.05)
def s_open(S):
    c = chalk(S)
    s1 = "别听它说什么"
    k = S.at_kw(102, "别听它说什么", 0.4)
    T(c, "尺子失灵了，换个办法", (96, 310), 44, KAI, GREY, "la", 255 * S.on(102))
    T(c, s1, (96, 440), 96, SERIFB, CHALK, "lm", 255 * k * (1 - 0.45 * S.at_kw(102, "打开看", 0.4)))
    hstrike(c, 90, 96 + tw(s1, 96, SERIFB) + 6, 444, RED, 9, S.kk(102, "打开看", 0.4), 255, 3)
    ko = S.kk(102, "打开看", 1.0)
    if ko > 0:
        bx = (150, 640, 930, 1080)
        hrect(c, bx, CHALK, 6, clamp(ko * 2), 255, 5)
        lid = ease(clamp(ko * 2 - 0.6))
        stroke(c, [(150, 640), (150 + 780 * math.cos(math.radians(38 * lid)), 640 - 780 * math.sin(math.radians(38 * lid)) * 0.35)], CHALK, 6, clamp(ko * 2), 255, 9, 2)
        glow_net(S, (190, 680, 890, 1040), clamp(ko * 2 - 0.8))
    s2 = "打开看，它里面怎么跑"
    T(c, s2, (MID, 1190), 80, SERIFB, CHALK, "mm", 255 * S.at_kw(102, "打开看", 0.4))
    w = tw(s2, 80, SERIFB); yline(c, s2, MID - w / 2, 1246, 80, S.kk(102, "打开看", 0.5, 0.3))


# ------------------------------------------------------------------ 103–105 十九位学者的清单
CHK = [[1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1], [0, 1, 0], [1, 0, 0]]
@scene(103, 105, ink=PG)
def s_butlin(S):
    L, d = S.L, S.d
    im = scan("scr_butlin", 1000)
    p4 = S.on(104, 0.5) if S.u(104) > 0 else 0
    place(S.L, im, MID, 250 + im.height / 2 - 150 * p4, -0.8)
    place(S.U, slip("2023 · 19 位学者", 48, KAI, RED, CARDW, 28, 16, 103, 0.5), lerp(W + 260, 790, S.at_kw(103, "十九位", 0.4)), 800, 2.5, 1 - p4)      # 不压论文标题
    if p4 < 1:
        ks = [("哲学家", "哲学家", 250, 900, -2), ("神经科学家", "神经科学家", 560, 960, 1.5)]
        for s, kw, x, y, ang in ks:
            a = S.at_kw(103, kw, 0.4)
            place(S.U, slip(s, 50, KAI, INKC, (236, 230, 212), 28, 16, 104 + x, 0.5), x, lerp(SY1 + 80, y, a), ang, 1 - p4)
        a = S.at_kw(103, "本吉奥", 0.45)
        place(S.U, slip("本吉奥", 84, SERIFB, INKC, CARDW, 36, 22, 105, 0.6), 330, lerp(SY1 + 120, 1120, a), -2, 1 - p4)
        place(S.U, slip("Yoshua Bengio · 图灵奖得主", 34, MED, (60, 56, 52), CARDW, 24, 14, 106, 0.5), 720, lerp(SY1 + 120, 1150, a), 1.5, (1 - p4) * S.at_kw(103, "本吉奥", 0.4, -0.3))
    if p4 > 0:
        al = 255 * p4
        bx = (60, lerp(SY1 + 40, 520, p4), 1020, lerp(SY1 + 800, 1284, p4))
        page(S, tuple(int(v) for v in bx), "ruled", PG, 104)
        y0 = bx[1]
        note(d, "意识理论要求的条件", (110, y0 + 30), 44, INKC, "la", al)
        for j, s in enumerate(["甲", "乙", "丙"]): note(d, s, (680 + j * 110, y0 + 50), 38, INKC, "ma", al)
        note(d, "现有的 AI", (790, y0 + 14), 28, PENCIL, "ma", al)
        stroke(d, [(100, y0 + 104), (980, y0 + 100)], INKC, 4, 1.0, al, 3, 1.5)
        kr = S.kk(104, "一条一条", 2.4) if S.u(105) < 0 else 1
        for i, row in enumerate(CHK):
            y = y0 + 158 + i * 74
            note(d, f"条件 {'一二三四五六'[i]}", (116, y - 22), 38, INKC, "la", al)
            stroke(d, [(280, y + 4), (420, y), (560 - (i % 3) * 40, y + 6)], PENCIL, 4, 1.0, al * 0.6, 10 + i, 3.0)
            for j, v in enumerate(row):
                kk = clamp(kr * 6 - i - j * 0.2)
                if v: htick(d, (676 + j * 110, y), 34, kk, BLUEINK, 6, al, 30 + i * 3 + j)
                else: hcross(d, (680 + j * 110, y), 34, kk, RED, 6, al, 60 + i * 3 + j)
        label(S, "清单为示意", 180, 1222, -1, p4, 24)
        if S.u(105) > 0:
            stampi(S.U, "没有一个对得上", (640, 800), S.kk(105, "没有一个对得上", 0.5), 70, RED, -8)
            a = S.at_kw(105, "看不出有什么", 0.45)
            place(S.U, slip("要造一个对得上的：\n看不出绕不过去的技术障碍", 48, KAI, INKC, CARDW, 32, 22, 107, 0.5, lh=1.45), MID, lerp(SY1 + 160, 1120, a), 1.2)


# ------------------------------------------------------------------ 107–108 往模型里塞一个念头
@scene(107, 108, dark=True, cam=0.04)
def s_inject(S):
    c = chalk(S)
    a = S.at_kw(107, "Anthropic", 0.5)
    im = scan("ti_intro", 940); place(S.L, im, MID, lerp(SY0 - 160, 350, a), -1.0)
    label(S, "Anthropic，2025 年 10 月", 240, 462, -1, a, 26)
    kn = S.on(107, 0.8)
    kin = clamp(S.t_kw(107, "「塞」进一个念头") / 0.9) if S.t_kw(107, "「塞」进一个念头") > 0 else 0
    P = glow_net(S, (120, 540, 960, 960), kn, (clamp(kin * 2 - 1), 7) if kin > 0.5 else None)
    hrect(c, (90, 510, 990, 990), CHALK, 4, kn, 120, 5)
    if 0 < kin:
        x, y = P[7]; yy = lerp(430, y, ease(clamp(kin * 2)))
        if kin < 0.5:
            g = ImageDraw.Draw(S.glow()); g.ellipse([x - 16, yy - 16, x + 16, yy + 16], fill=col((255, 120, 70), 255))
        T(c, "塞进一个念头", (x + 34, y + 30), 42, KAI, (255, 150, 110), "la", 255 * clamp(kin * 3), 6, DESK)
    q = S.at_kw(107, "有没有注意到", 0.4)
    T(c, "问它：有没有注意到什么不对劲？", (96, 1040), 48, KAI, CHALK, "la", 255 * q * (1 - (S.on(108) if S.u(108) > 0 else 0)))
    if S.u(108) > 0:
        k = S.at_kw(108, "五次里有一次", 0.4)
        for i in range(5):
            x = 96 + i * 102; kk = clamp(S.t_kw(108, "五次里有一次") * 4 - i * 0.4)
            hrect(c, (x, 1030, x + 82, 1112), CHALK, 5, kk, 255, 20 + i)
            if i == 2 and kk >= 1:
                g = ImageDraw.Draw(S.glow()); g.rectangle([x + 8, 1038, x + 74, 1104], fill=col((255, 120, 70), 235))
        T(c, "约 5 次里 1 次", (640, 1040), 50, KAI, CHALK, "la", 255 * k)
        T(c, "能说出被塞进来的是什么", (96, 1146), 44, KAI, CHALK, "la", 255 * S.at_kw(108, "能说出", 0.35))
        T(c, "Claude Opus 4.1 · 约 20%", (96, 1212), 32, MED, GREY, "la", 255 * k)
    label(S, "示意", 960, 536, 1, kn, 24)


# ------------------------------------------------------------------ 109–110 情绪对应的活动
EMO = ["高兴", "害怕", "平静", "着急", "好奇", "难过", "得意", "委屈", "烦躁", "安心", "紧张", "惊讶", "期待", "失落"]
@scene(109, 110, dark=True, cam=0.04)
def s_emotion(S):
    c = chalk(S)
    a = S.on(109, 0.5)
    im = scan("ti_emotion", 940); place(S.L, im, MID, lerp(SY0 - 180, 360, a), 0.8)
    label(S, "Anthropic，2026 年 4 月 · Claude Sonnet 4.5", 680, 490, -1, a, 26)
    k = S.at_kw(109, "一百七十一种", 0.4)
    cx, cy = MID, 800
    g = ImageDraw.Draw(S.glow())
    for i, w in enumerate(EMO):
        ang = 2 * math.pi * i / len(EMO) + 0.3; rx, ry = 400 + 30 * math.sin(i * 2.1), 215 + 20 * math.cos(i * 1.7)
        x, y = cx + rx * math.cos(ang), cy + ry * math.sin(ang); kk = clamp(S.t_kw(109, "一百七十一种") * 3 - i * 0.12)
        ph = 0.5 + 0.5 * math.sin(S.t * 2.2 + i * 1.9)
        g.line([(cx + 150 * math.cos(ang), cy + 80 * math.sin(ang)), (x - 46 * math.cos(ang), y - 24 * math.sin(ang))], fill=col(CYAN, kk * (40 + 70 * ph)), width=2)
        T(c, w, (x, y), 38, KAI, CHALK, "mm", kk * (150 + 105 * ph))
    numzh(g, "171", (cx - 150, cy + 56), 170, GLOW, 255 * k)
    T(c, "种情绪对应的活动", (cx, cy + 96), 40, KAI, CHALK, "mm", 255 * S.at_kw(109, "情绪对应的活动", 0.35))
    label(S, "词为示意", 930, 1060, 1, k, 24)
    k2 = S.at_kw(109, "怎么干活", 0.4)
    T(c, "会实打实地改变它怎么干活", (MID, 1130), 52, KAI, CHALK, "mm", 255 * k2 * (1 - (S.on(110) if S.u(110) > 0 else 0)))
    if S.u(110) > 0:
        a0 = S.at_kw(110, "说明不了", 0.45)
        y = lerp(SY1 + 160, 1150, a0)
        place(S.U, slip("这说明不了它有没有感受。", 54, SERIFB, INKC, CARDW, 36, 26, 110, 0.6), MID - 20, y, -1.5)
        label(S, "研究者自己说", 830, y + 78, -1.5, a0, 28)


# ------------------------------------------------------------------ 111–112 一点点内省，离感受还远
@scene(111, 112, ink=PG)
def s_gap(S):
    L, d = S.L, S.d
    page(S, FULL, None, PG, 111)
    y = 820
    kl = S.kk(111, "能察觉", 1.0)
    stroke(d, [(110, y), (400, y + 6), (700, y - 4), (970, y + 2)], INKC, 6, kl, 255, 3, 3.0)
    for j in range(18):
        x = 110 + j * 50
        if x < 110 + 860 * kl: stroke(d, [(x, y - 12), (x, y + 12)], INKC, 3, 1.0, 200, 10 + j, 0.6, 8)
    a = S.at_kw(111, "一点点内省", 0.4)
    hrect(d, (110, y - 60, 190, y - 4), BLUEINK, 6, S.kk(111, "一点点内省", 0.5), 255, 30); hatch(d, (114, y - 56, 186, y - 8), BLUEINK, 10, 3, S.kk(111, "一点点内省", 0.5, 0.2), 255, 34)
    note(d, "一点点内省", (110, y - 150), 54, BLUEINK, "la", 255 * a)
    note(d, "内省：察觉自己里面的状态", (110, y + 40), 34, PENCIL, "la", 255 * a)
    note(d, "已经看到的", (110, 340), 44, INKC, "la", 255 * S.on(111))
    if S.u(112) > 0:
        k = S.kk(112, "有没有感受", 0.6)
        stroke(d, [(940, y), (940, y - 250)], RED, 7, k, 255, 40, 1.5)
        stroke(d, [(940, y - 250), (800, y - 215), (940, y - 175)], RED, 6, clamp(k * 2 - 1), 255, 41, 1.5)
        note(d, "有没有感受", (930, y - 340), 60, RED, "ra", 255 * S.at_kw(112, "有没有感受", 0.35))
        kk = S.kk(112, "还差得远", 0.7)
        harrow(d, (230, y + 150), (900, y + 150), RED, 6, kk, 255, 50, 26)
        stroke(d, [(210, y + 120), (210, y + 180)], RED, 6, clamp(kk * 3), 255, 55, 1.0, 8)
        T(d, "还差得远", (MID + 20, y + 260), 100, SERIFB, RED, "mm", 255 * S.at_kw(112, "还差得远", 0.4))


# ------------------------------------------------------------------ 113–116 三个人，三个说法
CW3, CH3 = 328, 800
@functools.lru_cache(maxsize=12)
def name_card(i, stage=2):
    """三张一样大、一样色的名字卡，并排，互不评价"""
    im = paper(CW3, CH3, CARDW, 113 + i, 0.7, None, 1.2).copy(); d = ImageDraw.Draw(im); x = 26
    name = ["查默斯", "Kyle Fish", "苏莱曼"][i]        # 三张卡的抬头都是人，公司和职务放在下面的小字里
    d.text((x, 34), name, font=F(SERIFB if i != 1 else OLDB, 72 if i != 1 else 58), fill=col(INKC, 240))
    sub = [["David Chalmers", "哲学家 · 2023"], ["Anthropic", "模型福利研究员"], ["Mustafa Suleyman", "微软 AI 负责人", "2026 年 9 月"]][i]
    for j, s in enumerate(sub): d.text((x, 134 + j * 42), s, font=F(MED, 30), fill=col((70, 66, 62), 235))
    d.line([(x, 270), (CW3 - x, 270)], fill=col(INKC, 150), width=2)
    if stage == 0: return im      # 只有抬头；下面的话说到哪句亮哪句（stage 1、2），不提前亮
    if i == 0:
        d.text((x, 310), "现在的大模型", font=F(KAI, 40), fill=col(INKC, 240)); d.text((x, 368), "有意识的", font=F(KAI, 40), fill=col(INKC, 240))
        d.text((x, 426), "可能性不大", font=F(KAI, 50), fill=col(RED, 240))
        if stage > 1: d.text((x, 560), "可它的后代", font=F(KAI, 40), fill=col(INKC, 240)); d.text((x, 618), "得认真对待", font=F(KAI, 50), fill=col(RED, 240))
    elif i == 1:
        d.text((x, 310), "估过一个数", font=F(KAI, 40), fill=col(INKC, 240))
        if stage < 2: return im
        d.text((x, 470), "15%", font=F(ABRIL, 92), fill=col(RED, 240), anchor="ls"); d.text((x + 196, 462), "到", font=F(KAI, 40), fill=col(INKC, 240), anchor="ls")
        d.text((x, 590), "20%", font=F(ABRIL, 92), fill=col(RED, 240), anchor="ls")
        d.text((x, 640), "一成五到两成", font=F(KAI, 38), fill=col(INKC, 240))
    else:
        d.text((x, 310), "会流利地", font=F(KAI, 44), fill=col(INKC, 240)); d.text((x, 372), "描述疼", font=F(KAI, 52), fill=col(INKC, 240))
        if stage < 2: return im
        neq(d, (x + 60, 500), 34, RED, 1.0, 255, 5, 8)
        d.text((x, 570), "真的疼", font=F(KAI, 60), fill=col(RED, 240))
    return im

@scene(113, 116)
def s_experts(S):
    c = chalk(S)
    T(c, "专家之间，也差得很远", (96, 310), 56, SERIFB, CHALK, "la", 255 * S.at_kw(113, "也差得很远", 0.4))
    for i, n in enumerate((114, 115, 116)):
        if S.u(n) < 0: continue
        a = S.on(n, 0.5)
        cx = 190 + i * 350
        kw1, kw2 = [("现在的大模型", "可它的后代"), ("估过一个数", "一成五"), ("会流利地", "不等于")][i]
        y = 820 + 80 * (1 - a); ang = [-1.0, 0.6, -0.5][i]
        a1 = S.at_kw(n, kw1, 0.4, 0.0) if S.t_kw(n, kw1) > 0 else 0.0; a2 = S.at_kw(n, kw2, 0.4, 0.0) if S.t_kw(n, kw2) > 0 else 0.0
        if a2 < 1: place(S.L, name_card(i, 0 if a1 < 1 else 1), cx, y, ang, a)
        if 0 < a1 < 1: place(S.L, name_card(i, 1), cx, y, ang, a1, sh=False)
        if a2 > 0: place(S.L, name_card(i, 2), cx, y, ang, a2, sh=(a2 >= 1))


# ------------------------------------------------------------------ 117–118 普通人怎么看
@scene(117, 118, ink=PG)
def s_public(S):
    L, d = S.L, S.d
    page(S, FULL, "grid", PG, 117)
    place(S.U, slip("2024 年调查 · 300 位美国人", 38, KAI, RED, CARDW, 24, 14, 117, 0.5), 320, 300, -2, S.at_kw(117, "二〇二四年", 0.4))
    for i in range(30):
        x = 112 + (i % 10) * 95; y = 440 + (i // 10) * 120; k = clamp(S.t_kw(117, "二〇二四年") * 4 - i * 0.08)
        red = i < 20 and S.t_kw(117, "三分之二") > i * 0.03
        hfig(d, x, y, 0.66, RED if red else PENCIL, 5, k, 255, 100 + i, RED if red else None)
    a = S.at_kw(117, "三分之二", 0.35)
    x = numzh(d, "2/3", (110, 880), 130, RED, 255 * a)
    note(d, "觉得 ChatGPT", (x + 24, 780), 44, INKC, "la", 255 * S.at_kw(117, "ChatGPT", 0.3))
    note(d, "多少有点意识", (x + 24, 836), 44, INKC, "la", 255 * S.at_kw(117, "ChatGPT", 0.3))
    if S.u(118) > 0:
        stroke(d, [(100, 930), (540, 934), (980, 928)], PENCIL, 3, S.on(118), 160, 5, 2.0)
        note(d, "今年另一项实验 · 约 1100 人", (110, 950), 34, PENCIL, "la", 255 * S.on(118))
        note(d, "表现一模一样", (110, 1010), 46, INKC, "la", 255 * S.at_kw(118, "一模一样", 0.3))
        for i, (s, v, cc) in enumerate([("人", 720, INKC), ("AI", 440, BLUEINK)]):
            y = 1090 + i * 80; k = S.kk(118, "大家还是觉得", 0.8, i * 0.2)
            T(d, s, (110, y + 28), 44, SERIFB if i == 0 else ABRIL, cc, "lm", 255 * S.at_kw(118, "大家还是觉得", 0.3))
            hatch(d, (200, y, 200 + v * k, y + 56), cc, 11, 4, 1.0, 255, 20 + i * 90); hrect(d, (200, y, 200 + v * k, y + 56), cc, 4, 1.0, 255, 9 + i) if k > 0.05 else None
        note(d, "还是觉得 AI 的意识更少", (990, 1012), 42, RED, "ra", 255 * S.at_kw(118, "比人少", 0.3))
        label(S, "柱长为示意", 900, 966, 1, S.on(118), 24)


# ------------------------------------------------------------------ 119–121 「它」是哪一份
_re = np.random.default_rng(120)
SPOTS = []
while len(SPOTS) < 16:
    x, y = _re.uniform(-0.8, 0.8), _re.uniform(-0.8, 0.8)
    if x * x + y * y < 0.62 and -0.5 < y < 0.6 and all((x - a) ** 2 + (y - b) ** 2 > 0.05 for a, b in SPOTS): SPOTS.append((x, y))

HIT = min(range(1, len(SPOTS), 2), key=lambda i: (SPOTS[i][0] - 0.2) ** 2 + (SPOTS[i][1] - 0.15) ** 2)

@scene(119, 121, dark=True, cam=0.06)
def s_copies(S):
    c = chalk(S)
    a = S.on(119, 0.9)
    kb(S.L, IM("earth"), (0, SY0, W, SY1), 1.0, (0.5, 0.5), a * 0.9, radius=0, shadow=False)
    label(S, "NASA 夜间地球影像（Black Marble，2012）", 690, 1226, 0, a, 22)
    T(c, "还有一个更怪的地方", (96, 310), 52, KAI, CHALK, "la", 255 * S.on(119) * (1 - (S.on(120) if S.u(120) > 0 else 0)))
    if S.u(120) > 0:
        g = ImageDraw.Draw(S.glow()); R = 500
        gone = S.t_kw(120, "聊完一场") if S.t_kw(120, "聊完一场") > 0 else -1
        for i, (fx, fy) in enumerate(SPOTS):
            k = clamp(S.t_kw(120, "同时跑着很多份") * 3 - i * 0.12 + 1.2) if S.t_kw(120, "此刻在世界各地") > 0 else 0
            k = min(k, clamp(S.t_kw(120, "此刻在世界各地") * 3 - i * 0.15))
            if gone > 0 and i % 2 == 0 and S.u(121) < 0: k *= 1 - clamp(gone * 2 - (i // 2) * 0.2)
            if S.u(121) > 0 and i % 2 == 0: k *= clamp(S.u(121) * 2 - (i // 2) * 0.1)
            if k <= 0: continue
            x, y = MID + fx * R, SCY + fy * R; ph = 0.6 + 0.4 * math.sin(S.t * 2.4 + i * 1.3); w, h = 64, 40
            g.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 12, fill=col(GLOW, 255 * k * ph))
            g.polygon([(x - 14, y + h / 2 - 2), (x - 20, y + h / 2 + 14), (x, y + h / 2 - 2)], fill=col(GLOW, 255 * k * ph))
        T(c, "同一个模型，同时跑着很多份", (96, 310), 52, KAI, CHALK, "la", 255 * S.at_kw(120, "同时跑着很多份", 0.35))
        T(c, "聊完一场，就不记得了", (96, 390), 52, KAI, GREY, "la", 255 * S.at_kw(120, "聊完一场", 0.35))
    if S.u(121) > 0:
        fx, fy = SPOTS[HIT]; x, y = MID + fx * 500, SCY + fy * 500
        hcircle(c, (x, y), 70, 54, RED, 7, S.kk(121, "哪一份", 0.6), 255, 9, 30)
        s = "「它」指的是哪一份？"
        T(c, s, (MID, 1150), 88, SERIFB, CHALK, "mm", 255 * S.at_kw(121, "哪一份", 0.4), 8, DESK)
        w = tw(s, 88, SERIFB); yline(c, s, MID - w / 2, 1210, 88, S.kk(121, "哪一份", 0.5, 0.2))


# ================================================================== 落点
@scene(122, 124)
def s_nobody(S):
    c = chalk(S)
    p3 = S.on(123, 0.5) if S.u(123) > 0 else 0
    p4 = S.on(124, 0.5) if S.u(124) > 0 else 0
    s = "AI 有没有意识？"
    y1 = lerp(720, 420, p3) - 60 * p4
    x = 96
    al = 255 * S.on(122) * (1 - 0.45 * p3)
    T(c, "AI", (x, y1 + 36), int(lerp(150, 100, p3)), ABRIL, CHALK, "ls", al)
    T(c, "有没有意识？", (x + tw("AI", int(lerp(150, 100, p3)), ABRIL) + 24, y1 + 30), int(lerp(110, 76, p3)), SERIFB, CHALK, "ls", al)
    if p3 > 0:
        s2 = "现在没人知道"; y2 = 660 - 130 * p4
        T(c, "老实说", (x, y2 - 130), 50, KAI, GREY, "la", 255 * S.on(123) * (1 - p4))
        T(c, s2, (x, y2), 130, SERIFB, CHALK, "lm", 255 * S.at_kw(123, "现在没人知道", 0.4))
        yline(c, s2, x, y2 + 92, 130, S.kk(123, "现在没人知道", 0.6, 0.3))
    if p4 > 0:
        a1 = S.at_kw(124, "说它肯定有的", 0.45); a2 = S.at_kw(124, "肯定没有的", 0.45)
        place(S.L, slip("“它肯定有。”", 62, KAI, INKC, (220, 226, 232), 36, 26, 124, 0.7), 300 - 200 * (1 - a1), 850, -3, a1)
        place(S.L, slip("“它肯定没有。”", 62, KAI, INKC, (238, 232, 212), 36, 26, 125, 0.7), 720 + 200 * (1 - a2), 1010, 2.5, a2)
        stampi(S.U, "比方", (560, 770), S.kk(124, "手里都只有比方", 0.5), 78, RED, -12)
        stampi(S.U, "比方", (330, 1070), S.kk(124, "手里都只有比方", 0.5, 0.3), 78, RED, 9)
        T(c, "手里，都只有比方", (MID, 1200), 64, SERIFB, CHALK, "mm", 255 * S.at_kw(124, "手里都只有比方", 0.4))


@scene(125, 125)
def s_cost(S):
    c = chalk(S)
    T(c, "两头的错，都有代价", (96, 330), 72, SERIFB, CHALK, "la", 255 * S.at_kw(125, "都有代价", 0.4))
    a1 = S.at_kw(125, "把它当成人", 0.45)
    im1 = slip("把它当成人：\n会有人依赖它、被它带偏", 54, KAI, INKC, CARDW, 38, 28, 126, 0.6, lh=1.5)
    place(S.L, im1, 480 - 200 * (1 - a1), 680, -1.8, a1)
    a2 = S.at_kw(125, "万一它真能受苦", 0.45)
    im2 = slip("万一它真能受苦，\n我们当没看见：也是错", 54, KAI, INKC, (220, 226, 232), 38, 28, 127, 0.6, lh=1.5)
    place(S.L, im2, 600 + 200 * (1 - a2), 1020, 1.5, a2)
    hunder(ImageDraw.Draw(S.U), 480 - im1.width / 2 + 40 + 54 * 7, 480 + im1.width / 2 - 40, 790, RED, 6, S.kk(125, "带偏", 0.4), 255, 3)
    hunder(ImageDraw.Draw(S.U), 600 + im2.width / 2 - 40 - 54 * 3, 600 + im2.width / 2 - 30, 1136, RED, 6, S.kk(125, "也是错", 0.4), 255, 5)


@scene(126, 126)
def s_first(S):
    c = chalk(S)
    T(c, "可这个老问题", (96, 600), 60, KAI, GREY, "la", 255 * S.on(126))
    s = "头一回，能动手查了"
    T(c, s, (96, 780), 104, SERIFB, CHALK, "lm", 255 * S.at_kw(126, "头一回", 0.4))
    yline(c, s, 96, 856, 104, S.kk(126, "头一回", 0.6, 0.3))


def chip_thing(d, cx, cy, al, k=1.0, s=1.0):
    """造法不同的那个东西：一块方格芯片"""
    n = 5; g = 44 * s; x0 = cx - n * g / 2; y0 = cy - 4 * g / 2
    hrect(d, (x0 - 16, y0 - 16, x0 + n * g + 16, y0 + 4 * g + 16), BLUEINK, 6, k, al, 3)
    for i in range(n):
        for j in range(4):
            if k * 20 > i * 4 + j:
                x, y = x0 + i * g + 6, y0 + j * g + 6
                d.rectangle([x, y, x + g - 12, y + g - 12], fill=col(BLUEINK, al * (0.55 + 0.45 * ((i * 7 + j * 3) % 4) / 3)))
    for i in range(n):
        x = x0 + i * g + g / 2
        stroke(d, [(x, y0 - 16), (x, y0 - 40)], BLUEINK, 4, k, al, 30 + i, 0.6, 8); stroke(d, [(x, y0 + 4 * g + 16), (x, y0 + 4 * g + 40)], BLUEINK, 4, k, al, 40 + i, 0.6, 8)

@scene(127, 129, ink=PG)
def s_split(S):
    L, d = S.L, S.d
    page(S, FULL, None, PG, 127)
    note(d, "以前：会谈论意识的，都长着同一种脑子", (100, 300), 40, INKC, "la", 255 * S.on(127))
    label(S, "示意", 962, 322, 1.5, S.on(127, 0.4, 0.4))
    for i in range(4):
        cx = 170 + i * 247; k = clamp(S.t_kw(127, "世上所有") * 3 - i * 0.3 + 1) if S.u(127) > 0 else 0
        dot_brain_s(d, cx, 510, 100, 255 * clamp(k))
        note(d, "“我觉得…”", (cx, 630), 34, PENCIL, "ma", 255 * S.at_kw(127, "同一种脑子", 0.3, i * -0.1))
    if S.u(128) > 0:
        k = S.kk(128, "多了一个", 0.9)
        chip_thing(d, 300, 850, 255, k)
        a = S.at_kw(128, "会说感受", 0.35)
        note(d, "“我觉得…”", (300, 980), 36, BLUEINK, "ma", 255 * a)
        note(d, "现在：多了一个", (500, 730), 40, INKC, "la", 255 * S.on(128))
        note(d, "会说感受", (500, 790), 56, BLUEINK, "la", 255 * a)
        note(d, "造法却完全不同", (500, 866), 56, RED, "la", 255 * S.at_kw(128, "完全不同", 0.35))
    if S.u(129) > 0:
        sep = ease(S.kk(129, "分开来验", 0.9)); y = 1166
        k1 = S.kk(129, "「会说」", 0.6); k2 = S.kk(129, "「会说」", 0.6, 0.3)
        x1 = lerp(385, 300, sep); x2 = lerp(625, 760, sep)      # 两个圈起先只叠一个边，字不压字
        hcircle(d, (x1, y), 150, 84, BLUEINK, 7, k1, 255, 60, 25); note(d, "会说", (x1, y - 34), 56, BLUEINK, "ma", 255 * clamp(k1 * 2))
        hcircle(d, (x2, y), 170, 84, RED, 7, k2, 255, 64, 25); note(d, "会感受", (x2, y - 34), 56, RED, "ma", 255 * clamp(k2 * 2))
        if sep > 0.6: stroke(d, [(MID - 6, y - 90), (MID + 4, y), (MID - 4, y + 90)], INKC, 5, clamp(sep * 2.5 - 1.5), 255, 70, 2.5, 9)
        place(S.U, slip("第一次，能分开来验", 42, KAI, RED, CARDW, 24, 14, 129, 0.5), 800, 1016, 2.0, S.at_kw(129, "分开来验", 0.4))

@functools.lru_cache(maxsize=2)
def _small_brain():
    im = Image.new("RGBA", (260, 230), tuple(PG) + (0,)); d = ImageDraw.Draw(im)
    dot_brain(d, 130, 112, 118, 0, 255, 0.0, PG)
    return im.resize((236, 208), Image.LANCZOS)

def dot_brain_s(d, cx, cy, sc, al):
    if al <= 0: return
    im = _small_brain()
    if al < 255: im = fade_(im, al / 255)
    d._image.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def fade_(im, a):
    r, g, b, al = im.split(); return Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * a))))


# ------------------------------------------------------------------ 130–133 回到那杆秤
@scene(130, 133, cam=0.04)
def s_end(S):
    L, d = S.L, S.d
    r = plate(S, MID, 690, 890, -0.6)
    bed(S, r, S.kk(130, "把人放上秤", 1.2))
    label(S, "床为复原示意", 236, 552, -2, S.at_kw(130, "把人放上秤", 0.4, -0.8), 26)      # 床头上方：后面的纸条都压不到，一直留到最后一帧
    place(S.U, slip("1907 · 麦克杜格尔", 44, KAI, INKC, CARDW, 26, 14, 130, 0.5), 300, lerp(SY0 - 80, 320, S.at_kw(130, "麦克杜格尔", 0.4)), -2.5)
    if S.u(131) > 0:
        k = S.kk(131, "秤不对", 0.5)
        hcross(d, pt(r, 0.80, 0.115), 90, k, RED, 9, 255, 3)
        place(S.U, slip("秤不对", 54, KAI, RED, CARDW, 28, 16, 131, 0.5), 760, 440, 3, S.at_kw(131, "秤不对", 0.35))
        place(S.U, slip("样本太少：6 个人", 54, KAI, RED, CARDW, 28, 16, 132, 0.5), 330, 950, -2.5, S.at_kw(131, "样本也太少", 0.35, -0.5))
    if S.u(132) > 0:
        a = S.at_kw(132, "这得重复很多次", 0.5)
        q = slip("这得重复很多次，\n才能下结论。", 58, SERIFB, INKC, CARDW, 44, 32, 133, 0.6, lh=1.5)
        y = lerp(SY1 + 200, 1112, a)
        place(S.U, q, MID + 10, y, -1.5)
        label(S, "麦克杜格尔，1907", 800, y + 114, -1.5, S.at_kw(132, "这得重复很多次", 0.4, -0.6), 30)
    if S.u(133) > 0:
        a = S.at_kw(133, "到今天还算数", 0.4)
        im = slip("到今天，还算数", 60, KAI, RED, CARDW, 32, 18, 134, 0.5)
        place(S.U, im, 340, 450, -2, a)
        marker(S.U, 340 - im.width / 2 + 32 + 60 * 4, 450 - 30, 60 * 3 + 6, 52, clamp((S.t_kw(133, "到今天还算数") - 0.3) / 0.5), MARK, 110, 9)
