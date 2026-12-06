# -*- coding: utf-8 -*-
"""混音：人声 + 配乐 + 固定片尾。
  python mix.py   →  $WORK/build/master.wav（-15 LUFS，真峰值 ≤ -2 dBTP）、music_stem.wav、voice_stem.wav、mix_report.json
做法按交接资料《配乐方法》第 144 行：手机频段里配乐比人声低约 10 dB（各段略有出入，保留段落之间的起伏），
说话时再闪避 3 dB，人声核心频段（300 Hz–3.5 kHz）再让 4 dB；句间不到一秒的气口不放回来，卡片和长停顿才放回来。
增益先按「段」定；然后逐句核一遍：哪一句底乐掉到人声以下 10.5 dB 开外（配器疏的地方），就把那一句推回来，最多推 6 dB；
压得太近（不到 9 dB）就收一点。交接资料 music_qc.py 的标准是手机频段里 音乐−人声 在 −12…−6 dB；独立审片要的是「低 10 dB 左右」，两头都照顾到就是 −10.5…−9。
手机频段合格还不够：铺底的长低音在手机上听不见，在耳机里却很满。所以再按全频段核一遍，全频段里配乐离人声不到 8.5 dB 的句子，只把 250 Hz 以下那一截压下去。
片名卡、金句卡这几处没有人声的长空档另外核：空档里的配乐不能比前一句的人声峰低 10 dB 以上，否则听着像片子完了。"""
import os, json, subprocess
import numpy as np, soundfile as sf
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, sosfilt, sosfiltfilt

WORK = os.environ.get("WORK", "/home/user/work"); B = f"{WORK}/build"
SR = 48000
OUTRO = f"{WORK}/handoff/pipe/pipeline/ref/outro_v1.wav"
tm = json.load(open(f"{B}/timings.json")); rows = tm["lines"]; ROW = {r["n"]: r for r in rows}
t_out, total = tm["t_out"], tm["total"]; N = int(total * SR)
def L(n): return ROW[n]["start"]
def E(n): return ROW[n]["end"]

# 各段：配乐在手机频段里比人声低多少（dB）
SEC = [("开场·老唱片", 1, 8, -10.0), ("开场·变冷", 9, 16, -11.5), ("换了对象", 17, 24, -13.0), ("第一幕·拨弦", 25, 39, -11.0), ("第一幕·提一下", 40, 43, -10.0),
       ("第二幕·拆零件", 44, 63, -11.0), ("第二幕·长音", 64, 69, -11.5), ("第二幕·收", 70, 76, -11.5), ("第三幕·钢琴", 77, 84, -12.0), ("第三幕·木管", 85, 90, -10.0),
       ("第三幕·AI 也一样", 91, 96, -12.0), ("第三幕·转低", 97, 101, -11.0), ("第四幕·电子", 102, 112, -12.0), ("第四幕·交错", 113, 118, -11.0), ("第四幕·长低音", 119, 121, -12.0),
       ("落点", 122, 133, -10.0)]

_HP = butter(2, 250, btype="high", fs=SR, output="sos"); _LP = butter(2, 7500, btype="low", fs=SR, output="sos")
def band(x): return sosfilt(_LP, sosfilt(_HP, sosfilt(_HP, x)))      # 和 music_qc.py 的「手机外放」滤波一样：250 Hz 高通两遍 + 7.5 kHz 低通
def rms(x): return float(np.sqrt(np.mean(np.square(x, dtype=np.float64)) + 1e-12))
def dB(x): return 20 * np.log10(x + 1e-12)

v, sr = sf.read(f"{B}/voice.wav", dtype="float32"); assert sr == SR; v = v if v.ndim == 1 else v.mean(1)
voice = np.zeros(N, np.float32); voice[:min(N, len(v))] = v[:N]
bed, _ = sf.read(f"{B}/bed.wav", dtype="float32"); out_, _ = sf.read(OUTRO, dtype="float32")
def lowcut(x):      # 手机放不出超低频：压一压，留一点暖
    return (0.8 * sosfilt(butter(2, 120, btype="high", fs=SR, output="sos"), x, axis=0) + 0.2 * x).astype(np.float32)
bed = lowcut(bed); out_ = lowcut(out_)
mus = np.zeros((N, 2), np.float32); n = min(len(bed), N); mus[:n] = bed[:n]; del bed

# 说话的地方
m = np.zeros(N, np.float32)
for k, r in enumerate(rows):
    e = r["end"]
    if k + 1 < len(rows) and rows[k + 1]["start"] - e < 1.05: e = rows[k + 1]["start"]      # 句与句之间不到一秒的气口，配乐不抬（不然一句一起伏）；卡片、长停顿才放回来
    m[int(r["start"] * SR):int(e * SR)] = 1
m = uniform_filter1d(m, int(0.25 * SR), mode="constant")
i0 = int(t_out * SR); m[i0:] = 0

# 人声核心频段再让 4 dB（零相位分频，分出来的两半加回去等于原信号）
mid = sosfiltfilt(butter(2, [300, 3500], btype="band", fs=SR, output="sos"), mus, axis=0).astype(np.float32)
mus = (mus - mid) + mid * (10 ** (-4.0 * m / 20))[:, None]; del mid
mus *= (10 ** (-3.0 * m / 20))[:, None]

# 每段一个增益
vB = band(voice); mB = band(mus.mean(1))
pts = []; rep = []
for name, a, b, tgt in SEC:
    ln = [ROW[k] for k in range(a, b + 1) if k in ROW]
    vv = np.concatenate([vB[int(r["start"] * SR):int(r["end"] * SR)] for r in ln]); mm = np.concatenate([mB[int(r["start"] * SR):int(r["end"] * SR)] for r in ln])
    g = tgt - (dB(rms(mm)) - dB(rms(vv))); rep.append([name, a, b, tgt, round(g, 1)])
    pts.append((ln[0]["start"], ln[-1]["end"], g))
gs = np.array([p[2] for p in pts]); gmed = float(np.median(gs)); gs = np.clip(gs, gmed - 7, gmed + 7)
tt = np.arange(N, dtype=np.float32) / SR; xs = [0.0]; ys = [gs[0]]
for (a, b, _), g in zip(pts, gs): xs += [a + 0.3, b - 0.3]; ys += [g, g]
xs += [total]; ys += [gs[-1]]
gdb = uniform_filter1d(np.interp(tt, xs, ys).astype(np.float32), int(0.6 * SR), mode="nearest")
mus *= (10 ** (gdb / 20))[:, None]

# 两个标准互相牵扯（收了低音，手机频段会掉一点；逐句推回来，低音又上去一点），所以来回做两遍
ride_all = []; low_all = []
for _it in range(2):
    # 全频段再核一遍：低音太满的句子，只收 250 Hz 以下
    FULL_MAX = -8.5
    _F = butter(2, [70, 12000], btype="band", fs=SR, output="sos")
    low = sosfiltfilt(butter(2, 250, btype="low", fs=SR, output="sos"), mus, axis=0).astype(np.float32); mus -= low
    vF = sosfilt(_F, voice); lF = sosfilt(_F, low.mean(1)); hF = sosfilt(_F, mus.mean(1))
    xs = [0.0]; ys = [0.0]; lowcuts = []
    for r in rows:
        a, b = int(r["start"] * SR), int(r["end"] * SR); pv = rms(vF[a:b]) ** 2; pl = rms(lF[a:b]) ** 2; ph = rms(hF[a:b]) ** 2
        lim = pv * 10 ** (FULL_MAX / 10); c = 0.0
        if pl + ph > lim and pl > 1e-10: c = max(-12.0, 10 * np.log10(max(lim - ph, 1e-12) / pl)); c = min(c, 0.0)
        xs += [r["start"] - 0.04, r["end"] + 0.04]; ys += [c, c]
        if c < -0.3: lowcuts.append((r["n"], round(10 * np.log10((pl + ph) / pv), 1), round(c, 1)))
    xs += [total]; ys += [ys[-1]]
    mus += low * (10 ** (np.interp(tt, xs, ys).astype(np.float32) / 20))[:, None]; del low, vF, lF, hF

    # 逐句微调 + 卡片空档
    LOW_SECS = {k for nm, a, b, tgt in SEC if tgt <= -12 for k in range(a, b + 1)}      # 本来就要压低的段，下限放宽一点
    HI_ = -9.0
    mB = band(mus.mean(1)); xs = [0.0]; ys = [0.0]; ride = []
    def env300(x, a, b):      # 0.3 秒窗的电平（dB），每 0.05 秒一个点
        w = int(0.3 * SR); h = int(0.05 * SR); x2 = np.square(x[max(0, a - w // 2):b + w // 2], dtype=np.float64); c = np.concatenate([[0.0], np.cumsum(x2)])
        i = np.arange(0, max(1, len(x2) - w), h); return 10 * np.log10((c[i + w] - c[i]) / w + 1e-12)
    for k, r in enumerate(rows):
        a, b = int(r["start"] * SR), int(r["end"] * SR); d = dB(rms(mB[a:b])) - dB(rms(vB[a:b])); lo = -10.5
        c = 0.0 if d < -40 else (min(lo - d, 6.0) if d < lo else (max(HI_ - d, -4.0) if d > HI_ else 0.0))      # d < -40：规定要静的那一句，不动
        xs += [r["start"] - 0.04, r["end"] + 0.04]; ys += [c, c]
        if abs(c) > 0.05: ride.append((r["n"], round(d, 1), round(c, 1)))
        if k + 1 < len(rows) and rows[k + 1]["start"] - r["end"] >= 1.0:      # 卡片
            g0, g1 = r["end"], rows[k + 1]["start"]
            hit = float(env300(vB + mB, int((g0 - 1.5) * SR), int((g0 + 0.1) * SR)).max()); lvl = float(np.median(env300(mB, int((g0 + 0.15) * SR), int((g1 - 0.05) * SR))))
            cg = float(np.clip(hit - lvl - 9.0, 0, 7.0)); xs += [g0 + 0.3, g1 - 0.3]; ys += [cg, cg]; ride.append((f"卡片@{g0:.1f}", round(hit - lvl, 1), round(cg, 1)))
    xs += [total]; ys += [0.0]
    mus *= (10 ** (np.interp(tt, xs, ys).astype(np.float32) / 20))[:, None]; del mB
    ride_all += ride; low_all += lowcuts
ride = ride_all; lowcuts = low_all

# 落点钢琴的尾音留进片尾：配乐在片尾前 2.6 秒里慢慢退，片尾标准声进来
f = int(2.6 * SR); e = min(N, i0 + f); mus[i0:e] *= np.linspace(1, 0, f, dtype=np.float32)[:e - i0, None] ** 1.5; mus[e:] = 0
k = min(len(out_), N - i0); mus[i0:i0 + k] += out_[:k]

# 逐句核对：配乐离人声多远
mB = band(mus.mean(1)); per = []
for r in rows:
    a, b = int(r["start"] * SR), int(r["end"] * SR); per.append((r["n"], round(dB(rms(mB[a:b])) - dB(rms(vB[a:b])), 1)))
near = [p for p in per if p[1] > -7.0]; far = [p for p in per if p[1] < -12.0]

mix = mus + voice[:, None]
pk = float(np.abs(mix).max()); mix /= max(1.0, pk * 1.05)
sf.write(f"{B}/music_stem.wav", mus, SR, subtype="PCM_24"); sf.write(f"{B}/voice_stem.wav", np.repeat(voice[:, None], 2, 1), SR, subtype="PCM_24")
sf.write(f"{B}/premix.wav", mix, SR, subtype="PCM_24")

def measure(p, I=-15, TP=-2.6):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", f"loudnorm=I={I}:TP={TP}:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    return json.loads(r[r.rindex("{"):r.rindex("}") + 1])
j = measure(f"{B}/premix.wav")
gain = -15.0 - float(j["input_i"]); tp_after = float(j["input_tp"]) + gain
# 先线性拉到 -15 LUFS；峰值超了就用限幅器收住（只动最尖的那几下），再量一遍
af = f"volume={gain:.2f}dB"
if tp_after > -2.6: af += ",alimiter=limit=-3.2dB:attack=3:release=60:level=disabled"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{B}/premix.wav", "-af", af + ",aresample=48000", "-c:a", "pcm_s24le", f"{B}/master.wav"], check=True)
j2 = measure(f"{B}/master.wav")
if abs(float(j2["input_i"]) + 15) > 0.3:      # 限幅吃掉了一点响度，补回来
    g2 = -15.0 - float(j2["input_i"])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{B}/master.wav", "-af", f"volume={g2:.2f}dB,alimiter=limit=-2.8dB:attack=3:release=60:level=disabled,aresample=48000", "-c:a", "pcm_s24le", f"{B}/master2.wav"], check=True)
    os.replace(f"{B}/master2.wav", f"{B}/master.wav"); j2 = measure(f"{B}/master.wav")
out = {"sections": rep, "gain_median_dB": round(gmed, 1), "premix": {"I": j["input_i"], "TP": j["input_tp"]}, "master": {"I": j2["input_i"], "TP": j2["input_tp"], "LRA": j2["input_lra"]},
       "music_minus_voice_per_line": per, "near(>-7)": near, "far(<-12)": far, "ride": ride, "lowcut": lowcuts, "total": total}
json.dump(out, open(f"{B}/mix_report.json", "w"), ensure_ascii=False, indent=1)
for r in rep: print("  %-12s 句 %3d–%3d 目标 %5.1f 增益 %5.1f" % tuple(r))
print("逐句微调（句号，原距离，推多少 dB）:", [(a, float(b), float(c)) for a, b, c in ride]); print("低音收了的句子（句号，全频段原距离，250Hz 以下收多少 dB）:", [(a, float(b), float(c)) for a, b, c in lowcuts]); print("太近(>-7):", near); print("太远(<-12):", far)
print("master I=%s LUFS, TP=%s dBTP, LRA=%s, total=%.2f s" % (j2["input_i"], j2["input_tp"], j2["input_lra"], total))
