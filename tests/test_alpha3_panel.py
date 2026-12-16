"""Offline checks on the complete committed panel, without weights or recordings."""
import csv
import json
import statistics
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "alpha3" / "results"


def read_csv(name):
    with (RESULTS / (name + ".csv")).open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


class Panel(unittest.TestCase):
    def test_identity_and_scores(self):
        panel = read_csv("tracks")
        ids = {item["id"] for item in json.loads((ROOT / "pilot/v23-162.json").read_text())}
        self.assertEqual(len(panel), 162)
        self.assertEqual(len(ids), 162)
        self.assertEqual(ids, {row["track"] for row in panel})
        self.assertEqual(ids, set(json.loads((RESULTS / "evidence.json").read_text())))
        for row in panel:
            for endpoint, columns in (
                ("alpha3", "timing harmony structure signal mix performance editing"),
                ("dpr_c", "tempo key meter chords style arrangement duration lyrics vocal production"),
            ):
                self.assertAlmostEqual(float(row[endpoint]), sum(float(row[c]) for c in columns.split()))
            scores = [float(row[c]) for c in ["alpha2", "expensive", "alpha3", "cheap"]]
            self.assertEqual(scores, sorted(scores))

    def test_comparison(self):
        panel = read_csv("tracks")
        models = read_csv("comparison")
        self.assertEqual(len(models), 9)
        self.assertEqual({m["model"] for m in models}, {r["model"] for r in panel})
        for model in models:
            takes = [r for r in panel if r["model"] == model["model"]]
            self.assertEqual(len(takes), 18)
            for key in ("alpha2", "alpha3", "dpr_c"):
                mean = statistics.mean(float(r[key]) for r in takes)
                self.assertEqual(round(mean, 2), float(model[key]))
                rank = 1 + sum(float(m[key]) > float(model[key]) for m in models)
                self.assertEqual(rank, int(model[key + "_rank"]))

    def test_alternate_briefs(self):
        comparisons = read_csv("cross_brief")
        self.assertEqual(len(comparisons), 972)
        tracks = read_csv("tracks")
        briefs = {row["genre"] for row in tracks}
        for row in tracks:
            group = [r for r in comparisons if r["track"] == row["track"]]
            self.assertEqual({r["test_brief"] for r in group}, briefs)
            intended = [r for r in group if int(r["matched"])]
            self.assertEqual(len(intended), 1)
            self.assertEqual(intended[0]["test_brief"], row["genre"])
            self.assertEqual(float(intended[0]["dpr_c"]), float(row["dpr_c"]))
            others = [float(r["dpr_c"]) for r in group if not int(r["matched"])]
            self.assertEqual(int(float(row["dpr_c"]) > max(others)), int(row["best_match"]))
