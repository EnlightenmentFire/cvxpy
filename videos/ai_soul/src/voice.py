# -*- coding: utf-8 -*-
"""Qwen3-TTS-12Hz-1.7B-Base 克隆 seed-33 纪录片男声，逐句合成 + ASR 回读 + 音高检查。
用法：
  python voice.py gen [句号 ...]      # 不带句号 = 所有没过的句子
  python voice.py try 名字 "文本"     # 试一句，存 voice/try_名字.wav
环境变量 WORK 指向工作目录（模型、输出）。"""
import os, sys, json, time, re, hashlib
import numpy as np, torch, soundfile as sf
WORK = os.environ.get("WORK", "/home/user/work")
sys.path.insert(0, WORK); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asr import asr
from lines import LINES, speak
from pypinyin import lazy_pinyin
import parselmouth

REF = f"{WORK}/handoff/pipe/pipeline/ref/seed33_short.wav"
REF_TEXT = "一九零六年，英国普利茅斯的一个牲畜展览会上，有人办了一场猜牛重量的比赛。"
SEEDS = [33, 34, 35, 36, 37, 38, 39, 40]
OUT = f"{WORK}/voice"; META = f"{OUT}/meta.json"

def norm(s):
    """比对用：汉字转拼音；拉丁字母一个字母一个 token（ASR 把 AI 写成「a i」不算错）；阿拉伯数字当成汉字数字。"""
    s = s.lower().replace("〇", "零")
    toks = []
    for m in re.finditer(r"[a-z]|[0-9]|[一-鿿]", s):
        g = m.group(0)
        if g.isdigit(): g = "零一二三四五六七八九"[int(g)]
        toks.append(g if re.match(r"[a-z]", g) else lazy_pinyin(g)[0])
    return toks

def edit(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1]

def f0med(w, sr):
    s = parselmouth.Sound(w.astype(np.float64), sr)
    f = s.to_pitch(pitch_floor=60, pitch_ceiling=300).selected_array["frequency"]
    f = f[f > 0]
    return float(np.median(f)) if len(f) else 0.0

_m = None; _p = None
def model():
    global _m, _p
    if _m is None:
        from qwen_tts import Qwen3TTSModel
        torch.set_num_threads(int(os.environ.get("TTS_THREADS", "4")))
        _m = Qwen3TTSModel.from_pretrained(f"{WORK}/models/qwen3tts_base", device_map="cpu", dtype=torch.bfloat16)  # CPU 有 AMX-BF16，比 float32 快两倍多、省一半内存
        _p = _m.create_voice_clone_prompt(ref_audio=REF, ref_text=REF_TEXT)
    return _m, _p

def synth(text, seed):
    m, p = model()
    torch.manual_seed(seed); np.random.seed(seed)
    wavs, sr = m.generate_voice_clone(text=text, language="Chinese", voice_clone_prompt=p)
    return wavs[0].astype(np.float32), sr

def score(text, w, sr):
    hyp = asr(w, sr)
    r, h = norm(text), norm(hyp)
    err = edit(r, h)
    f0 = f0med(w, sr)
    cps = len([t for t in r]) / (len(w) / sr)
    return dict(hyp=hyp, err=err, n=len(r), f0=round(f0, 1), dur=round(len(w) / sr, 2), cps=round(cps, 2))

def gen(nums):
    meta = json.load(open(META)) if os.path.exists(META) else {}
    for n, act, sub in LINES:
        text = speak(n, sub); key = hashlib.md5(text.encode()).hexdigest()[:10]
        k = str(n)
        if nums and n not in nums: continue
        if not nums and meta.get(k, {}).get("key") == key and meta[k].get("ok"): continue
        best = None; t0 = time.time()
        for seed in SEEDS:
            w, sr = synth(text, seed)
            sc = score(text, w, sr); sc["seed"] = seed
            f0ok = 82 <= sc["f0"] <= 108
            cpsok = 2.6 <= sc["cps"] <= 5.6
            sc["ok"] = bool(sc["err"] == 0 and f0ok and cpsok)
            rank = (sc["err"], 0 if f0ok else 1, 0 if cpsok else 1)
            if best is None or rank < best[0]: best = (rank, sc, w, sr)
            if sc["ok"]: break
            print(f"  L{n:03d} seed{seed} err={sc['err']} f0={sc['f0']} cps={sc['cps']} hyp={sc['hyp']}", flush=True)
        _, sc, w, sr = best
        sf.write(f"{OUT}/L{n:03d}.wav", w, sr)
        sc.update(key=key, text=text, sub=sub)
        meta[k] = sc
        json.dump(meta, open(META, "w"), ensure_ascii=False, indent=1)
        print(f"L{n:03d} {'OK ' if sc['ok'] else 'CHK'} seed{sc['seed']} err={sc['err']}/{sc['n']} f0={sc['f0']} dur={sc['dur']} cps={sc['cps']} t={time.time()-t0:.0f}s | {sc['hyp']}", flush=True)

if __name__ == "__main__":
    if sys.argv[1] == "gen":
        gen([int(x) for x in sys.argv[2:]])
    elif sys.argv[1] == "try":
        name, text = sys.argv[2], sys.argv[3]
        seed = int(sys.argv[4]) if len(sys.argv) > 4 else 33
        w, sr = synth(text, seed); sf.write(f"{OUT}/try_{name}.wav", w, sr)
        print(name, score(text, w, sr), flush=True)
