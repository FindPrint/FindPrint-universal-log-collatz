import json
import math
import re
import unittest
from collections import Counter
from pathlib import Path
from statistics import correlation, mean

from collatz.v716 import odd_step
from collatz.v721 import censor_oracle, observable_prefix, prefix, run
from collatz.v756_758_arithmetic import next_growth_valuation
from collatz.v760_pilot import LENGTH, MODELS, read_records, trace

RESULTS = Path(__file__).resolve().parents[1] / "results/v760"


class ArithmeticCorrections(unittest.TestCase):
    def test_both_parities(self):
        for h in range(257):
            n = 2 ** (h + 1) - 1
            for _ in range(h):
                previous = n
                n, k = odd_step(n)
                self.assertEqual(k, 1)
                self.assertGreater(n, previous)
            self.assertEqual(n, 2 * 3**h - 1)
            self.assertEqual(odd_step(n)[1], next_growth_valuation(h))
        self.assertEqual([next_growth_valuation(h) for h in (1, 2, 3, 7)], [4, 2, 5, 6])

    def test_exhaustive_censoring(self):
        result = censor_oracle()
        # Count observable prefixes independently across all b-bit representatives.
        observed = Counter()
        for n in range(1, 256, 2):
            x, bits = n, 1
            for h in range(1, 6):
                y = 3 * x + 1
                while y % 2 == 0:
                    bits += 1
                    y //= 2
                if bits > 8:
                    break
                observed[h] += 1
                x = y
        self.assertEqual([row["observed"] for row in result["horizons"]], [observed[h] for h in range(1, 6)])
        self.assertEqual(result["first_valuation_one"], dict(hits=64, known=128, among_complete_hits=22, among_complete_known=29))
        self.assertEqual(json.loads(json.dumps(result)), json.loads((RESULTS / "censor_oracle.json").read_text()))

    def test_partial_or_empty_paths_survive(self):
        summary, rows = run(paths=80, r=8, bits=3, seed=270)
        uniform = [row for row in rows if row["mode"] == "uniform_residue"]
        self.assertEqual(len(uniform), 80)
        self.assertTrue(any(not r["word"] for r in uniform))
        self.assertTrue(any(r["word"] for r in uniform))
        for row in uniform:
            self.assertEqual(tuple(row["word"]), observable_prefix(int(row["start"]), 8, 3))
            self.assertIsNone(prefix(int(row["start"]), 8, 3))
            self.assertEqual(row["first_censored_step"], len(row["word"]) + 1)
        for h in summary["results"][0]["horizons"]:
            self.assertEqual(h["observed"], sum(len(r["word"]) >= h["r"] for r in uniform))
            self.assertEqual(h["observed"] + h["censored"], 80)

    def test_published_defaults_keep_every_word(self):
        summary, records = run()
        self.assertEqual(json.loads(json.dumps(summary)), json.loads((RESULTS / "censor_default.json").read_text()))
        with (RESULTS.parent / "v721_paths.jsonl").open() as original:
            for current, previous in zip(records, map(json.loads, original), strict=True):
                self.assertIsNone(current["first_censored_step"])
                self.assertEqual({k: current[k] for k in previous}, previous)

    def test_publication_links_resolve(self):
        root = RESULTS.parents[1]
        for name in ("README.md", "PUBLICATION_STATUS.md", "docs/PUBLICATION.md", "notes/v760.md"):
            doc = root / name
            for target in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
                if not target.startswith(("https://", "#")):
                    self.assertTrue((doc.parent / target.split("#")[0]).exists(), f"{name}: {target}")


class PilotArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = read_records(RESULTS)
        cls.summary = json.loads((RESULTS / "v760_summary.json").read_text())

    def test_fixed_point(self):
        a = trace(1, "arithmetic", 9, bits=8, length=4)
        self.assertEqual(a["first_one_step"], 0)
        self.assertEqual(set(a["valuations"]), {2})
        self.assertEqual(set(a["log_size"]), {0})

    def test_words_windows_and_independent_primary(self):
        differences = {}
        for row in self.rows:
            word, logs, tau = row["valuations"], row["log_size"], row["tau"]
            self.assertLess(sum(word[:tau - 1]) + 1, 1024)
            self.assertGreaterEqual(sum(word[:tau]) + 1, 1024)
            self.assertEqual(len(word), tau + LENGTH)
            n, denominator_bits = int(row["start"]), 0
            for k, log_size in zip(word, logs, strict=True):
                n = 3 * n + (1 << denominator_bits)
                denominator_bits += k
                if row["model"] == "arithmetic":
                    self.assertEqual(n % (1 << (k + 1)), 1 << k)
                    n >>= k
                    denominator_bits = 0
                self.assertAlmostEqual(math.log(n) - denominator_bits * math.log(2), log_size, places=10)
            acf = []
            for side in ("before", "after"):
                seg = row["segments"][side]
                self.assertEqual(seg["length"], LENGTH)
                begin, end = seg["first_step"] - 1, seg["last_step"]
                self.assertEqual(seg["valuation"]["raw"], word[begin:end])
                self.assertEqual(seg["log_size"]["raw"], logs[begin:end])
                self.assertFalse(begin < tau <= end)
                for flux in ("valuation", "log_size"):
                    v = seg[flux]
                    self.assertEqual(len(v["estimates"]), 29)
                    self.assertEqual(set(v["estimates"]), set(v["tests"]))
                    self.assertEqual(len(v["danco_window_statuses"]), 24)
                    self.assertTrue(all(len(t) == 4 for t in v["tests"].values()))
                    self.assertTrue(all(len(vals) == 24 for vals in v["rolling"].values()))
                x = word[begin:end]
                acf.append(correlation(x[:-1], x[1:]))
            unit = (row["cohort"], row["unit"])
            differences.setdefault(unit, {})[row["model"]] = acf[1] - acf[0]
        self.assertEqual(len(differences), 16)
        effect = mean(x[MODELS[0]] - x[MODELS[1]] for x in differences.values())
        self.assertAlmostEqual(effect, self.summary["paired_mean"], places=12)
        self.assertEqual(self.summary["counts"]["diagnostic_slots"], 16 * 2 * 2 * 2 * 29 * 4)


if __name__ == "__main__":
    unittest.main()
