"""インターバルタイマーの HyperFrames プロジェクトを作る。

  python3 build.py --sets 5            → out/30-5x5/
  python3 build.py --sets 100          → out/30-5x100/
  python3 build.py --sets 10 --interval 0 --cooldown 0   休憩なし・クールダウンなし
"""
import argparse
import json
import os

import cues

HERE = os.path.dirname(os.path.abspath(__file__))


def phases(a):
    out, t = [], 0

    def add(kind, dur, n=0):
        nonlocal t
        if dur <= 0:        # 0秒の区間は作らない（休憩なし・クールダウンなし）
            return
        out.append({"kind": kind, "start": t, "dur": dur, "set": n})
        t += dur

    add("prepare", a.prepare)
    for n in range(1, a.sets + 1):
        add("work", a.work, n)
        if n < a.sets:      # 最後の WORK の後は、休まずクールダウンへ
            add("interval", a.interval, n)
    add("cool", a.cooldown)
    add("end", a.end)
    return out, t


def main():
    ap = argparse.ArgumentParser()
    for k, v in dict(sets=5, work=30, interval=5, prepare=10, cooldown=90, end=5).items():
        ap.add_argument(f"--{k}", type=int, default=v)
    ap.add_argument("--half-cue", action=argparse.BooleanOptionalAction, default=True,
                    help="WORK の真ん中で小さく1つ鳴らす")
    a = ap.parse_args()
    ph, total = phases(a)
    name = f"{a.work}-{a.interval}x{a.sets}"
    out = os.path.join(HERE, "out", name)
    os.makedirs(os.path.join(out, "assets"), exist_ok=True)
    ev = cues.render(os.path.join(out, "assets", "cues.wav"), ph, total, a.half_cue)
    cfg = {"sets": a.sets, "work": a.work, "interval": a.interval, "phases": ph,
           "timer": total - a.end, "total": total}
    html = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    html = html.replace("__TOTAL__", str(total)).replace("__CONFIG__", json.dumps(cfg))
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(html)
    json.dump({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
               "paths": {"blocks": "compositions", "components": "compositions/components",
                         "assets": "assets"}}, open(os.path.join(out, "hyperframes.json"), "w"), indent=2)
    json.dump({"id": f"interval-timer-{name}", "name": f"interval-timer-{name}"},
              open(os.path.join(out, "meta.json"), "w"), indent=2)
    json.dump(ev, open(os.path.join(out, "cues.json"), "w"))
    t = total - a.end
    print(f"{name}: タイマー {t//60}:{t%60:02d} + 終了画面 {a.end}秒 = {total}秒 / 合図 {len(ev)}回\n{out}")


if __name__ == "__main__":
    main()
