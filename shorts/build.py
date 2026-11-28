"""에피소드 → 타임라인(spec) + 사운드(wav). 사용: python3 build.py case001"""
import json, sys, wave, numpy as np
import os
HERE = os.path.dirname(os.path.abspath(__file__))
def load(key): return json.load(open(os.path.join(HERE, 'episodes', key + '.json'), encoding='utf-8'))

def L(s): return len(s)

def make_spec(key):
    ep = load(key); typ = ep["type"]
    # 영상 길이는 항상 20초: 0~15초 문제, 15~20초 정답 공개.
    # 질문·단서 타이핑이 끝난 뒤 남는 시간을 정수 초로 잘라 '생각할 시간'으로 쓴다 (최소 6초).
    DUR, R = 20.0, 15.0
    def lay(clue_cps):
        typing = []
        def add(id, text, start, cps, phase="pre"):
            typing.append(dict(id=id, text=text, start=round(start, 3), cps=cps, phase=phase))
            return start + L(text) / cps
        t = 0.85
        t = add("h1", ep["h1"], t, 22) + 0.1
        t = add("h2", ep["h2"], t, 24) + 0.15
        draw = []
        if typ in ("story", "code"):
            for i, c in enumerate(ep["clues"]):
                t = add(f"c{i}", c[1], t, clue_cps) + 0.2
            t -= 0.05
        else:  # 도면을 선으로 그려 나간 뒤 범례 타이핑
            for g in range(4):
                draw.append([round(t, 3), round(t + 0.55, 3)]); t += 0.6
            t = add("legend", ep["legend"], t + 0.05, 20) + 0.2
        return typing, draw, t, add
    cps = 13 if len(ep.get("clues", [])) <= 3 else 17
    while True:
        typing, draw, t, add = lay(cps)
        if R - t >= 6 or cps >= 30: break
        cps += 1
    T = int(R - t)
    if T < 6:
        raise SystemExit(f"{key}: 질문·단서가 너무 길어 생각할 시간이 {R - t:.1f}초뿐이야. 문장을 줄여줘.")
    think_start = round(R - T, 3)
    # 도발 문구·캡션의 'N초 안에'를 실제 생각할 시간으로 맞춘다
    import re
    ep["hook"] = re.sub(r"\d+초 안에", f"{T}초 안에", ep["hook"])
    ep["think"] = T
    hit = R
    e1s = hit + 0.9
    e1e = add("e1", ep["e1"], e1s, 30, "post")
    e2e = add("e2", ep["e2"], e1e + 0.15, 30, "post")
    add("end", "몇 초 걸렸나. 댓글로.", e2e + 0.35, 14, "post")
    dur = DUR
    ticks, x = [], think_start
    while x < R - 0.05:
        ticks.append(round(x, 3)); x += max(0.22, 1.0 - 0.78 * (x - think_start) / max(1, T - 1.5))
    beats, x = [], think_start + T * 0.45
    while x < R - 0.2:
        beats.append(round(x, 3)); x += 0.95 - 0.45 * (x - (think_start + T * 0.45)) / (T * 0.55)
    spec = dict(key=key, ep=ep, typing=typing, draw=draw, think=think_start, T=T, reveal=R, hit=round(hit, 3), dur=dur,
                ticks=ticks, beats=beats, mark=round(hit + 0.33, 3))
    if typ == "code":
        spec["stops"] = [round(hit + 0.35 + 0.25 * i, 3) for i in range(len(ep["answer"]))]
        spec["unlock"] = round(spec["stops"][-1] + 0.18, 3)
    return spec

def clamp01(x): return max(0.0, min(1.0, x))

def make_audio(spec, path):
    SR = 44100; DUR = spec["dur"]; N = int(SR * DUR); rng = np.random.default_rng(11)
    mix = np.zeros(N); tt = np.arange(N) / SR
    def at(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(N, i + len(sig))
        if i < N: mix[i:j] += g * sig[: j - i]
    def env(n, a=0.002, d=0.05):
        x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / d)
    def lp(x, k): return np.convolve(x, np.ones(k) / k, mode="same")
    def sec(n): return np.arange(int(n * SR)) / SR
    # 훅: 부드러운 '톡'
    n = int(0.3 * SR); s = sec(0.3)
    at(np.sin(2*np.pi*880*s) * env(n, 0.002, 0.08) + 0.4*np.sin(2*np.pi*1320*s) * env(n, 0.002, 0.05), 0.0, 0.35)
    # 타자음
    for seg in spec["typing"]:
        for i, ch in enumerate(seg["text"]):
            if ch in " \n": continue
            n = int(0.03 * SR); s = sec(0.03)
            click = np.diff(rng.standard_normal(n), prepend=0) * env(n, 0.0005, 0.006) + 0.5 * np.sin(2*np.pi*rng.uniform(1500, 2300)*s) * env(n, 0.0005, 0.004)
            at(click * rng.uniform(0.12, 0.2) + np.sin(2*np.pi*180*s) * env(n, 0.001, 0.012) * 0.12, seg["start"] + i / seg["cps"])
    # 도면 펜 소리
    for a, b in spec["draw"]:
        n = int((b - a) * SR); s = np.arange(n) / SR
        at(np.diff(rng.standard_normal(n), prepend=0) * np.sin(np.pi * s / (b - a)) * (0.5 + 0.5 * np.sin(2*np.pi*23*s)), a, 0.07)
    # 초침
    for k, t0 in enumerate(spec["ticks"]):
        n = int(0.06 * SR); s = sec(0.06)
        at(np.sin(2*np.pi*2900*s) * env(n, 0.0003, 0.006) + 0.6*np.sin(2*np.pi*900*s) * env(n, 0.0005, 0.015), t0, 0.10 + 0.08 * k / len(spec["ticks"]))
    # 가벼운 BGM: 부드러운 아르페지오 (생각할 시간엔 조금씩 빨라짐)
    R, th, T, hit = spec["reveal"], spec["think"], spec["T"], spec["hit"]
    notes = [261.6, 329.6, 392.0, 329.6, 293.7, 349.2, 440.0, 349.2]
    x, k = 0.0, 0
    while x < DUR - 0.5:
        f = notes[k % len(notes)]; n = int(0.9 * SR); s = sec(0.9)
        pl = (np.sin(2*np.pi*f*s) + 0.3*np.sin(2*np.pi*2*f*s)) * env(n, 0.004, 0.35)
        g = 0.07 if x < R else 0.05
        if R - 0.25 < x < R + 0.6: g = 0
        at(pl, x, g)
        x += 0.42 if x < th else (0.42 - 0.12 * clamp01((x - th) / T) if x < R else 0.5); k += 1
    # 정답 '딩'
    for off, f, g in ((0, 1046.5, 0.32), (0.06, 1318.5, 0.26), (0.12, 1568.0, 0.24)):
        n = int(1.6 * SR); s = sec(1.6)
        at((np.sin(2*np.pi*f*s) + 0.25*np.sin(2*np.pi*2*f*s)) * env(n, 0.002, 0.45), hit + off, g)
    typ = spec["ep"]["type"]
    if typ in ("story", "scene"):  # 펜으로 긋기 / 원 그리기
        d = 0.32 if typ == "story" else 0.45; n = int(d * SR); s = np.arange(n) / SR
        at(np.diff(rng.standard_normal(n), prepend=0) * np.sin(np.pi*s/d) * (0.6 + 0.4*np.sin(2*np.pi*38*s)), spec["mark"], 0.12)
    if typ == "code":
        for t0 in spec["stops"]:
            n = int(0.08 * SR); s = sec(0.08)
            at(np.sin(2*np.pi*1250*s) * env(n, 0.0003, 0.01) + 0.8*np.sin(2*np.pi*140*s) * env(n, 0.001, 0.03), t0, 0.35)
        # 숫자 돌아가는 소리
        a, b = hit + 0.05, spec["stops"][-1]
        for x in np.arange(a, b, 0.035):
            n = int(0.012 * SR); at(np.diff(rng.standard_normal(n), prepend=0) * env(n, 0.0003, 0.003), x, 0.05)
        u = spec["unlock"]
        for off, f, g in ((0, 900, 0.4), (0.07, 600, 0.5)):
            n = int(0.18 * SR); s = sec(0.18)
            at((np.sin(2*np.pi*f*s) + 0.5*np.sin(2*np.pi*f*2.7*s)) * env(n, 0.0005, 0.03) + lp(rng.standard_normal(n), 2) * env(n, 0.0005, 0.02) * 0.6, u + off, g)
        n = int(0.4 * SR); s = sec(0.4); at(np.sin(2*np.pi*70*s) * env(n, 0.002, 0.09), u + 0.07, 0.6)
    mix /= np.max(np.abs(mix)) / 0.84
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.stack([mix, mix], 1) * 32767).astype("<i2").tobytes())

if __name__ == "__main__":
    key = sys.argv[1]; spec = make_spec(key)
    out = os.path.join(HERE, 'out'); os.makedirs(out, exist_ok=True)
    json.dump(spec, open(os.path.join(out, f"{key}.spec.json"), "w"), ensure_ascii=False, indent=1)
    make_audio(spec, os.path.join(out, f"{key}.wav"))
    print(key, "think", spec["think"], "reveal", spec["reveal"], "dur", spec["dur"], "ticks", len(spec["ticks"]), "beats", len(spec["beats"]))
