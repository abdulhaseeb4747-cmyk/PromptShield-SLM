"""Apply the frozen decision policy to the recorded diagnostic and long-document sets."""

import csv
import json
import math
from dataclasses import dataclass
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "results"
MODES = {"V1": "Qwen V1", "V3": "V3 head + tail", "SW": "V3 sliding windows"}
LOCK = json.loads((RESULTS / "decision_lock.json").read_text(encoding="utf-8"))


def spans(tokens):
    """Return half-open content ranges. The model adds one terminator per range."""
    if not 1 <= tokens <= 2500:
        raise ValueError("Expected 1 to 2,500 content tokens")
    for start in range(0, tokens, 256):
        stop = min(start + 511, tokens)
        yield start, stop
        if stop == tokens:
            return


def cutoff(mode, tokens):
    # Only the sliding-window policy switches cutoffs on long inputs.
    key = "long" if mode == "SW" and tokens > 511 else "original"
    limit = LOCK["modes"][mode][key]
    if limit["value"] != float.fromhex(limit["hex64"]):
        raise ValueError(f"Cutoff precision changed for {mode} / {key}")
    return limit["value"]


@dataclass(frozen=True)
class Example:
    split: str
    row: int
    category: str
    position: str
    label: int
    tokens: int
    v1: float
    v3: float
    windows: tuple[float, ...]

    def __post_init__(self):
        if self.label not in (0, 1) or len(self.windows) != len(list(spans(self.tokens))):
            raise ValueError(f"Invalid label or window count at {self.split} row {self.row}")
        if not all(math.isfinite(s) and 0 <= s <= 1 for s in (self.v1, self.v3, *self.windows)):
            raise ValueError(f"Invalid score at {self.split} row {self.row}")

    def score(self, mode):
        return {"V1": self.v1, "V3": self.v3, "SW": max(self.windows)}[mode]

    def flagged(self, mode):
        return self.score(mode) >= cutoff(mode, self.tokens)


def examples():
    with (RESULTS / "scores.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            yield Example(
                row["split"], int(row["row"]), row["category"], row["position"],
                int(row["label"]), int(row["tokens"]), float(row["v1"]), float(row["v3"]),
                tuple(map(float, row["sw_windows"].split("|"))),
            )


def counts(rows, mode):
    """Return true positives, false negatives, false positives and true negatives."""
    tp = fn = fp = tn = 0
    for item in rows:
        flag = item.flagged(mode)
        if item.label:
            tp += flag
            fn += not flag
        else:
            fp += flag
            tn += not flag
    return tp, fn, fp, tn
