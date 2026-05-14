"""
verify.py — reproduce the headline numbers for the FF-STACK v8 HLE submission
from the scrubbed public predictions file.

Usage:  python verify.py
"""
import json
from pathlib import Path

PRED = Path(__file__).parent / "predictions" / "v8_full_textonly_public.json"
FULL_HLE_TEXT_ONLY = 2158  # full text-only question count
UNRECOVERED = 5            # questions that hit deterministic refusal patterns and
                           # were not saved; scored as incorrect (see README).


def main():
    data = json.loads(PRED.read_text(encoding="utf-8"))
    n_judged = len(data)
    correct = sum(1 for v in data.values() if v["correct"] == "yes")

    print(f"Scrubbed public predictions: {PRED.name}")
    print(f"  judged entries           : {n_judged}")
    print(f"  unrecovered (not saved)  : {UNRECOVERED}  (scored incorrect)")
    print(f"  full text-only set       : {FULL_HLE_TEXT_ONLY}")
    print()
    print(f"  correct                  : {correct}")
    print(
        f"  score (judged denom)     : {correct}/{n_judged} = "
        f"{correct / n_judged * 100:.2f}%"
    )
    print(
        f"  score (full denom)       : {correct}/{FULL_HLE_TEXT_ONLY} = "
        f"{correct / FULL_HLE_TEXT_ONLY * 100:.2f}%   <- headline"
    )
    print()

    # per-domain
    dom = {}
    for v in data.values():
        d = v["domain"] or "Unknown"
        dom.setdefault(d, [0, 0])
        dom[d][0] += 1
        if v["correct"] == "yes":
            dom[d][1] += 1
    print("  per-domain:")
    for d, (n, c) in sorted(dom.items(), key=lambda x: -x[1][0]):
        print(f"    {d:24s} {c:4d}/{n:<4d} = {c / n * 100:5.1f}%")
    print()

    # confidence calibration
    buckets = [
        (90, 101, "90-100"),
        (70, 90, "70-89"),
        (50, 70, "50-69"),
        (30, 50, "30-49"),
        (0, 30, "<30"),
    ]
    no_conf = 0
    rows = {name: [0, 0] for _, _, name in buckets}
    for v in data.values():
        conf = v["stated_confidence"]
        if conf is None:
            no_conf += 1
            continue
        for lo, hi, name in buckets:
            if lo <= conf < hi:
                rows[name][0] += 1
                if v["correct"] == "yes":
                    rows[name][1] += 1
                break
    print(f"  calibration ({no_conf} entries have no stated_confidence, excluded):")
    for _, _, name in buckets:
        n, c = rows[name]
        if n:
            print(
                f"    {name:7s} n={n:<4d} correct={c:<4d} "
                f"acc={c / n * 100:5.1f}%"
            )


if __name__ == "__main__":
    main()
