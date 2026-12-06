# -*- coding: utf-8 -*-
"""门禁 3 自检 + 给独立审片模型准备的材料。
  python qc.py gate3 final.mp4   →  $WORK/qc/gate3.json、最密画面的 360 宽灰度联系表
  python qc.py pack  final.mp4   →  $WORK/review/：带时间戳的 ASR 转写、每 3 秒一帧的联系表、分段响度曲线
ASR 用 SenseVoice（sherpa-onnx），和配音回读用的是同一个模型。"""
import os, sys, re, json, subprocess, glob, shutil
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter

WORK = os.environ.get("WORK", "/home/user/work"); B = f"{WORK}/build"
tm = json.load(open(f"{B}/timings.json")); rows = tm["lines"]; ROW = {r["n"]: r for r in rows}
FONT = f"{WORK}/fonts/NotoSansSC-Medium.otf"
def norm(s): return re.sub(r"[^0-9a-z一-鿿]", "", s.lower())
def run(*a): return subprocess.run(list(a), capture_output=True, text=True)
_rec = None
def rec():
    global _rec
    if _rec is None:
        import sherpa_onnx
        m = f"{WORK}/models/sensevoice"
        _rec = sherpa_onnx.OfflineRecognizer.from_sense_voice(model=f"{m}/model.int8.onnx", tokens=f"{m}/tokens.txt", num_threads=3, use_itn=False, language="zh")
    return _rec
def asr_tokens(a, sr):
    s = rec().create_stream(); s.accept_waveform(sr, a); rec().decode_stream(s)
    return [(tok, t) for tok, t in zip(s.result.tokens, s.result.timestamps) if norm(tok)]
def audio16(mp4, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-vn", "-ac", "1", "-ar", "16000", out], check=True)
    return sf.read(out, dtype="float32")
def probe(mp4):
    j = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", mp4).stdout)
    v = [s for s in j["streams"] if s["codec_type"] == "video"][0]; a = [s for s in j["streams"] if s["codec_type"] == "audio"][0]
    return dict(width=v["width"], height=v["height"], fps=v["r_frame_rate"], vcodec=v["codec_name"], acodec=a["codec_name"], asr=a["sample_rate"],
                duration=float(j["format"]["duration"]), size_mb=round(os.path.getsize(mp4) / 1e6, 2))
def loud(mp4):
    r = run("ffmpeg", "-hide_banner", "-nostats", "-i", mp4, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-").stderr
    tail = r[r.rindex("Summary:"):]
    return dict(I=float(re.search(r"I:\s+(-?[\d.]+) LUFS", tail).group(1)), LRA=float(re.search(r"LRA:\s+(-?[\d.]+) LU", tail).group(1)),
                TP=float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail).group(1)))

def gate3(mp4):
    Q = f"{WORK}/qc"; shutil.rmtree(Q, ignore_errors=True); os.makedirs(Q)
    out = {"file": mp4}; p = probe(mp4); out["probe"] = p
    out["规格"] = {"1080x1920": p["width"] == 1080 and p["height"] == 1920, "30fps": p["fps"] in ("30/1", "30"), "小于100MB": p["size_mb"] < 100,
                 "时长": round(p["duration"], 2), "片尾4秒": abs(p["duration"] - tm["total"]) < 0.15}
    a, sr = audio16(mp4, f"{Q}/a16.wav")
    # 1. 半秒内有声音
    hop = sr // 100; e = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, sr * 2, hop)]); first = next((i * 0.01 for i, v in enumerate(e) if 20 * np.log10(v + 1e-9) > -45), None)
    out["半秒内出声"] = {"第一声(秒)": first, "ok": first is not None and first <= 0.5}
    # 2. 响度、峰值
    l = loud(mp4); out["响度"] = dict(l, ok=abs(l["I"] + 15) <= 0.5 and l["TP"] <= -2.0)
    # 3. 五点 ASR 对时：成片里听到这句话的时间，和时间表（字幕就是照它上的）差多少
    pts = []
    for n in (1, 38, 70, 101, 133):
        r = ROW[n]; t0 = max(0, r["start"] - 1.0); t1 = r["end"] + 0.6; seg = a[int(t0 * sr):int(t1 * sr)]
        toks = asr_tokens(seg, sr); want = norm(r["text"])
        # 找到这句头两个字在转写里的位置
        txt = "".join(norm(t) for t, _ in toks); k = txt.find(want[:2]); tt = None
        if k >= 0:
            c = 0
            for tok, t in toks:
                if c >= k: tt = t0 + t; break
                c += len(norm(tok))
        pts.append({"句": n, "时间表": round(r["start"], 2), "ASR": None if tt is None else round(tt, 2), "差": None if tt is None else round(tt - r["start"], 2), "听到": txt[:24]})
    out["五点对时"] = {"点": pts, "ok": all(p["差"] is not None and abs(p["差"]) < 0.25 for p in pts)}
    # 4. 左上角 300×220 是不是空的；5. 最密的画面缩到 360 宽灰度还看不看得清
    os.makedirs(f"{Q}/tl"); os.makedirs(f"{Q}/f")
    subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", "fps=1/2,crop=300:220:0:0", "-q:v", "2", f"{Q}/tl/%04d.jpg"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", "fps=1/3,scale=360:-1,format=gray", "-q:v", "3", f"{Q}/f/%04d.jpg"], check=True)
    worst = []
    for f in sorted(glob.glob(f"{Q}/tl/*.jpg")):
        g = np.asarray(Image.open(f).convert("L"), dtype=np.float32); sm = np.asarray(Image.open(f).convert("L").filter(ImageFilter.GaussianBlur(6)), dtype=np.float32)
        hi = float((np.abs(g - sm) > 38).mean()); worst.append((hi, float(g.max()), os.path.basename(f)))
    worst.sort(reverse=True)
    out["左上角留空"] = {"最可疑的三帧(细节占比, 最亮值, 文件)": worst[:3], "ok": worst[0][0] < 0.004}
    dens = []
    for f in sorted(glob.glob(f"{Q}/f/*.jpg")):
        g = np.asarray(Image.open(f), dtype=np.float32); d = float(np.abs(np.diff(g, axis=1)).mean() + np.abs(np.diff(g, axis=0)).mean()); dens.append((d, f))
    dens.sort(reverse=True); top = []
    for d, f in dens:
        k = int(os.path.basename(f)[:4])
        if all(abs(k - j) > 3 for j in top): top.append(k)
        if len(top) == 8: break
    sheet = Image.new("L", (360 * 4 + 50, 640 * 2 + 30), 30)
    for i, k in enumerate(top):
        im = Image.open(f"{Q}/f/{k:04d}.jpg"); sheet.paste(im, (10 + (i % 4) * 370, 10 + (i // 4) * 650))
        ImageDraw.Draw(sheet).text((14 + (i % 4) * 370, 12 + (i // 4) * 650), f"{(k - 1) * 3 // 60}:{(k - 1) * 3 % 60:02d}", fill=255, font=ImageFont.truetype(FONT, 20))
    sheet.save(f"{Q}/densest_360_gray.jpg", quality=90)
    out["最密画面"] = {"时间点(秒)": [(k - 1) * 3 for k in top], "联系表": f"{Q}/densest_360_gray.jpg", "ok": "看图判断"}
    Image.open(f"{Q}/tl/{worst[0][2]}").save(f"{Q}/topleft_worst.jpg")
    json.dump(out, open(f"{Q}/gate3.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))

def pack(mp4):
    R = f"{WORK}/review"; shutil.rmtree(R, ignore_errors=True); os.makedirs(f"{R}/f")
    a, sr = audio16(mp4, f"{R}/a16.wav"); T = len(a) / sr
    # —— 带时间戳的转写：在安静处切成十几秒一段再认
    hop = sr // 50; rms = np.sqrt(np.convolve(a ** 2, np.ones(hop) / hop, "same")[::hop] + 1e-12); cuts = [0.0]
    while cuts[-1] + 18 < T:
        lo, hi = int((cuts[-1] + 9) * 50), int((cuts[-1] + 15) * 50); cuts.append((lo + int(np.argmin(rms[lo:hi]))) / 50)
    cuts.append(T); lines = []
    for c0, c1 in zip(cuts, cuts[1:]):
        toks = asr_tokens(a[int(c0 * sr):int(c1 * sr)], sr); cur = []; last = None
        for tok, t in toks:
            if last is not None and t - last > 0.45 and cur: lines.append(cur); cur = []
            cur.append((c0 + t, tok)); last = t
        if cur: lines.append(cur)
    with open(f"{R}/转写_带时间戳.txt", "w") as f:
        f.write("# 成片音轨的机器转写（SenseVoice）。左边是这段开口的时间；停顿超过 0.45 秒就另起一行。同音字、英文名认错是转写的问题，不一定是配音念错。\n")
        for ln in lines: f.write("%d:%05.2f  %s\n" % (ln[0][0] // 60, ln[0][0] % 60, "".join(t for _, t in ln).replace("▁", " ")))
    with open(f"{R}/台词_时间表.txt", "w") as f:
        f.write("# 定稿台词和它在片子里的起止时间（字幕照这个上）。\n")
        for r in rows: f.write("%3d  %d:%05.2f–%d:%05.2f  [%s] %s\n" % (r["n"], r["start"] // 60, r["start"] % 60, r["end"] // 60, r["end"] % 60, r["act"], r["text"]))
        for c in tm["cards"]: f.write("卡 %s  %d:%05.2f–%d:%05.2f  %s\n" % (c["kind"], c["start"] // 60, c["start"] % 60, c["end"] // 60, c["end"] % 60, " ".join(c.get("lines", []))))
    # —— 每 3 秒一帧，12 帧拼一张
    subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", "fps=1/3,scale=405:-1", "-q:v", "3", f"{R}/f/%04d.jpg"], check=True)
    fs = sorted(glob.glob(f"{R}/f/*.jpg")); fnt = ImageFont.truetype(FONT, 22); os.makedirs(f"{R}/frames")
    for s in range(0, len(fs), 12):
        sh = Image.new("RGB", (405 * 6 + 70, 720 * 2 + 30), (20, 20, 20)); d = ImageDraw.Draw(sh)
        for i, f in enumerate(fs[s:s + 12]):
            k = s + i; x, y = 10 + (i % 6) * 415, 10 + (i // 6) * 730; sh.paste(Image.open(f), (x, y))
            d.rectangle((x, y, x + 78, y + 28), fill=(0, 0, 0)); d.text((x + 5, y), f"{k * 3 // 60}:{k * 3 % 60:02d}", fill=(255, 230, 80), font=fnt)
        sh.save(f"{R}/frames/sheet_{s // 12 + 1:02d}_{s * 3 // 60:02d}m{s * 3 % 60:02d}s.jpg", quality=86)
    shutil.rmtree(f"{R}/f")
    # —— 分段响度：人声、配乐、成片，每 3 秒一个短时响度；再按幕汇总
    import pyloudnorm as pyln
    def st(path):
        x, s = sf.read(path, dtype="float32"); m = pyln.Meter(s, block_size=3.0); n = int(len(x) / s // 3); v = []
        for i in range(n):
            try: v.append(m.integrated_loudness(x[i * 3 * s:(i + 1) * 3 * s]))
            except Exception: v.append(-70.0)
        return np.maximum(np.array(v), -70)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-vn", "-ar", "48000", f"{R}/mix.wav"], check=True)
    Lm, Lv, Lb = st(f"{R}/mix.wav"), st(f"{B}/voice_stem.wav"), st(f"{B}/music_stem.wav"); n = min(len(Lm), len(Lv), len(Lb))
    with open(f"{R}/响度曲线_每3秒.csv", "w") as f:
        f.write("时间,成片LUFS,人声LUFS,配乐LUFS,配乐减人声\n")
        for i in range(n): f.write("%d:%02d,%.1f,%.1f,%.1f,%s\n" % (i * 3 // 60, i * 3 % 60, Lm[i], Lv[i], Lb[i], "" if Lv[i] < -45 else "%.1f" % (Lb[i] - Lv[i])))
    with open(f"{R}/响度_分段.txt", "w") as f:
        f.write("# 每一幕：成片、人声、配乐的短时响度中位数（LUFS），配乐比人声低多少，以及这一幕里配乐最响的 3 秒在哪。\n")
        for act in tm["acts"]:
            i0, i1 = int(act["start"] // 3), min(n, int(act["end"] // 3) + 1); v = Lv[i0:i1]; b = Lb[i0:i1]; sp = v > -35
            k = i0 + int(np.argmax(b))
            f.write("%s  %d:%02d–%d:%02d  成片 %.1f  人声 %.1f  配乐 %.1f  说话时配乐比人声低 %.1f dB  配乐最响处 %d:%02d（%.1f）  配乐无声的 3 秒段 %d 个\n" % (
                act["name"], act["start"] // 60, act["start"] % 60, act["end"] // 60, act["end"] % 60, np.median(Lm[i0:i1]), np.median(v[sp]), np.median(b[b > -60]) if (b > -60).any() else -70,
                np.median((v - b)[sp & (b > -60)]) if (sp & (b > -60)).any() else 0, k * 3 // 60, k * 3 % 60, b.max(), int((b <= -60).sum())))
    try:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        from matplotlib import font_manager; fp = font_manager.FontProperties(fname=FONT)
        fig, ax = plt.subplots(figsize=(16, 4.6)); x = np.arange(n) * 3 / 60
        ax.plot(x, Lv[:n], color="#1f4e8c", lw=1.1, label="人声"); ax.plot(x, Lb[:n], color="#c8891a", lw=1.1, label="配乐"); ax.plot(x, Lm[:n], color="#888", lw=0.7, label="成片")
        for act in tm["acts"]: ax.axvline(act["start"] / 60, color="#bbb", lw=0.8); ax.text(act["start"] / 60 + 0.05, -8, act["name"], fontproperties=fp, fontsize=11)
        ax.set_ylim(-60, -5); ax.set_xlabel("分钟", fontproperties=fp); ax.set_ylabel("短时响度 LUFS（3 秒一段）", fontproperties=fp); ax.legend(prop=fp, loc="lower right"); ax.grid(alpha=0.25)
        fig.tight_layout(); fig.savefig(f"{R}/响度曲线.png", dpi=110)
    except Exception as ex: print("no plot:", ex)
    os.remove(f"{R}/a16.wav"); os.remove(f"{R}/mix.wav")
    print("review pack →", R, sorted(os.listdir(R)), len(os.listdir(f"{R}/frames")), "sheets")

if __name__ == "__main__":
    {"gate3": gate3, "pack": pack}[sys.argv[1]](sys.argv[2])
