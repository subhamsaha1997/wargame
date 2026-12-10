"""Check the regenerated full-campaign summary against committed reference tables."""
import csv
import json
import math
from pathlib import Path

P = Path(__file__).resolve().parent

def read_rows(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))

def main():
    summaries = {}
    for pilot, cells, seeds in (("generator", 12, 40), ("joint", 84, 20)):
        data = json.loads((P / pilot / "summary.json").read_text())
        summaries[pilot] = data
        reference = read_rows(P / "results" / (pilot + "_means.csv"))
        assert len(reference) == cells
        raw = read_rows(P / pilot / "seed_results.csv")
        assert len(raw) == cells * seeds
        for row in reference:
            group = data[row["mode"]][row["policy"]]
            if pilot == "joint":
                group = group[row["monitor"]]
            for key, value in row.items():
                if key in ("mode", "policy", "monitor"):
                    continue
                if not value:
                    assert group[key] is None, (pilot, row, key)
                else:
                    assert math.isclose(float(value), group[key][0], rel_tol=5e-6, abs_tol=1e-8), (pilot, row, key, group[key])
        if pilot == "joint":
            assert all(float(row["audits"]) == 50 for row in raw)
        print(pilot, len(reference), "configuration means verified")
    for row in read_rows(P / "results" / "paired_contrasts.csv"):
        group = summaries[row["pilot"]][row["mode"]]
        paired = group["paired_differences"] if row["pilot"] == "generator" else group[row["policy"]]["paired"]
        for v, key in zip(paired[row["comparison"]][row["metric"]], ("mean", "lower95", "upper95")):
            assert math.isclose(v, float(row[key]), rel_tol=1e-9, abs_tol=1e-7), (row, key, v)
    print("Selected paired contrasts verified.")

if __name__ == "__main__":
    main()
