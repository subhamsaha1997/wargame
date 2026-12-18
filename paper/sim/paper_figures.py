"""Build the four manuscript figures from annotated results via gnuplot and TikZ."""
import argparse
import math
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
PLOTS = ROOT / "plots"
FIGURES = ("compensation", "identification", "paid-learning", "market")


def rows(folder, stem):
    for line in (folder / (stem + ".dat")).read_text().splitlines():
        if line.strip() and not line.lstrip().startswith("#"):
            yield line.split()


def table(path, header, records):
    """Small numerical tables keep gnuplot independent of experiment row ordering."""
    records = list(records)
    if not records:
        raise ValueError(f"No rows selected for {path.name}")
    with path.open("w") as stream:
        print("#", header, file=stream)
        for record in records:
            if len(record) != len(header.split()) or not all(math.isfinite(float(x)) for x in record):
                raise ValueError(f"Invalid row for {path.name}: {record}")
            print(*record, file=stream)


def incentives(root, work):
    gain = {(int(x[3]), x[0]): x[8] for x in rows(root, "104-compensation")
            if x[1:3] == ["10", "30"] and int(x[3]) >= 20}
    table(work / "gain.dat", "report_MW reported_USD verified_USD",
          [(q, gain[q, "reported"], gain[q, "verified"]) for q in range(20, 41, 5)])
    bounds = {int(x[0]): x[7:9] for x in rows(root, "106-ambiguity") if float(x[1]) == .05}
    table(work / "range.dat", "limit_MW min_USD max_USD",
          [(k, *bounds[k]) for k in range(25, 51)])
    shares = {int(x[1]): x for x in rows(root, "109-settlement")
              if x[0] == "reported" and x[2] == "100"}
    table(work / "signals.dat", "limit_MW unknown ambiguous ambiguous_profitable",
          [(k, *(100 * float(shares[k][i]) for i in [5, 6, 8])) for k in (125, 175, 200)])
    quota = {(int(x[2]), x[0]): x for x in rows(root, "108-budget")
             if x[1] == "125" and x[3] == "10"}
    table(work / "quotas.dat", "rate deter_reported safe_reported deter_verified",
          [(c, quota[c, "reported"][9], quota[c, "reported"][8], quota[c, "verified"][9])
           for c in (0, 30, 50, 60, 100)])


def learning(root, work):
    estimates = {a: tuple(100 * float(v) for v in values)
                 for a, ref, metric, *values in rows(root, "111-paid-learning")
                 if ref == "-" and metric == "late"}
    for rate in (0, 60, 100):
        table(work / f"late{rate}.dat", "audits mean_pct lower_pct upper_pct",
              [(b, *estimates[f"c{rate}-b{b}-uniform"]) for b in range(5)])
    arms = ["c100-b1-uniform", "c100-b1-adaptive", "c100-b4-uniform", "c100-b4-adaptive"]
    trace = {(int(t), a): 100 * float(y)
             for a, t, m, y in rows(root, "111-paid-learning.trace")
             if a in arms and m == "deviation"}
    times = sorted({t for t, a in trace})
    table(work / "paths.dat", "window " + " ".join(arms),
          [(t, *(trace[t, a] for a in arms)) for t in times])


def market(root, work):
    capture = {(int(x[1]), x[0]): 100 * float(x[6]) for x in rows(root, "124-review")}
    policies = ("uniform", "volume", "recent", "oracle")
    table(work / "review.dat", "budget " + " ".join(policies),
          [(b, *(capture[b, policy] for policy in policies)) for b in (1, 3, 5, 10)])
    errors = {(x[1], x[0]): x[11] for x in rows(root, "125-dispatch") if x[2] == "test"}
    rules = ("proportional", "merit", "local")
    table(work / "dispatch.dat", "rule known_total fitted_total",
          [(i, errors[r, "known"], errors[r, "forecast"]) for i, r in enumerate(rules)])


def run(args, work):
    env = dict(os.environ, SOURCE_DATE_EPOCH="1704067200", FORCE_SOURCE_DATE="1")
    result = subprocess.run(args, cwd=work, env=env, text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT)
    if result.returncode or (args[0] == "gnuplot" and "warning" in result.stdout.lower()):
        raise RuntimeError(f"{' '.join(args)}\n{result.stdout[-1800:]}")


def build(results, gb_results, dest):
    for tool in ("gnuplot", "pdflatex"):
        if not shutil.which(tool):
            raise SystemExit(f"Install {tool} to rebuild the manuscript figures.")
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        incentives(results, work)
        learning(results, work)
        market(gb_results, work)
        for script in PLOTS.glob("*.gp"):
            shutil.copy(script, work)
        # Generate the support files matching the installed Lua terminal locally.
        run(["gnuplot", "-e", "set term lua tikz createstyle"], work)
        for name in FIGURES:
            run(["gnuplot", name + ".gp"], work)
            run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
                 "-no-shell-escape", name + ".tex"], work)
        dest.mkdir(parents=True, exist_ok=True)
        for name in FIGURES:
            shutil.copyfile(work / (name + ".pdf"), dest / (name + ".pdf"))
            print(dest / (name + ".pdf"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=ROOT / "results/paper")
    parser.add_argument("--gb-results", type=Path, default=ROOT / "gb/results")
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    build(args.results, args.gb_results, args.output_dir or args.results / "figures")
