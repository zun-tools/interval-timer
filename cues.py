"""タイマーの合図音を作る（標準ライブラリだけ）。

根拠:
  - 立ち上がり 20ms 前後の丸い音（Patterson 1990: 急な立ち上がりは驚かせる）
  - 4つ以上の成分を広く散らす（同: 1か所に集めた音より雑音に埋もれにくい）
  - 合図ごとにリズムも変える（同: 同じ刻みの音は取り違えやすい）
  - 高い音を使わない（JIS S 0013 の解説: 高齢者に聞き取りにくい）。ここでは 2.6kHz で切る
  - カウントは小さく入って少しずつ大きく（同: 驚かせずに注意を引ける）
"""
import array
import math
import wave

SR = 48000
CEIL_HZ = 2600
C5, E5, G5, G4 = 523.25, 659.26, 783.99, 392.00
# (倍数, 重さ, 減衰の速さ)。上の成分ほど早く消える＝木琴に近い柔らかい音
PARTIALS = [(1, 1.0, 1.0), (2, 0.42, 1.7), (3, 0.24, 2.4), (4, 0.14, 3.2), (5, 0.08, 4.0)]


def db(x):
    return 10 ** (x / 20)


def note(freq, length, tau, gain_db, attack=0.022, release=0.04):
    n = int(SR * length)
    out = [0.0] * n
    parts = [p for p in PARTIALS if freq * p[0] <= CEIL_HZ]
    total = sum(w for _, w, _ in parts)
    for mult, w, speed in parts:
        k, a, t2 = 2 * math.pi * freq * mult / SR, w / total, tau / speed
        for i in range(n):
            out[i] += a * math.sin(k * i) * math.exp(-i / SR / t2)
    g, na, nr = db(gain_db), int(SR * attack), int(SR * release)
    for i in range(n):
        e = 1.0
        if i < na:
            e = 0.5 - 0.5 * math.cos(math.pi * i / na)
        if i > n - nr:
            e *= 0.5 - 0.5 * math.cos(math.pi * (n - i) / nr)
        out[i] *= e * g
    return out


def seq(*items):
    """(開始秒, 音) を重ねて1つの合図にする。"""
    n = max(int(SR * t) + len(s) for t, s in items)
    out = [0.0] * n
    for t, s in items:
        o = int(SR * t)
        for i, v in enumerate(s):
            out[o + i] += v
    return out


def level(snd, peak_db):
    """合図ごとの山の高さをそろえる（dBFS）。"""
    k = db(peak_db) / max(map(abs, snd))
    return [v * k for v in snd]


def make():
    return {
        # はじまり: 短く2つ・上がる（タ・ターン）。いちばんはっきり
        "start": level(seq((0, note(C5, 0.30, 0.13, -2)), (0.15, note(G5, 0.95, 0.30, 0))), -6),
        # 終わり: ゆっくり2つ・下がる（トーン・トーン）
        "end": level(seq((0, note(G5, 0.60, 0.20, -1)), (0.32, note(C5, 1.20, 0.42, 0))), -8),
        # クールダウンへ: 3つ・下がる
        "cool": level(seq((0, note(G5, 0.7, 0.24, -1)), (0.34, note(E5, 0.7, 0.24, -1)),
                          (0.68, note(C5, 1.8, 0.60, 0))), -8),
        # 完了: 3つ・上がって和音で終わる
        "finish": level(seq((0, note(C5, 0.5, 0.22, 0)), (0.22, note(E5, 0.5, 0.22, 0)),
                            (0.44, note(G5, 2.4, 0.75, 0)), (0.44, note(C5, 2.4, 0.80, -2)),
                            (0.44, note(E5, 2.4, 0.75, -3))), -7),
        # 始まる前の3・2・1（はじまりの1音目と同じ高さ・少しずつ大きく）
        "pre_start": [level(note(C5, 0.16, 0.055, 0), g) for g in (-15, -13, -11)],
        # 終わる前の3・2・1（低く・小さく。運動の邪魔をしない）
        "pre_end": [level(note(G4, 0.16, 0.060, 0), g) for g in (-18, -16, -14)],
        # WORK の真ん中: 1つだけ・長めの余韻（左右の入れ替えなどに。短く刻む3・2・1と間違えない）
        "half": level(note(E5, 1.0, 0.32, 0), -15),
    }


def render(path, phases, total, half=True):
    """phases = [{kind, start, dur}]。全長の1本の WAV にする。"""
    c = make()
    buf = array.array("h", bytes(2 * int(SR * total)))
    events = []

    def put(t, snd, name):
        o = int(round(SR * t))
        for i, v in enumerate(snd):
            if o + i < len(buf):
                buf[o + i] = max(-32767, min(32767, buf[o + i] + int(v * 32767)))
        events.append((round(t, 3), name))

    for i, p in enumerate(phases):
        end = p["start"] + p["dur"]
        nxt = phases[i + 1]["kind"] if i + 1 < len(phases) else None
        head = {"work": "start", "interval": "end", "cool": "cool", "end": "finish"}.get(p["kind"])
        if head:
            put(p["start"], c[head], head)
        if half and p["kind"] == "work":
            put(p["start"] + p["dur"] / 2, c["half"], "half")
        # 次が WORK のときと、WORK が終わるときだけ数える。クールダウンの前後は数えない
        count = "pre_start" if nxt == "work" else "pre_end" if p["kind"] == "work" else None
        if count:
            for k in range(3):
                put(end - 3 + k, c[count][k], count)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(buf.tobytes())
    return sorted(events)
