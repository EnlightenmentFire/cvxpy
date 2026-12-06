# -*- coding: utf-8 -*-
"""成片画面渲染（「灯下档案桌」）。
  python render.py out.mp4 [--shard i/n]          # 出整条或其中一段
  python render.py prefix --frames 1.0,7.5,...    # 只出检查帧 prefix_秒数.png
  python render.py prefix --lines 1,7,12          # 按句号出检查帧（每句 80% 处）
时间表来自 $WORK/build/timings.json（assemble.py 生成）。
每一帧：暗色桌面 → 场景（纸、扫描件、手绘线、字条）→ 镜头缓推 → 灯光 → 颗粒 → 进度条和字幕。"""
import os, sys, json, subprocess
from PIL import Image, ImageDraw, ImageChops
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from style import *
import mat
from mat import SY0, SY1, SCY, PAPER, DESK

SCENES = []     # (first_line, last_line, fn, opts)


def scene(first, last, ink=PAPER, cam=0.035, grain=True, dark=False):
    """ink: 墨线层的底色（跟底下那张纸一个色，字边才干净）；cam: 整场镜头推近的幅度"""
    def deco(fn):
        SCENES.append((first, last, fn, dict(ink=(DESK if dark else ink), cam=cam, grain=grain and not dark, dark=dark))); return fn
    return deco


class Ctx:
    def __init__(self, tm):
        self.rows = {r["n"]: r for r in tm["lines"]}
        self.t = 0.0; self.L = None; self.d = None; self.K = None; self.U = None; self.G = None; self.ts = 0.0; self.te = 0.0
    def u(self, n, delay=0.0): return self.t - self.rows[n]["start"] - delay
    def e(self, n, delay=0.0): return self.t - self.rows[n]["end"] - delay
    def on(self, n, d=0.35, delay=0.0): return eout((self.t - self.rows[n]["start"] - delay) / d)
    def frac(self, n):
        r = self.rows[n]; return clamp((self.t - r["start"]) / max(0.01, r["end"] - r["start"]))
    def span(self, a, b):
        t0 = self.rows[a]["start"]; t1 = self.rows[b]["end"]; return clamp((self.t - t0) / max(0.01, t1 - t0))
    def at_kw(self, n, kw, d=0.35, lead=0.1):
        """字幕翻到含 kw 的那一页时出现（说到哪出到哪）"""
        for c, a, b in self.rows[n]["chunks"]:
            if kw in c: return eout((self.t - a + lead) / d)
        return self.on(n, d)
    def t_kw(self, n, kw):
        for c, a, b in self.rows[n]["chunks"]:
            if kw in c: return self.t - a
        return self.u(n)
    def kk(self, n, kw, d=0.5, delay=0.0):
        """含 kw 的那一页翻出来以后，d 秒内从 0 走到 1（画线、盖章用）"""
        t = self.t_kw(n, kw) - delay; return clamp(t / d) if t > 0 else 0.0
    def glow(self):
        if self.G is None: self.G = mat.glow_layer()
        return self.G
    @property
    def local(self): return self.t - self.ts
    @property
    def left(self): return self.te - self.t


def load():
    import desk_a, desk_b, desk_c   # noqa: 注册场景
    tm = json.load(open(f"{WORK}/build/timings.json"))
    rows = {r["n"]: r for r in tm["lines"]}
    sc = sorted(SCENES, key=lambda s: s[0])
    spans = []
    for i, (a, b, fn, o) in enumerate(sc):
        t0 = rows[a]["start"] - (0.0 if i == 0 else 0.30)
        t1 = (rows[sc[i + 1][0]]["start"] - 0.30) if i + 1 < len(sc) else tm["t_out"]
        spans.append(dict(first=a, last=b, fn=fn, t0=t0, t1=t1, act=ACT_INDEX[rows[a]["act"]], **o))
    spans[0]["t0"] = 0.0
    return tm, spans


from keywords import KW


def make_bg():
    """底：近黑的夜蓝，上下一点渐变；顶栏只留片名和账号名，左上角 300×220 空着。"""
    y = np.linspace(0, 1, H)[:, None] * np.ones((1, W))
    img = np.zeros((H, W, 3), np.float32)
    top, bot = (9, 10, 22), (16, 17, 36)
    for i in range(3): img[..., i] = top[i] * (1 - y) + bot[i] * y
    bg = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(bg)
    d.text((340, 60), TITLE, font=F(SERIFB, 36), fill=(236, 232, 220, 255), anchor="lm")
    d.text((W - 44, 60), "明雨在硅谷", font=F(MED, 26), fill=(170, 172, 190, 255), anchor="rm")
    return bg


def progress(d, si, frac):
    x0, x1, y, gap = 340, W - 44, 122, 8; n = len(CHAPTERS); w = (x1 - x0 - gap * (n - 1)) / n
    for i in range(n):
        a = x0 + i * (w + gap)
        d.rectangle([a, y - 2, a + w, y + 2], fill=(255, 255, 255, 40))
        f = 1.0 if i < si else (frac if i == si else 0.0)
        if f > 0: d.rectangle([a, y - 2, a + max(6, w * f), y + 2], fill=col(SUN))
        d.text((a, y + 26), CHAPTERS[i], font=F(MED, 22), fill=(236, 232, 220, 235) if i == si else (150, 152, 172, 150), anchor="lm")


def title_card(S, u):
    """片名卡：黑场，大宋体，一道手画的黄线。"""
    L, d = S.L, S.d
    a = 255 * ramp(u, 0.25, 0.5)
    T(d, "AI", (CX, 610), 200, mat.ABRIL, mat.CHALK, "mm", a)
    T(d, "有灵魂吗？", (CX, 830), 150, SERIFB, mat.CHALK, "mm", 255 * ramp(u, 0.5, 0.5))
    mat.stroke(d, [(CX - 300, 950), (CX, 956), (CX + 300, 948)], SUN, 8, ease((u - 0.9) / 0.5), 255, 5, 3.0)
    T(d, "1907 — 2026", (CX, 1040), 34, mat.TYPE, (170, 172, 190), "mm", 255 * ramp(u, 1.1, 0.5))


def gold_card(S, u, lines, si):
    """金句卡：黑场，白色大宋体，最后一行底下划一道荧光笔。"""
    L, d = S.L, S.d
    T(d, f"{si:02d}", (W - 70, 330), 260, mat.ABRIL, (255, 255, 255), "ra", 20 * ramp(u, 0.2, 0.4))
    lx = 96
    T(d, ACT_TITLE[si], (lx, 520), 38, MED, (170, 172, 190), "lm", 255 * ramp(u, 0.2, 0.4))
    mat.stroke(d, [(lx, 566), (lx + 110, 564)], SUN, 6, ease((u - 0.3) / 0.3), 255, 8, 1.5)
    n = len(lines)
    for i, s in enumerate(lines):
        size = 104 if len(s) <= 7 else (92 if len(s) <= 9 else 80)
        y = 760 + i * 170; t0 = 0.45 + i * 0.5; a = 255 * ramp(u, t0, 0.35); dy = 16 * (1 - eout((u - t0) / 0.35))
        if i == n - 1:
            wl = tw(s.rstrip("。"), size, SERIFB)
            mat.stroke(S.d, [(lx, y + size * 0.62), (lx + wl * 0.5, y + size * 0.66), (lx + wl, y + size * 0.6)], SUN, 9, clamp((u - t0 - 0.35) / 0.45), 255, 3, 3.0)
        T(d, s, (lx, y + dy), size, SERIFB, mat.CHALK, "lm", a)


class Renderer:
    def __init__(self):
        self.tm, self.spans = load()
        self.ctx = Ctx(self.tm)
        self.bg = make_bg()
        self.desk = mat.desk(); self.lamp = mat.lamp_map(); self.grains = mat.grains(); self.igrain = mat.ink_grain(); self.smask = mat.stage_mask()
        self.black = Image.new("RGB", (W, SY1 - SY0), (0, 0, 0))
        self.cover = None
        cp = f"{WORK}/build/cover.png"
        if os.path.exists(cp): self.cover = Image.open(cp).convert("RGB").resize((W, H))
        self.subs = []
        for r in self.tm["lines"]:
            for c, a, b in r["chunks"]:
                self.subs.append((a, b, c.strip(), find_keyword(c.strip(), KW.get(r["n"], []))))
        self.acts = self.tm["acts"]

    def stage(self, t, sp, card):
        """舞台这一条（W × (SY1-SY0)）的 RGB 图"""
        c = self.ctx
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        inkc = DESK if card is not None else sp["ink"]
        K = Image.new("RGBA", (W, H), tuple(inkc) + (0,)); U = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        c.t = t; c.L = L; c.K = K; c.d = ImageDraw.Draw(K); c.U = U; c.G = None; c.ts = sp["t0"]; c.te = sp["t1"]
        if card is not None:
            u = t - card["start"]
            if card["kind"] == "title": title_card(c, u)
            else: gold_card(c, u, card["lines"], ACT_INDEX[card["act"]])
            fin = min(clamp(u / 0.35), clamp((card["end"] - t) / 0.3)); k_cam = clamp(u / max(0.1, card["end"] - card["start"])); cam = 0.03
        else:
            sp["fn"](c)
            fin = clamp((t - sp["t0"]) / 0.32) if sp is not self.spans[0] else clamp((t + 0.15) / 0.45)
            k_cam = clamp((t - sp["t0"]) / max(0.1, sp["t1"] - sp["t0"])); cam = sp["cam"]
        st = self.desk.copy()
        st.alpha_composite(L)
        if card is None and sp["grain"]:
            K.putalpha(ImageChops.multiply(K.getchannel("A"), self.igrain))
        st.alpha_composite(K)
        if c.G is not None: mat.bloom(st, c.G)
        st.alpha_composite(U)
        st = st.crop((0, SY0, W, SY1)).convert("RGB")
        if cam:
            s = 1 + cam * k_cam; w2, h2 = int(W * s), int((SY1 - SY0) * s)
            x0, y0 = (w2 - W) // 2, (h2 - (SY1 - SY0)) // 2
            st = st.resize((w2, h2), Image.BILINEAR).crop((x0, y0, x0 + W, y0 + SY1 - SY0))
        if fin < 1: st = Image.blend(self.black, st, ease(fin))
        return st

    def frame(self, t, i=None):
        tm = self.tm
        if i is not None and i < 2 and self.cover is not None: return self.cover   # 首帧即封面
        if t >= tm["t_out"]:
            img = self.bg.copy()
            L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
            draw_outro(d, t - tm["t_out"]); img.alpha_composite(L)
            if t > tm["total"] - 0.5:
                k = clamp((tm["total"] - t) / 0.5); img = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), img, k)
            return img.convert("RGB")
        sp = next((s for s in self.spans if s["t0"] <= t < s["t1"]), self.spans[-1])
        card = next((c for c in tm["cards"] if c["start"] <= t < c["end"]), None)
        si = ACT_INDEX[card["act"]] if card is not None else sp["act"]
        img = self.bg.convert("RGB")
        st = self.stage(t, sp, card)
        full = Image.new("RGB", (W, H), (0, 0, 0)); full.paste(st, (0, SY0))
        if card is None: full = ImageChops.multiply(full, self.lamp)
        img.paste(full, (0, 0), self.smask)
        g = self.grains[int(t * 12) % len(self.grains)]
        img = ImageChops.add(img, g, 1, -13)
        img = img.convert("RGBA")
        O = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(O)
        act = self.acts[si]; frac = clamp((t - act["start"]) / max(0.1, act["end"] - act["start"]))
        progress(d, si, frac)
        if card is None:
            for a, b, c, kw in self.subs:
                if a - 0.03 <= t < b + 0.10:
                    nxt = [x for x in self.subs if x[0] > a + 1e-6]
                    if nxt and t >= nxt[0][0] - 0.03: continue
                    draw_sub(d, c, a, t, kw); break
        img.alpha_composite(O)
        img.paste(self.bg.crop((0, 0, 300, 220)), (0, 0))
        return img.convert("RGB")


def main():
    out = sys.argv[1]
    R = Renderer(); tm = R.tm
    if "--frames" in sys.argv:
        for t in [float(x) for x in sys.argv[sys.argv.index("--frames") + 1].split(",")]:
            R.frame(t).save(f"{out}_{t:07.2f}.png")
        return
    if "--lines" in sys.argv:      # 按句号出检查帧：每句 80% 处
        rows = {r["n"]: r for r in tm["lines"]}
        fr = float(sys.argv[sys.argv.index("--at") + 1]) if "--at" in sys.argv else 0.8
        arg = sys.argv[sys.argv.index("--lines") + 1]
        for n in (sorted(rows) if arg == "all" else [int(x) for x in arg.split(",")]):
            r = rows[n]; t = r["start"] + fr * (r["end"] - r["start"])
            R.frame(t).save(f"{out}_L{n:03d}.png")
        return
    nf = int(round(tm["total"] * FPS)); a, b = 0, nf
    if "--shard" in sys.argv:
        si, sn = map(int, sys.argv[sys.argv.index("--shard") + 1].split("/")); a, b = nf * si // sn, nf * (si + 1) // sn
    if "--range" in sys.argv:      # 只出一段（秒），打样用
        t0, t1 = map(float, sys.argv[sys.argv.index("--range") + 1].split(",")); a, b = int(t0 * FPS), int(t1 * FPS)
    # 这里出的是中间片（高码率），成片在 build.sh 里统一两遍压到 100 MB 以内
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(a, b):
        p.stdin.write(R.frame(i / FPS, i).tobytes())
        if (i - a) % 300 == 0: print("frame", i, "/", nf, flush=True)
    p.stdin.close(); p.wait(); print("video", out, tm["total"])


if __name__ == "__main__":
    import render as _self      # 让 desk_* 里 `from render import scene` 拿到同一个模块
    _self.main()
