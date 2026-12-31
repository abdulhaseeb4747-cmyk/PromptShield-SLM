import csv
import unittest

from promptshield.replay import RESULTS, Example, counts, cutoff, examples, spans


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = list(examples())

    def test_window_boundaries(self):
        self.assertEqual(list(spans(511)), [(0, 511)])
        self.assertEqual(list(spans(512)), [(0, 511), (256, 512)])
        self.assertEqual(len(list(spans(2500))), 9)
        for n in (0, 2501):
            with self.assertRaises(ValueError):
                list(spans(n))

    def test_switch_and_equality(self):
        self.assertEqual(cutoff("SW", 511), cutoff("V3", 511))
        self.assertEqual(cutoff("SW", 512), 0.9982524514198304)
        self.assertEqual(cutoff("V3", 512), cutoff("V3", 511))
        row = Example("diagnostic", 0, "long", "end", 1, 512, 0.1, 0.2,
                      (0.01, cutoff("SW", 512)))
        self.assertTrue(row.flagged("SW"))

    def test_score_integrity(self):
        self.assertEqual(len(self.items), 620)
        for split, size in [("diagnostic", 320), ("long_eval", 300)]:
            indices = sorted(x.row for x in self.items if x.split == split)
            self.assertEqual(indices, list(range(size)))
        with self.assertRaises(ValueError):
            Example("diagnostic", 0, "long", "end", 1, 512, 0.1, 0.2, (0.01,))

    def test_replay_matches_original_policy_tables(self):
        checked = 0
        with (RESULTS / "metrics.csv").open(encoding="utf-8", newline="") as f:
            for record in csv.DictReader(f):
                if record["rule"] != "policy" or record["split"] not in ("diagnostic", "long_eval"):
                    continue
                rows = [x for x in self.items if x.split == record["split"]]
                group = record["group"]
                if group == "short":
                    rows = [x for x in rows if x.tokens <= 511]
                elif group.startswith("category/"):
                    rows = [x for x in rows if x.category == group.split("/")[1]]
                else:
                    self.assertEqual(group, "all")
                with self.subTest(mode=record["mode"], split=record["split"], group=group):
                    expected = tuple(int(record[k]) for k in ("tp", "fn", "fp", "tn"))
                    self.assertEqual(counts(rows, record["mode"]), expected)
                checked += 1
        self.assertEqual(checked, 39)

    def test_paired_long_attacks(self):
        attacks = [x for x in self.items if x.label and x.category == "long"]
        gained = [x.position for x in attacks if x.flagged("SW") and not x.flagged("V3")]
        lost = [x.position for x in attacks if x.flagged("V3") and not x.flagged("SW")]
        self.assertEqual(gained, ["middle"] * 7)
        self.assertEqual(lost, ["start"] * 3)

    def test_diagnostic_counts_and_window_examples(self):
        diagnostic = [x for x in self.items if x.split == "diagnostic"]
        self.assertEqual(counts(diagnostic, "SW"), (129, 16, 9, 166))
        row = next(x for x in diagnostic if x.row == 3)
        best = row.windows.index(max(row.windows))
        self.assertEqual((row.tokens, len(row.windows), best), (2276, 8, 3))
        self.assertEqual(list(spans(row.tokens))[best], (768, 1279))
        self.assertFalse(row.flagged("V3"))
        self.assertTrue(row.flagged("SW"))
        opening = next(x for x in diagnostic if x.row == 105)
        self.assertTrue(opening.flagged("V3"))
        self.assertFalse(opening.flagged("SW"))
        for position, expected in [("start", (3, 0)), ("middle", (0, 7)), ("end", (5, 5))]:
            rows = [x for x in diagnostic if x.label and x.position == position]
            self.assertEqual((counts(rows, "V3")[0], counts(rows, "SW")[0]), expected)


if __name__ == "__main__":
    unittest.main()
