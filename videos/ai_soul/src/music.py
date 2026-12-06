# -*- coding: utf-8 -*-
"""配乐：按简报第五节分段写谱，跟着时间表走。
  python music.py            →  $WORK/build/bed.wav（48k 立体声，没压人声，混音在 mix.py）
开场：老唱片钢琴（带底噪），第 9 句起变冷，第 17 句收住；片名卡前空一拍。
第一幕：轻拨弦，第 39 句后小小提一下。第二幕：稳的「拆零件」节奏，第 64 句起长音铺底，第 68 句前空一拍。
第三幕：85–90 句轻木管，88 句后空半拍，97 句起转低。第四幕：电子音色压低，113–118 句两组节奏交错，119–121 句只留长低音。
落点：钢琴带着开场动机回来，没有底噪，尾音留进片尾。
音源：FluidR3_GM（MIT 许可）经 fluidsynth 渲染，加 numpy 合成的电子层和唱片底噪；旋律、和声都是自己写的。"""
import os, sys, json, math, subprocess, collections
import numpy as np, soundfile as sf, mido
from scipy.signal import butter, sosfilt, sosfiltfilt
from pedalboard import Pedalboard, Reverb, Compressor

WORK = os.environ.get("WORK", "/home/user/work")
SR = 48000
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
OUT = f"{WORK}/music"; os.makedirs(OUT, exist_ok=True)
tm = json.load(open(f"{WORK}/build/timings.json"))
ROW = {r["n"]: r for r in tm["lines"]}
def L(n): return ROW[n]["start"]
def E(n): return ROW[n]["end"]
CARD = {c["after"]: c for c in tm["cards"]}
TOTAL = tm["total"]; T_OUT = tm["t_out"]; N = int(TOTAL * SR) + SR

EV = collections.defaultdict(list)      # stem -> [(t, dur, pitch, vel, prog)]；prog = -1 是打击乐
def note(stem, t, dur, pitch, vel, prog):
    if t < 0 or t > TOTAL: return
    EV[stem].append((float(t), float(max(0.05, dur)), int(pitch), int(max(1, min(127, vel))), prog))

def render(stem):
    ev = EV[stem]; progs = sorted({e[4] for e in ev if e[4] >= 0}); chmap = {}
    free = [c for c in range(16) if c != 9]
    for i, p in enumerate(progs): chmap[p] = free[i]
    mid = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=500000, time=0))
    msgs = []
    for p, c in chmap.items(): msgs.append((0.0, 0, mido.Message("program_change", channel=c, program=p)))
    for t, d, pitch, vel, prog in ev:
        c = 9 if prog < 0 else chmap[prog]
        msgs.append((t, 2, mido.Message("note_on", channel=c, note=pitch, velocity=vel)))
        msgs.append((t + d, 1, mido.Message("note_off", channel=c, note=pitch, velocity=0)))
    msgs.sort(key=lambda m: (m[0], m[1])); last = 0
    for t, _, m in msgs:
        tick = int(round(t * 960)); m.time = max(0, tick - last); last = max(last, tick); tr.append(m)
    mp = f"{OUT}/{stem}.mid"; wp = f"{OUT}/{stem}.wav"; mid.save(mp)
    subprocess.run(["fluidsynth", "-ni", "-F", wp, "-r", str(SR), "-g", "0.7", "-o", "synth.reverb.active=0", "-o", "synth.chorus.active=0", SF2, mp],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    x, sr = sf.read(wp, dtype='float32'); assert sr == SR
    buf = np.zeros((N, 2), np.float32); n = min(N, len(x)); buf[:n] = x[:n]; del x; return buf

def filt(x, lo=None, hi=None, order=2):
    if lo and hi: sos = butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    elif lo: sos = butter(order, lo, btype="high", fs=SR, output="sos")
    else: sos = butter(order, hi, btype="low", fs=SR, output="sos")
    return sosfilt(sos, x, axis=0).astype(np.float32)

def verb(x, room=0.5, wet=0.2, damp=0.5):
    return Pedalboard([Reverb(room_size=room, wet_level=wet, dry_level=1.0, damping=damp, width=1.0)])(np.ascontiguousarray(x.T, dtype=np.float32), SR).T

def env(pts):
    """分段线性的音量包络：[(t, gain), ...]"""
    t = np.arange(N) / SR; ts = [p[0] for p in pts]; gs = [p[1] for p in pts]
    return np.interp(t, ts, gs)[:, None].astype(np.float32)

M2F = lambda m: 440.0 * 2 ** ((m - 69) / 12)
CH = {"Dm": [50, 53, 57], "Bb": [46, 50, 53], "F": [53, 57, 60], "C": [48, 52, 55], "Gm": [43, 46, 50], "A": [45, 49, 52], "Am": [45, 48, 52],
      "Em": [52, 55, 59], "G": [43, 47, 50], "D": [50, 54, 57], "B": [47, 51, 54], "Bm": [47, 50, 54], "A7": [45, 49, 52, 55]}
rng = np.random.default_rng(1907)

# ================================================================== 开场：老唱片钢琴
# 动机（落点再回来）：3/4 拍，D 小调。每小节 (旋律音, 拍位, 时值)，和弦跟着走
PH_A = [("Dm", [(74, 0, 1), (77, 1, 1), (81, 2, 1)]), ("Dm", [(81, 0, 2), (79, 2, 1)]), ("Bb", [(77, 0, 1), (74, 1, 1), (70, 2, 1)]), ("F", [(72, 0, 3)]),
        ("Gm", [(70, 0, 1), (74, 1, 1), (79, 2, 1)]), ("Dm", [(77, 0, 2), (76, 2, 1)]), ("A", [(76, 0, 1), (73, 1, 1), (69, 2, 1)]), ("Dm", [(74, 0, 3)])]
PH_B = [("Gm", [(79, 0, 2), (77, 2, 1)]), ("C", [(76, 0, 1), (72, 1, 1), (76, 2, 1)]), ("F", [(77, 0, 2), (72, 2, 1)]), ("Bb", [(74, 0, 3)]),
        ("Gm", [(70, 0, 1), (74, 1, 1), (79, 2, 1)]), ("A", [(81, 0, 2), (79, 2, 1)]), ("Dm", [(77, 0, 1), (76, 1, 1), (74, 2, 1)]), ("A", [(73, 0, 3)])]
PH_A2 = [("Dm", [(74, 0, 1), (77, 1, 1), (81, 2, 1)]), ("Bb", [(82, 0, 2), (81, 2, 1)]), ("Gm", [(79, 0, 1), (77, 1, 1), (74, 2, 1)]), ("A", [(76, 0, 3)]),
         ("Dm", [(74, 0, 1), (77, 1, 1), (81, 2, 1)]), ("Gm", [(79, 0, 2), (77, 2, 1)]), ("A", [(76, 0, 1), (73, 1, 1), (76, 2, 1)]), ("Dm", [(74, 0, 3)])]

def waltz(stem, t0, t1, beat, cold_from=None, phrases=(PH_A, PH_B, PH_A2, PH_B), vel=64, sparse_first=False, last_soft=True):
    bar = beat * 3; t = t0; i = 0
    while t < t1 - bar * 0.6:
        ph = phrases[(i // 8) % len(phrases)]; chord, mel = ph[i % 8]
        cold = cold_from is not None and t >= cold_from
        root = CH[chord][0]
        hv = 1 + 0.06 * math.sin(i * 1.7)
        if cold:        # 变冷：左手只剩一个低音，右手只弹每小节头一个音，高八度
            note(stem, t, bar * 0.95, root - 12, vel * 0.55 * hv, 0)
            p, b, d = mel[0]; note(stem, t + 0.02, bar * 0.9, p + 12, vel * 0.62 * hv, 0)
            if i % 2 == 1 and len(mel) > 1: p2, b2, d2 = mel[-1]; note(stem, t + b2 * beat, d2 * beat, p2 + 12, vel * 0.42, 0)
        else:
            note(stem, t, beat * 1.6, root - 12, vel * 0.7 * hv, 0)
            if not (sparse_first and (i // 8) == 0):
                for k in (1, 2):
                    for p in CH[chord][:3]: note(stem, t + k * beat + rng.uniform(0, 0.012), beat * 0.7, p, vel * 0.42, 0)
            for p, b, d in mel: note(stem, t + b * beat + rng.uniform(0, 0.015), d * beat * 0.96, p, vel * (1.0 if b == 0 else 0.86) * hv, 0)
        t += bar; i += 1
    return t

t_stop = L(17) - 0.25
waltz("oldpiano", 0.5, t_stop - 0.4, 60 / 66, cold_from=L(9) - 0.3)
# 变冷之后垫一层很薄的高音弦
t = L(9)
k = 0
while t < t_stop - 2:
    for p in ([81, 86], [82, 86], [81, 88], [79, 86])[k % 4]: note("coldpad", t, min(5.6, t_stop - t), p, 34, 48)
    t += 5.45; k += 1

def crackle(t0, t1, level=1.0):
    """唱片底噪：嘶声 + 随机爆点 + 每转一圈的轻微呼呼声"""
    a, b = int(t0 * SR), int(t1 * SR); n = b - a; r = np.random.default_rng(33)
    hiss = filt(r.normal(0, 1, n), 1500, 7000) * 0.010
    clicks = np.zeros(n); k = r.poisson(7.0 * (t1 - t0)); pos = r.integers(0, n - 200, k); amp = r.exponential(0.05, k) * r.choice([-1, 1], k)
    for p, am in zip(pos, amp): clicks[p:p + 3] += am * np.array([1, -0.6, 0.25])
    clicks = filt(clicks, 900, 6500)
    tt = np.arange(n) / SR; swish = filt(r.normal(0, 1, n), 200, 900) * 0.006 * (0.5 + 0.5 * np.sin(2 * np.pi * tt / 1.8)) ** 4
    x = (hiss + clicks + swish) * level
    out = np.zeros((N, 2), np.float32); out[a:b, 0] = x; out[a:b, 1] = x; return out

def old_record(x):
    """把钢琴做旧：单声道、收窄频带、轻微失真、转速不稳"""
    m = x.mean(1); n = len(m); t = np.arange(n) / SR
    tw = t + 0.0011 * np.sin(2 * np.pi * 0.55 * t) + 0.00022 * np.sin(2 * np.pi * 5.7 * t)
    m = np.interp(tw, t, m)
    m = filt(m, 190, 3600); m = np.tanh(m * 2.2) / 2.2
    return np.repeat(m[:, None], 2, 1).astype(np.float32)

# ================================================================== 18–24：换了个对象（现代的底色先露一下）
def tone(buf, t, dur, f, amp=0.1, kind="sine", pan=0.0, att=0.01, dec=None, lp=None):
    a = int(t * SR); n = int(dur * SR)
    if a < 0 or a + n > N or n < 8: return
    tt = np.arange(n) / SR
    if kind == "sine": w = np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt)
    elif kind == "tri": w = 2 / np.pi * np.arcsin(np.sin(2 * np.pi * f * tt))
    elif kind == "saw": w = sum(np.sin(2 * np.pi * f * h * tt) / h for h in range(1, 9))
    elif kind == "sq": w = sum(np.sin(2 * np.pi * f * h * tt) / h for h in (1, 3, 5, 7))
    e = np.minimum(1, tt / att) * (np.exp(-tt / dec) if dec else np.minimum(1, (dur - tt) / min(0.3, dur / 2)))
    w = w * e * amp
    if lp: w = filt(w, None, lp)
    buf[a:a + n, 0] += w * (0.5 - pan / 2) * 2 ** 0.5; buf[a:a + n, 1] += w * (0.5 + pan / 2) * 2 ** 0.5

def drone(buf, t0, t1, midi_notes, amp=0.05, lp=420, lfo=0.13, fin=None, fout=None):
    a, b = int(t0 * SR), int(t1 * SR); n = b - a; tt = np.arange(n) / SR; w = np.zeros(n)
    for m in midi_notes:
        f = M2F(m)
        for det in (-0.25, 0.0, 0.31): w += sum(np.sin(2 * np.pi * f * (1 + det / 100) * h * tt + h) / h for h in range(1, 6))
    w = filt(w, None, lp) * amp / len(midi_notes) * (0.8 + 0.2 * np.sin(2 * np.pi * lfo * tt))
    fa = int((fin or min(2.0, (t1 - t0) / 3)) * SR); fb = int((fout or min(2.0, (t1 - t0) / 3)) * SR); w[:fa] *= np.linspace(0, 1, fa); w[-fb:] *= np.linspace(1, 0, fb)
    buf[a:b, 0] += w; buf[a:b, 1] += np.roll(w, 211)

title = CARD[24]
elec0 = np.zeros((N, 2), np.float32)
t_cut = title["start"] - 0.55
drone(elec0, E(17) + 0.05, t_cut, [50, 57], 0.07, 380, fin=0.5, fout=0.3)      # 第 17 句照简报收住；话一说完新的底色就进来，句后不留全静的空
drone(elec0, E(17) + 0.05, t_cut, [62, 65], 0.034, 700, 0.21, fin=0.9, fout=0.3)
bt = 60 / 80; t = L(20); i = 0
while t < t_cut - 0.4:      # 两派：左右各一个拨音，你一下我一下
    tone(elec0, t, 0.5, M2F([69, 74][i % 2] + (0 if (i // 8) % 2 == 0 else -2)), 0.05, "tri", [-0.7, 0.7][i % 2], 0.004, 0.16, 2400)
    t += bt * (1 if i % 4 != 3 else 2); i += 1
fo = int(0.12 * SR); c = int(t_cut * SR); elec0[c - fo:c] *= np.linspace(1, 0, fo)[:, None]; elec0[c:int(title["start"] * SR)] = 0

# 片名卡、金句卡：一个钢琴和弦
def hit(t, notes, vel=74, dur=3.2):
    for i, p in enumerate(notes): note("hits", t + i * 0.012, dur, p, vel - i * 2, 0)
def bridge(card, t_next, chord, pick, prog, pv=56, sv=50):
    """卡片底下不许一路淡出去：长弦托住和弦，并且越托越满；后半张卡有一串往上走的音，把下一段接上"""
    t0 = card["start"] + 0.40
    for i, p in enumerate(chord): note("cardpad", t0 + 0.05 * i, t_next + 0.5 - t0, p, sv, 48)
    for i, p in enumerate(chord[1:3]): note("cardpad", t0 + 1.1, t_next + 0.5 - t0 - 1.1, p + 12, sv - 2, 48)
    n = len(pick); t1 = t_next - 0.12; step = min(0.30, (t1 - (t0 + 1.2)) / n)
    for i, p in enumerate(pick): note("cardpick", t1 - (n - i) * step, step * 2.2, p, pv + 3 * i, prog)
hit(title["start"] + 0.02, [38, 45, 50, 57, 62, 65, 76], 78, 3.4)
bridge(title, L(25), [50, 57, 62, 65], [62, 65, 69, 74, 77], 45)

# ================================================================== 第一幕：轻拨弦
PIZZ, HARP, GLOCK, MARIM = 45, 46, 9, 12
PROG1 = [["Dm", "Bb", "F", "C", "Dm", "Bb", "Gm", "A"], ["F", "C", "Dm", "Am", "Bb", "F", "Gm", "A"], ["Dm", "C", "Bb", "A", "Gm", "Dm", "A", "Dm"]]
ARP = [[0, 2, 1, 2, 3, 2, 1, 2], [None, 1, 2, 3, None, 2, 1, None], [0, None, 2, None, 3, None, 2, 1], [3, 2, 1, 0, 1, 2, 3, None]]
t0 = L(25); t1 = E(43) + 0.25; bt = 60 / 92; bar = bt * 4; t = t0; i = 0
lift_t = L(40) - 0.1
while t < t1 - bar * 0.5:
    blk = i // 8; chord = PROG1[blk % 3][i % 8]; lift = t >= lift_t; tr = 2 if lift else 0
    tones = [p + tr for p in CH[chord][:3]]; tones = tones + [tones[0] + 12]
    pat = ARP[(blk * 7 + (i // 4)) % 4]
    note("pizz", t, bt, tones[0] - 12, 70, PIZZ); note("pizz", t + 2 * bt, bt, tones[0] - 12 + (7 if i % 2 else 0), 60, PIZZ)
    rest = blk % 4 == 3 and i % 8 < 2          # 每隔几段让上面的拨弦疏两小节（不整个停：只剩低音的话手机上等于没声）
    if True:
        for k, ix in enumerate(pat):
            if ix is None or (rest and k % 2 == 1): continue
            note("pizz", t + k * bt / 2 + rng.uniform(0, 0.008), bt * 0.45, tones[ix] + 12, 56 + (8 if k % 4 == 0 else 0), PIZZ)
            if lift: note("pizz", t + k * bt / 2, bt * 0.4, tones[ix] + 24, 44, MARIM)
    if i % 4 == 3: note("pizz", t + 2 * bt, bt, tones[2] + 24, 48, GLOCK); note("pizz", t + 3 * bt, bt * 1.5, tones[1] + 24, 44, GLOCK)
    if i % 8 == 0 and blk > 0: note("pizz", t, bar, tones[0], 46, HARP); note("pizz", t + 0.06, bar, tones[2], 42, HARP)
    t += bar; i += 1
g1 = CARD[43]; hit(g1["start"] + 0.45, [40, 52, 59, 64, 67, 76], 66, 2.8); note("pizz", g1["start"] + 0.45, 1.0, 52, 70, PIZZ)
bridge(g1, L(44), [52, 59, 64, 67], [57, 62, 65, 69], MARIM)

# ================================================================== 第二幕：「拆零件」的稳节奏
WB_HI, WB_LO, CLAVE, STICK = 76, 77, 75, 37
PROG2 = ["Dm", "Dm", "Bb", "Bb", "Gm", "Gm", "A", "A"]
LAYERS = [("tick", "mar"), ("tick", "bass"), ("tick", "bass", "mar"), ("bass", "mar", "clave"), ("tick", "mar", "clave"), ("tick", "bass", "clave"), ("tick", "bass", "mar", "clave"), ("bass", "clave", "mar")]
bt = 60 / 100; bar = bt * 4
def clock(t0, t1, light=False, pad_only_tick=False, off=0):
    t = t0; i = 0
    while t < t1 - bt:
        blk = i // 4 + off; chord = PROG2[(i + off * 4) % 8]; root = CH[chord][0]; tones = CH[chord][:3]
        lay = ("tick",) if pad_only_tick else (("tick", "bass") if light else LAYERS[blk % len(LAYERS)])
        r = np.random.default_rng(200 + blk)
        if "tick" in lay:
            for k in range(8):
                if pad_only_tick and k not in (0, 4): continue
                if t + k * bt / 2 > t1: break
                note("clock", t + k * bt / 2, 0.1, WB_HI if k % 2 == 0 else WB_LO, (62 if k % 4 == 0 else 40) * (0.7 if light else 1), -1)
        if "clave" in lay:
            for k in ((3, 6) if blk % 2 else (2, 5, 7)): note("clock", t + k * bt / 2, 0.1, CLAVE, 46, -1)
        if "bass" in lay:
            for k, iv in enumerate([0, None, 7, None, 0, 12 if i % 2 else 7, None, 7 if blk % 2 else 12]):
                if iv is not None and t + k * bt / 2 < t1:
                    note("clockb", t + k * bt / 2, bt * 0.45, root - 12 + iv, 66 if k == 0 else 54, PIZZ)
                    note("clockb", t + k * bt / 2, bt * 0.40, root + 12 + iv, 44 if k == 0 else 38, PIZZ)       # 高两个八度轻轻叠一层，手机上才听得出低音在走
        if "mar" in lay:
            mask = r.random(16) < 0.55
            for k in range(16):
                if mask[k] and t + k * bt / 4 < t1: note("clockb", t + k * bt / 4, bt * 0.22, tones[(k * (1 + blk % 3)) % 3] + 12 + (12 if k % 8 == 5 else 0), 42 + 10 * (k % 4 == 0), MARIM)
        t += bar; i += 1
clock(L(44), L(64) - 0.2)
clock(L(64), E(67) - 0.1, pad_only_tick=True, off=3)
clock(L(70), E(76) + 0.1, light=True, off=5)
# 第 64 句起长音铺底；第 68 句前空一拍，问句出口以后再回来
STR = 48
def pad(stem, t0, t1, seq, each, vel=44, prog=STR):
    t = t0; k = 0
    while t < t1 - 1.0:
        d = min(each * 1.04, t1 - t)
        for p in CH[seq[k % len(seq)]][:3]: note(stem, t, d, p + 12, vel, prog)
        note(stem, t, d, CH[seq[k % len(seq)]][0], vel - 6, prog)
        t += each; k += 1
pad("pad2", L(64) - 0.1, E(67) - 0.05, ["Dm", "Bb", "F", "C"], bar * 2)
pad("pad2", L(68) + 0.12, L(72), ["Gm", "Dm", "Bb", "A"], bar * 2, 42)
g2 = CARD[76]; bridge(g2, L(77), [50, 57, 62, 65], [62, 65, 69, 74], 0, 50); hit(g2["start"] + 0.45, [38, 50, 57, 62, 65, 74], 64, 3.0); note("clock", g2["start"] + 0.2, 0.1, WB_HI, 60, -1); note("clock", g2["start"] + 0.2 + bt / 2, 0.1, WB_LO, 46, -1)

# ================================================================== 第三幕
# 77–84：很省的钢琴
t0 = L(77); t1 = L(85) - 0.4; bt = 60 / 72; bar = bt * 4; t = t0; i = 0
SEQ3 = ["Dm", "Bb", "Gm", "A", "F", "C", "Gm", "A"]
while t < t1 - bar * 0.5:
    c = CH[SEQ3[i % 8]]
    note("piano3", t, bar, c[0] - 12, 50, 0); note("piano3", t + 1.5 * bt, bar * 0.6, c[2], 40, 0); note("piano3", t + 2.5 * bt, bar * 0.5, c[1] + 12, 38, 0)
    if i % 2 == 1: note("piano3", t + 3 * bt, bt * 1.2, [81, 79, 77, 76][(i // 2) % 4], 46, 0)
    t += bar; i += 1
pad("pad3", L(77), L(85) - 0.5, ["Dm", "Bb", "Gm", "A"], bar * 2, 30)
# 85–90：轻木管（变戏法的感觉）；88 句后空半拍
CLAR, FLUTE, BSN = 71, 73, 70
bt = 60 / 100; bar = bt * 4
FIG = {"Dm": [62, 65, 69, 65, 62, 65, 69, 72], "A": [61, 64, 69, 64, 61, 64, 67, 69], "Gm": [62, 67, 70, 67, 62, 67, 70, 74], "Bb": [62, 65, 70, 65, 62, 65, 70, 74]}
def winds(t0, t1, thin=False, seq=("Dm", "A", "Dm", "Gm", "Dm", "Bb", "A", "A")):
    t = t0; i = 0
    while t < t1 - bt:
        ch = seq[i % len(seq)]; fig = FIG[ch]
        for k in range(8):
            if t + k * bt / 2 > t1 - 0.05: break
            if thin and (k % 2 == 1 or i % 2 == 1): continue
            if (i % 4 == 3 and k >= 6): continue
            note("winds", t + k * bt / 2, bt * 0.28, fig[k], 60 + 8 * (k % 4 == 0), CLAR)
        for k in (0, 2):
            if t + k * bt < t1 - 0.05: note("winds", t + k * bt, bt * 0.5, CH[ch][0] - (12 if k == 0 else 5), 58, BSN if not thin else PIZZ)
        if i % 2 == 1 and not thin:
            for k, p in enumerate([81, 79, 77] if i % 4 == 1 else [77, 79, 81]):
                if t + (2 + k * 0.5) * bt < t1 - 0.05: note("winds", t + (2 + k * 0.5) * bt, bt * 0.4, p, 52, FLUTE)
        t += bar; i += 1
winds(L(85), E(88) - 0.05)
winds(L(89), L(91) + 0.25, seq=("Gm", "A", "Dm", "Bb", "Gm", "A", "Dm", "Dm"))      # 一直吹到「AI 也一样」开口，中间那一秒的气口里不断
winds(L(91) + 0.2, L(97) - 0.6, thin=True)
# 97 句起转低：大提琴、低音提琴长音
CELLO, CB = 42, 43
t = L(97) - 0.3; k = 0; each = 4.2
while t < E(101) - 0.5:
    p = [50, 48, 46, 45, 43, 45][k % 6]; d = min(each * 1.05, E(101) + 0.6 - t)
    note("low3", t, d, p, 58, CELLO); note("low3", t, d, p - 12, 50, CB)
    if k % 2 == 0: note("low3", t + each / 2, each * 0.6, p + 7, 40, CELLO)
    note("piano3", t + 0.05, 3.0, p - 12, 40, 0)
    t += each; k += 1
g3 = CARD[101]; hit(g3["start"] + 0.45, [33, 45, 52, 57, 60, 64], 60, 3.0)
for i, p in enumerate([45, 52, 57, 60]): note("cardpad", g3["start"] + 0.40 + 0.05 * i, L(102) + 0.8 - g3["start"] - 0.4, p, 50, 48)
for i, p in enumerate([57, 64]): note("cardpad", g3["start"] + 1.5, L(102) + 0.8 - g3["start"] - 1.5, p, 48, 48)

# ================================================================== 第四幕：电子音色，压低
elec = np.zeros((N, 2), np.float32)
bt = 60 / 90; s16 = bt / 4; bar = bt * 4
t4a, t4b, t4c, t4d = L(102), L(113), L(119), E(121)
SEQ4 = [[50, 57, 62], [46, 53, 58], [43, 50, 55], [45, 52, 57]]
drone(elec, g3["start"] + 0.5, t4a + 1.6, [50, 57, 62], 0.05, 520, fin=1.4, fout=1.4)      # 铺底从金句卡底下就进来，卡上不留空
for i, p in enumerate([62, 69, 74, 77]): tone(elec, t4a - 1.25 + i * 0.3, 0.5, M2F(p), 0.034 + 0.004 * i, "tri", [-0.5, 0.5][i % 2], 0.004, 0.16, 2000)
t = t4a; k = 0
while t < t4c - 1:
    d = min(bar * 4 + 1.5, t4c - t + 0.6); drone(elec, t, t + d, SEQ4[k % 4], 0.055, 460 if k % 2 == 0 else 560); t += bar * 4; k += 1
# 脉冲：八分音符的小点，每四小节换一种走法
PUL = [[0, None, 1, None, 2, None, 1, 0], [0, 0, None, 2, None, 1, None, 2], [None, 1, 0, None, 2, 2, None, 1], [0, None, None, 1, 2, None, 0, None]]
t = L(103); i = 0
while t < t4b - bt:
    ch = SEQ4[(int((t - t4a) / (bar * 4))) % 4]; pat = PUL[(i // 4) % 4]
    for k, ix in enumerate(pat):
        if ix is None: continue
        tone(elec, t + k * bt / 2, 0.42, M2F(ch[ix] + 12), 0.050 if k % 4 == 0 else 0.036, "tri", 0.25 * math.sin(i + k), 0.004, 0.11, 1800)
    t += bar; i += 1
# 107–112：「打开模型看」，高处零星的亮点
r4 = np.random.default_rng(107); t = L(107)
while t < E(112):
    tone(elec, t, 0.9, M2F(r4.choice([74, 77, 81, 84, 86, 89])), 0.016, "sine", r4.uniform(-0.8, 0.8), 0.003, 0.22); t += r4.uniform(0.35, 1.3)
# 113–118：两组节奏交错（左三右四）
t = t4b; i = 0
while t < t4c - 0.3:
    ch = SEQ4[(int((t - t4a) / (bar * 4))) % 4]
    if i % 3 == 0: tone(elec, t, 0.3, M2F(ch[2] + 12), 0.046, "tri", -0.75, 0.003, 0.09, 2200)
    if i % 4 == 0: tone(elec, t, 0.3, M2F(ch[0] + 24), 0.042, "sq", 0.75, 0.003, 0.08, 1700)
    if i % 16 == 0: tone(elec, t, 0.5, M2F(ch[0]), 0.07, "sine", 0, 0.004, 0.16)
    t += s16; i += 1
c = int(t4c * SR); fo = int(0.5 * SR); elec[c - fo:c] *= np.linspace(1, 0, fo)[:, None]; elec[c:] = 0
# 119–121：只留一个长低音（带二、三次谐波，手机上也听得见）
a, b = int((t4c - 0.3) * SR), int((L(122) + 1.6) * SR); tt = np.arange(b - a) / SR      # 长低音一直托到金句卡结束，钢琴进来以后才松手
w = sum(np.sin(2 * np.pi * 73.42 * h * tt) * g for h, g in ((1, 0.5), (2, 0.5), (3, 0.24), (4, 0.16), (5, 0.07), (6, 0.08), (8, 0.04))) * 0.085 * (0.85 + 0.15 * np.sin(2 * np.pi * 0.11 * tt))
fi = int(1.2 * SR); fo = int(1.8 * SR); w[:fi] *= np.linspace(0, 1, fi); w[-fo:] *= np.linspace(1, 0, fo) ** 1.5
elec[a:b, 0] += w; elec[a:b, 1] += w

# ================================================================== 落点：钢琴带着开场动机回来，没有底噪
g4 = CARD[121]
for i, p in enumerate([50, 57, 62, 65, 69]): note("endpiano", g4["start"] + 0.5 + i * 0.5, 3.2 - i * 0.4, p, 46 + 3 * i, 0)      # 金句卡底下钢琴先一个一个音走进来，接上开场动机
t0 = L(122) - 0.1; tl = L(133) + 0.15
nb = max(8, int(round((tl - t0) / 3.0)))            # 最后一小节的和弦落在第 133 句开头
bar_e = (tl - t0) / nb; beat_e = bar_e / 3
END_PH = [PH_A, PH_B, PH_A2, PH_A]
bars = []
for i in range(nb):
    ph = END_PH[(i // 8) % 4]; bars.append(ph[i % 8])
for i, (chord, mel) in enumerate(bars):
    t = t0 + i * bar_e; root = CH[chord][0]; first = i < 4
    note("endpiano", t, beat_e * 2.4, root - 12, 56, 0)
    if not first:
        for k in (1, 2):
            for p in CH[chord][:3]: note("endpiano", t + k * beat_e, beat_e * 0.9, p, 34, 0)
    for p, b_, d in mel: note("endpiano", t + b_ * beat_e + rng.uniform(0, 0.012), d * beat_e, p, 66 if b_ == 0 else 56, 0)
# 收：不落回主和弦的三音，停在空五度加一个九音上（问题还开着），尾音一直留到片尾
for j, p in enumerate([38, 45, 50, 57, 64, 69]): note("endpiano", tl + j * 0.05, 9.0, p, 54 - j * 2, 0)
note("endpiano", E(133) + 0.35, 7.0, 76, 50, 0)

# ================================================================== 渲染、处理、合成
print("render stems …")
import gc
def R(k): return render(k)
def cutgap(x, t_a, t_b, fo_s):
    c = int(t_a * SR); fo = int(fo_s * SR); x[c - fo:c] *= np.linspace(1, 0, fo, dtype=np.float32)[:, None]; x[c:int(t_b * SR)] = 0; return x
old = verb(old_record(R("oldpiano")) * 1.25, 0.25, 0.10)
ck = crackle(0.0, t_stop + 0.1) * env([(0, 1.0), (L(9), 1.0), (L(9) + 6, 0.7), (t_stop - 0.1, 0.7), (t_stop + 0.1, 0)])
# 唱针落下
r0 = np.random.default_rng(1); nd = int(0.16 * SR); drop = filt(r0.normal(0, 1, nd), 150, 2500) * np.exp(-np.arange(nd) / SR / 0.035) * 0.16
ck[int(0.03 * SR):int(0.03 * SR) + nd] += drop[:, None]
cut = env([(0, 1), (t_stop - 0.05, 1), (t_stop + 0.12, 0), (TOTAL, 0)])
bed = (old + ck) * cut; del old, ck; gc.collect()
def add(x, g=1.0):
    global bed
    bed += x * np.float32(g); del x; gc.collect()
add(verb(filt(R("coldpad"), 500), 0.8, 0.35) * cut, 0.55)
add(verb(filt(elec0, 110, 5000), 0.7, 0.25)); del elec0
add(verb(R("hits"), 0.75, 0.30), 0.9)
add(verb(filt(R("cardpad"), 200, 5000), 0.85, 0.4), 0.75); add(verb(filt(R("cardpick"), 150), 0.6, 0.25), 0.9)
add(verb(filt(R("pizz"), 110), 0.45, 0.16), 0.95)
add(verb(R("clock"), 0.35, 0.12), 0.55); add(verb(filt(R("clockb"), 100), 0.4, 0.14), 0.85)
add(cutgap(verb(filt(R("pad2"), 180, 5000), 0.85, 0.4), E(67) - 0.02, L(68) + 0.08, 0.14), 0.6)      # 第 68 句前空一拍
add(verb(filt(R("piano3"), 120, 4200), 0.7, 0.3), 0.9); add(verb(filt(R("pad3"), 200, 4000), 0.85, 0.4), 0.45)
add(cutgap(verb(filt(R("winds"), 150), 0.5, 0.2), E(88) + 0.02, L(89) - 0.02, 0.05), 0.9)           # 88 句后空半拍
add(verb(filt(R("low3"), 80, 3500), 0.75, 0.3), 0.95)
add(verb(filt(elec, 60, 6000), 0.7, 0.28)); del elec
add(verb(filt(R("endpiano"), 90), 0.8, 0.34), 1.05)
bed = np.clip(bed, -1, 1)
sf.write(f"{WORK}/build/bed.wav", bed[:int(TOTAL * SR)].astype(np.float32), SR, subtype="PCM_24")

# 自查：每段的响度，以及有没有超过 1.2 秒的空洞（规定要空的地方除外）
def db(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
secs = [("开场·老唱片", 0.5, L(9)), ("开场·变冷", L(9), t_stop), ("第17句（应为静）", L(17), E(17)), ("18–24", L(18), t_cut), ("第一幕", L(25), L(40)), ("第一幕·提一下", L(40), E(43)),
        ("第二幕·节奏", L(44), L(64)), ("第二幕·长音", L(64), E(67)), ("第二幕·收", L(70), E(76)), ("第三幕·钢琴", L(77), L(85)), ("第三幕·木管", L(85), E(90)),
        ("第三幕·转低", L(97), E(101)), ("第四幕·脉冲", L(103), L(113)), ("第四幕·交错", L(113), L(119)), ("第四幕·长低音", L(119), E(121)), ("落点", L(122), T_OUT)]
for nm, a, b in secs: print(f"  {nm:14s} {a:7.1f}–{b:7.1f}  {db(bed[int(a * SR):int(b * SR)].mean(1)):6.1f} dB")
hop = int(0.1 * SR); e = np.array([db(bed[i:i + hop].mean(1)) for i in range(0, int(T_OUT * SR), hop)]); quiet = e < -62
i = 0; holes = []
while i < len(quiet):
    if quiet[i]:
        j = i
        while j < len(quiet) and quiet[j]: j += 1
        if (j - i) * 0.1 >= 1.2: holes.append((round(i * 0.1, 1), round(j * 0.1, 1)))
        i = j
    else: i += 1
print("  静段（≥1.2 秒）:", holes)
print("bed ok", round(TOTAL, 1))
