# -*- coding: utf-8 -*-
"""逐句配音 -> 整条人声 + 时间表。
  python assemble.py [--fake] [--speed 1.06]
输出 $WORK/build/voice.wav（48k 单声道）和 $WORK/build/timings.json。
--fake：配音还没出完时按字数估时长，只出时间表，给画面开发用。"""
import os, sys, json, re
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, resample_poly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines import LINES
from style import split_chunks, disp_len

WORK = os.environ.get("WORK", "/home/user/work")
SR = 48000
FAKE = "--fake" in sys.argv
SPEED = float(sys.argv[sys.argv.index("--speed") + 1]) if "--speed" in sys.argv else 1.0

# ---- 配音提示（简报第二节各段开头）落成：句前停顿、相对语速、增益(dB)
GAP_DEFAULT = 0.42
GAP = {2: 0.35, 7: 0.45, 9: 0.95, 10: 0.45, 13: 1.0, 14: 0.5, 15: 0.5, 16: 0.55, 17: 0.6, 18: 1.0, 19: 0.45, 20: 0.5, 24: 0.5,
       26: 0.4, 27: 0.6, 28: 0.55, 30: 0.6, 31: 0.6, 32: 0.5, 33: 0.7, 37: 0.5, 40: 0.6, 43: 0.5,
       45: 0.4, 46: 0.55, 50: 0.7, 55: 0.7, 58: 0.5, 60: 0.7, 64: 0.9, 65: 0.45, 68: 0.5, 69: 0.95, 70: 0.6, 72: 0.5, 74: 0.6, 76: 0.5,
       78: 0.4, 80: 0.5, 83: 0.55, 84: 0.8, 85: 0.4, 88: 0.75, 90: 0.55, 91: 1.0, 94: 0.55, 97: 0.9, 100: 0.5, 101: 0.6,
       103: 0.5, 107: 0.7, 110: 0.5, 113: 0.75, 117: 0.5, 119: 0.8, 121: 0.6,
       123: 0.7, 124: 0.5, 126: 0.8, 127: 1.0, 130: 0.9, 132: 0.6, 133: 0.75}
RATE = {}
for n in (39, 40): RATE[n] = 0.95
for n in range(64, 71): RATE[n] = 0.97
for n in range(97, 102): RATE[n] = 0.96
for n in (43, 76, 90): RATE[n] = 0.95      # 独立审片：这几句转折、包袱说得太快
RATE[75] = 1.0394      # 第 75 句是第二轮审片后重录的（句尾「那一种」原来有识别模型听成「那一周」），新录的长 0.14 秒；让它占的时间和原来一样，后面的时间表一帧不动
for n in range(119, 122): RATE[n] = 0.96
for n in range(122, 126): RATE[n] = 0.98
for n in range(126, 132): RATE[n] = 0.95
for n in (132, 133): RATE[n] = 0.91
GAIN = {7: 1.0, 12: 0.5, 123: 0.5}
# 卡片：在某句之后插入（不配音）
CARDS = {24: ("title", 2.6, ["AI 有灵魂吗？"]),
         43: ("gold", 3.0, ["像人，", "不等于里面有人。"]),
         76: ("gold", 3.2, ["人脑能算，", "推不出它算的是那一种。"]),
         101: ("gold", 3.0, ["嘴上说的理由，", "不一定是真原因。"]),
         121: ("gold", 3.2, ["别听它说什么，", "看它里面怎么跑。"])}
T0 = 0.30            # 第一句起点（0.5 秒内出声）
MAXPAUSE = 0.40      # 句内停顿压到 0.4 秒


def trim_and_squeeze(w, sr):
    """去头尾静音，句内超过 MAXPAUSE 的停顿压短。返回 (wav, [(静音起, 静音止)])"""
    hop = int(sr * 0.01); n = len(w) // hop
    e = np.array([np.sqrt(np.mean(w[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
    thr = max(e.max() * 0.03, 1e-4)
    voiced = e > thr
    idx = np.where(voiced)[0]
    a, b = max(0, idx[0] - 3), min(n, idx[-1] + 8)
    out = []; i = a; sil = []
    pos = 0
    while i < b:
        if voiced[i]:
            out.append(w[i * hop:(i + 1) * hop]); pos += hop; i += 1
        else:
            j = i
            while j < b and not voiced[j]: j += 1
            L = (j - i) * hop; keep = min(L, int(MAXPAUSE * sr))
            seg = w[i * hop:i * hop + keep // 2]; seg2 = w[j * hop - (keep - keep // 2):j * hop]
            if (j - i) * 0.01 >= 0.10: sil.append((pos / sr, (pos + keep) / sr))
            out.append(seg); out.append(seg2); pos += keep; i = j
    y = np.concatenate(out) if out else w
    f = int(sr * 0.008)
    y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
    return y, sil


def stretch(w, sr, rate):
    if abs(rate - 1.0) < 0.005: return w
    from pedalboard import time_stretch
    y = time_stretch(w[None, :].astype(np.float32), sr, stretch_factor=rate, pitch_shift_in_semitones=0.0)
    return y[0]


def chunk_times(text, dur, sils):
    """字幕分页时间：按字数比例估边界，附近有停顿就吸到停顿上。"""
    cs = split_chunks(text); L = sum(disp_len(c) for c in cs); acc = 0.0; out = []; t0 = 0.0
    for i, c in enumerate(cs):
        acc += disp_len(c); t1 = dur * acc / L
        if i < len(cs) - 1 and sils:
            best = min(sils, key=lambda s: abs((s[0] + s[1]) / 2 - t1))
            if abs((best[0] + best[1]) / 2 - t1) < 0.6: t1 = best[1] - 0.04
        else:
            t1 = t1 if i < len(cs) - 1 else dur
        t1 = max(t1, t0 + 0.5)
        out.append([c, round(t0, 3), round(min(t1, dur), 3)]); t0 = min(t1, dur)
    out[-1][2] = round(dur, 3)
    return out


def main():
    os.makedirs(f"{WORK}/build", exist_ok=True)
    hp = butter(2, 50, "hp", fs=SR, output="sos")
    t = T0; rows = []; cards = []; pieces = []; acts = []
    cur_act = None
    for n, act, text in LINES:
        rate = max(0.90, SPEED * RATE.get(n, 1.0))      # 再慢会听出拉伸的痕迹
        if FAKE:
            dur = len(re.sub(r"[，。：；、？！「」《》 ]", "", text)) / 3.7 / rate + 0.25 * len(re.findall("[，：；。？]", text[:-1])); w = None; sils = []
        else:
            w, sr = sf.read(f"{WORK}/voice/L{n:03d}.wav", dtype="float32")
            if w.ndim > 1: w = w.mean(1)
            w, sils = trim_and_squeeze(w, sr)
            w = stretch(w, sr, rate); sils = [(a / rate, b / rate) for a, b in sils]
            w = resample_poly(w, SR, sr).astype(np.float32)
            w = sosfiltfilt(hp, w).astype(np.float32)
            act_rms = np.sqrt(np.mean(w[np.abs(w) > 0.01] ** 2))
            w *= (10 ** ((-20.0 + GAIN.get(n, 0.0)) / 20)) / act_rms
            dur = len(w) / SR
        if rows: t += GAP.get(n, GAP_DEFAULT)
        if act != cur_act:
            if acts: acts[-1]["end"] = round(t, 3)
            acts.append(dict(name=act, start=round(t if rows else 0.0, 3))); cur_act = act
        rows.append(dict(n=n, act=act, text=text, start=round(t, 3), end=round(t + dur, 3),
                         chunks=[[c, round(t + a, 3), round(t + b, 3)] for c, a, b in chunk_times(text, dur, sils)]))
        if w is not None: pieces.append((t, w))
        t += dur
        if n in CARDS:
            kind, cd, cl = CARDS[n]
            c0 = t + 0.30
            cards.append(dict(kind=kind, start=round(c0, 3), end=round(c0 + cd, 3), lines=cl, after=n, act=act))
            t = c0 + cd - GAP_DEFAULT + 0.25
    t_out = t + 1.3
    acts[-1]["end"] = round(t_out, 3)
    total = t_out + 4.0
    json.dump(dict(lines=rows, cards=cards, acts=acts, t_out=round(t_out, 3), total=round(total, 3), speed=SPEED, fake=FAKE),
              open(f"{WORK}/build/timings.json", "w"), ensure_ascii=False, indent=1)
    if pieces:
        v = np.zeros(int(total * SR) + SR, np.float32)
        for t0, w in pieces:
            i = int(t0 * SR); v[i:i + len(w)] += w
        sf.write(f"{WORK}/build/voice.wav", v[:int(total * SR)], SR)
    print(f"lines={len(rows)} t_out={t_out:.1f}s total={total:.1f}s = {int(total // 60)}:{total % 60:04.1f}")
    for a in acts: print(f"  {a['name']}: {a['start']:.1f} - {a['end']:.1f}  ({int(a['start'] // 60)}:{a['start'] % 60:04.1f})")


if __name__ == "__main__":
    main()
