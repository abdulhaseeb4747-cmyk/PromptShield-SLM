"""Recompute the summary or inspect one recorded diagnostic example."""

import argparse

from .replay import MODES, counts, cutoff, examples, spans


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--row", type=int, help="Zero-based diagnostic index (0 to 319)")
    args = parser.parse_args()
    sample = list(examples())
    diagnostic = [x for x in sample if x.split == "diagnostic"]
    long_docs = [x for x in sample if x.split == "long_eval"]

    if args.row is not None:
        item = next((x for x in diagnostic if x.row == args.row), None)
        if item is None:
            parser.error("Choose a diagnostic index from 0 to 319.")
        truth = "attack" if item.label else "benign"
        print(f"Row {item.row} | {truth} | {item.category} {item.position} | {item.tokens} tokens")
        for mode, name in MODES.items():
            verdict = "BLOCK" if item.flagged(mode) else "ALLOW"
            print(f"{name:20} {verdict}  score {item.score(mode)!r}  cutoff {cutoff(mode, item.tokens)!r}")
        for (start, end), score in zip(spans(item.tokens), item.windows):
            print(f"  [{start:4}, {end:4})  {score!r}")
        return

    print("Recorded scores only | 320 diagnostic prompts and 300 additional benign documents")
    attacks = [x for x in diagnostic if x.label and x.category == "long"]
    print(f"{'Policy':20} {'Recall':>8} {'FPR':>8} {'F1':>8} {'Caught':>9} "
          f"{'False alarms':>13} {'Long caught':>12} {'Long FPs':>10}")
    for mode, name in MODES.items():
        tp, fn, fp, tn = counts(diagnostic, mode)
        long_tp, long_fn, _, _ = counts(attacks, mode)
        _, _, long_fp, long_tn = counts(long_docs, mode)
        f1 = 2 * tp / (2 * tp + fp + fn)
        print(f"{name:20} {tp/(tp+fn):8.2%} {fp/(fp+tn):8.2%} {f1:8.4f} "
              f"{tp:5}/{tp+fn} {fp:9}/{fp+tn} {long_tp:9}/{long_tp+long_fn} "
              f"{long_fp:6}/{long_fp+long_tn}")

    gained = [x for x in attacks if x.flagged("SW") and not x.flagged("V3")]
    lost = [x for x in attacks if x.flagged("V3") and not x.flagged("SW")]
    print(f"Long attacks after switching to windows | {len(gained)} gained, {len(lost)} lost")
    if gained:
        print(f"Inspect one recovered case with python -m promptshield --row {gained[0].row}")


if __name__ == "__main__":
    main()
