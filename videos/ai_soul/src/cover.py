# -*- coding: utf-8 -*-
"""封面：灯下一杆老秤，秤台上一个发光的对话框。大字「AI 有灵魂吗？」，小字「21 克」。
  python cover.py  →  $WORK/build/cover.png（成片首帧）和 ../publish/封面.png"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from style import *
from mat import *
from mat import _noise
from scenelib import put


def main():
    img = desk().copy()
    # 秤：占满下半张
    sc = scan("scale", 1010)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cy = 1236
    place(L, sc, 540, cy, -1.2)
    img.alpha_composite(L)
    # 发光的对话框（落在秤台上）
    x0, y0 = 540 - 505, cy - sc.height / 2
    bx, by = x0 + 0.42 * 1010, y0 + 0.50 * sc.height
    G = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(G); w, h = 330, 196
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(halo).ellipse([bx - 330, by - 260, bx + 330, by + 260], fill=col(GLOW, 120))
    img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(90)))
    g.rounded_rectangle([bx - w / 2, by - h / 2, bx + w / 2, by + h / 2], 44, fill=col(GLOW, 255))
    g.polygon([(bx - w * 0.22, by + h / 2 - 4), (bx - w * 0.31, by + h / 2 + 58), (bx - w * 0.02, by + h / 2 - 4)], fill=col(GLOW, 255))
    for i in range(3):
        r = 17; x = bx - 62 + i * 62; g.ellipse([x - r, by - r, x + r, by + r], fill=(70, 46, 10, 255))
    bloom(img, G)
    # 灯光：比正片更集中
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - 540) / 800.0) ** 2 + ((yy - 1080) / 980.0) ** 2)
    v = np.clip(1.08 - 0.62 * r ** 2.0, 0.22, 1.0)
    lamp = Image.fromarray(np.dstack([v * 255, v * 249, v * 236]).clip(0, 255).astype(np.uint8), "RGB")
    img = ImageChops.multiply(img.convert("RGB"), lamp).convert("RGBA")
    # 顶部压暗，给大字让位
    top = Image.new("RGBA", (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(top)
    for y in range(0, 700): td.line([(0, y), (W, y)], fill=(8, 8, 14, int(235 * (1 - (y / 700) ** 2.2))))
    img.alpha_composite(top)
    # 大字
    U = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(U)
    d.text((540, 316), "AI", font=F(ABRIL, 240), fill=col(CHALK, 255), anchor="mm")
    d.text((540, 520), "有灵魂吗？", font=F(SERIFB, 176), fill=col(CHALK, 255), anchor="mm")
    stroke(d, [(130, 628), (540, 638), (950, 622)], SUN, 11, 1.0, 255, 5, 3.5)
    img.alpha_composite(U)
    # 小字「21 克」：一张红字小卡，别在秤杆边上
    card = paper(250, 150, CARDW, 31, 0.7, None, 2.0).copy(); cd = ImageDraw.Draw(card)
    cd.text((26, 78), "21", font=F(ABRIL, 104), fill=col(RED, 240), anchor="lm"); cd.text((158, 90), "克", font=F(SERIFB, 60), fill=col(INKC, 240), anchor="lm")
    Lc = Image.new("RGBA", (W, H), (0, 0, 0, 0)); place(Lc, card, 300, 930, -6); place(Lc, tape(120, 38, 2), 210, 868, -30, 1.0, sh=False)
    d2 = ImageDraw.Draw(Lc); d2.text((W - 60, H - 70), "明雨在硅谷", font=F(MED, 34), fill=(190, 190, 200, 230), anchor="rm")
    d2.text((60, H - 70), "1907 — 2026", font=F(TYPE, 34), fill=(190, 190, 200, 230), anchor="lm")
    img.alpha_composite(Lc)
    out = ImageChops.add(img.convert("RGB"), grains()[0], 1, -13)
    os.makedirs(f"{WORK}/build", exist_ok=True)
    out.save(f"{WORK}/build/cover.png")
    pub = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "publish"); os.makedirs(pub, exist_ok=True)
    out.save(os.path.join(pub, "封面.png")); out.convert("RGB").save(os.path.join(pub, "封面.jpg"), quality=92)
    print("cover ok")

if __name__ == "__main__":
    main()
