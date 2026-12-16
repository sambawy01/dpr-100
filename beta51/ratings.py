"""Local scoring after BOTH forms are locked. Keep decoded output private."""

import csv
import json
import math
import sys
from pathlib import Path

from beta5.engine import require
from beta5.report import write

from .panel import FIELDS


def number(r, k, low, high):
    v = float(r[k])
    require(math.isfinite(v) and low <= v <= high, k)
    return v


def evaluate(key, ali, producer, out):
    old = json.loads(Path("beta4/results/events.json").read_text())
    new = json.loads(Path("beta51/results/events.json").read_text())
    with key.open() as f:
        codes = {(r["seat"], r["code"]): r for r in csv.DictReader(f)}
    require(len(codes) == 48, "key")
    results = []
    for seat, form in [("Ali", ali), ("Producer", producer)]:
        with form.open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        require(len(rows) == 24 and list(rows[0]) == FIELDS, "sheet")
        for i, r in enumerate(rows, 1):
            entry = codes[seat, r["code"]]
            require(int(entry["order"]) == i == int(r["order"]), "order")
            k = entry["sha"]
            seconds = new[k]["seconds"]
            for field, allowed in [
                ("recognized", "01"),
                ("unfinished", "01"),
                ("beat_conf", "012"),
                ("bar_conf", "012"),
                ("ready", "12345"),
            ]:
                require(r[field] in list(allowed), field)
            repair = number(r, "repair_seconds", 0, 300)
            require(r["unfinished"] == "0" or repair == 300, "unfinished")
            d = dict(
                **entry,
                ready=r["ready"],
                recognized=r["recognized"],
                repair=repair,
                unfinished=r["unfinished"],
            )
            for label, grid in [("old", old[k]), ("new", new[k]["proposal"]["grid"])]:
                for field, col in [("beat", "beats"), ("bar", "downbeats")]:
                    d[label + field] = None
                    if r[field + "_conf"] == "2":
                        a, b = [
                            number(r, field + str(j) + "_s", 30, seconds)
                            for j in (1, 2)
                        ]
                        require(a < b, "positions")
                        d[label + field] = int(
                            any(
                                abs(x - a) <= 0.07 and abs(y - b) <= 0.07
                                for x, y in zip(grid[col], grid[col][1:])
                            )
                        )
                d[label + "first"] = None
                if r["first_bar_s"] and r["bar_conf"] == "2":
                    at = number(r, "first_bar_s", 0, seconds)
                    d[label + "first"] = int(
                        bool(grid["downbeats"])
                        and abs(grid["downbeats"][0] - at) <= 0.07
                    )
            results.append(d)
    write(out, results)


if __name__ == "__main__":
    evaluate(*map(Path, sys.argv[1:]))
