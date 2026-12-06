# -*- coding: utf-8 -*-
"""混音：人声 + 配乐 + 固定片尾。
  python mix.py   →  $WORK/build/master.wav（-15 LUFS，真峰值 ≤ -2 dBTP）、music_stem.wav、voice_stem.wav、mix_report.json
做法按交接资料《配乐方法》第 144 行：手机频段里配乐比人声低约 10 dB（各段略有出入，保留段落之间的起伏），
说话时再闪避 3 dB，人声核心频段（300 Hz–3.5 kHz）再让 4 dB，句与句之间的空里音乐回来。
增益按「段」定，不按句推，免得配乐一句一句地忽大忽小。"""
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

def band(x): return sosfilt(butter(4, [250, 7500], btype="band", fs=SR, output="sos"), x)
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
for r in rows: m[int(r["start"] * SR):int(r["end"] * SR)] = 1
m = uniform_filter1d(m, int(0.18 * SR), mode="constant")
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

# 落点钢琴的尾音留进片尾：配乐在片尾前 2.6 秒里慢慢退，片尾标准声进来
f = int(2.6 * SR); e = min(N, i0 + f); mus[i0:e] *= np.linspace(1, 0, f, dtype=np.float32)[:e - i0, None] ** 1.5; mus[e:] = 0
k = min(len(out_), N - i0); mus[i0:i0 + k] += out_[:k]

# 逐句核对：配乐离人声多远
mB = band(mus.mean(1)); per = []
for r in rows:
    a, b = int(r["start"] * SR), int(r["end"] * SR); per.append((r["n"], round(dB(rms(mB[a:b])) - dB(rms(vB[a:b])), 1)))
near = [p for p in per if p[1] > -7.5]; far = [p for p in per if p[1] < -20]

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
       "music_minus_voice_per_line": per, "near(>-7.5)": near, "far(<-20)": far, "total": total}
json.dump(out, open(f"{B}/mix_report.json", "w"), ensure_ascii=False, indent=1)
for r in rep: print("  %-12s 句 %3d–%3d 目标 %5.1f 增益 %5.1f" % tuple(r))
print("太近:", near); print("太远:", far)
print("master I=%s LUFS, TP=%s dBTP, LRA=%s, total=%.2f s" % (j2["input_i"], j2["input_tp"], j2["input_lra"], total))
