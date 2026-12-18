#!/usr/bin/env python3
"""Independent Python mirror of the MATLAB Mamdani system StudentStressFES.

Why this exists: the MATLAB scripts in ../matlab are the deliverable, but a
second implementation lets us (1) design and audit the rule base without a
MATLAB licence, (2) produce the expected numbers that matlab/validate_and_test.m
compares against and the LaTeX tables of the report, and (3) on request, render
preview figures and the .fis file on a machine without MATLAB. Previews carry
a small "Python preview" tag and replace the MATLAB exports, so they are not
written by default.

The single source of truth is matlab/build_fis.m: this script parses its
variable and rule tables, so the two can never silently diverge.

The inference replicates MATLAB evalfis for a mamfis object with default
options: min AND, rule weight multiplied into the firing strength, min
implication, max aggregation, 101 output sample points, and the defuzz.m
formulas for centroid, bisector and mom.

Usage:
    python3 tools/fis_mirror.py            # audits, expected values, LaTeX tables
    python3 tools/fis_mirror.py checks     # audits only, no files written
    python3 tools/fis_mirror.py previews   # also .fis and preview figures
                                           # (overwrites the MATLAB outputs)
"""
from __future__ import annotations

import csv
import itertools
import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BUILD_SCRIPT = ROOT / "matlab" / "build_fis.m"
FIS_FILE = ROOT / "matlab" / "fis" / "par_2_fis_SohamChakrabortyLuisDavidLandichoAntonio.fis"
EXPECTED_DIR = ROOT / "matlab" / "test_cases"
FIG_DIR = ROOT / "report" / "figures"
TAB_DIR = ROOT / "report" / "tables"
DATA = ROOT / "data" / "student_stress_sleep_screen.csv"

N_SAMPLES = 101  # MATLAB evalfisOptions default NumSamplePoints

# Short names used in tables and figures
SHORT = {"SleepDuration": "Sleep", "ScreenTime": "Screen", "StudyLoad": "Study",
         "PhysicalActivity": "Activity", "AcademicPressure": "Pressure",
         "StressLevel": "Stress"}
UNITS = {"SleepDuration": "h/night", "ScreenTime": "h/day", "StudyLoad": "h/week",
         "PhysicalActivity": "min/week", "AcademicPressure": "points (0-10)",
         "StressLevel": "index (0-100)"}

# ===========================================================================
# 1. Specification parsed from matlab/build_fis.m
# ===========================================================================

def parse_build_script(path: Path = BUILD_SCRIPT) -> dict:
    text = path.read_text()
    system = dict(re.findall(r'"(AndMethod|OrMethod|ImplicationMethod|AggregationMethod|'
                             r'DefuzzificationMethod|Name)",\s*"([^"]+)"', text))
    var_pat = re.compile(r'"(\w+)",\s*\[([-\d.\s]+)\],\s*\{(.*?)\}', re.S)
    lab_pat = re.compile(r'"(\w+)",\s*\[([-\d.\s]+)\]')
    variables = []
    for name, rng, body in var_pat.findall(text):
        labels = [(lab, [float(v) for v in par.split()]) for lab, par in lab_pat.findall(body)]
        variables.append({"name": name, "range": [float(v) for v in rng.split()], "labels": labels})
    inputs, output = variables[:-1], variables[-1]
    assert len(inputs) == 5 and output["name"] == "StressLevel", "unexpected build_fis.m layout"
    rule_pat = re.compile(r'^\s*' + r',\s*'.join([r'"([\w-]+)"'] * 6) + r',\s*([\d.]+)\s*%\s*R(\d+)',
                          re.M)
    rules = []
    for m in rule_pat.finditer(text):
        g = m.groups()
        ante = []
        for i, lab in enumerate(g[:5]):
            names = [l for l, _ in inputs[i]["labels"]]
            ante.append(0 if lab == "-" else names.index(lab) + 1)
        out_names = [l for l, _ in output["labels"]]
        rules.append({"id": int(g[7]), "ante": ante, "cons": out_names.index(g[5]) + 1,
                      "weight": float(g[6])})
    assert [r["id"] for r in rules] == list(range(1, len(rules) + 1)), "rule ids must be R1..Rn"
    return {"name": system["Name"], "and": system["AndMethod"], "or": system["OrMethod"],
            "imp": system["ImplicationMethod"], "agg": system["AggregationMethod"],
            "defuzz": system["DefuzzificationMethod"], "inputs": inputs, "output": output,
            "rules": rules}


def fmt(v: float) -> str:
    return f"{v:g}"


def write_fis(spec: dict, path: Path = FIS_FILE) -> None:
    """Writes the spec in the text format produced by MATLAB writeFIS."""
    lines = ["[System]", f"Name='{spec['name']}'", "Type='mamdani'", "Version=2.0",
             f"NumInputs={len(spec['inputs'])}", "NumOutputs=1", f"NumRules={len(spec['rules'])}",
             f"AndMethod='{spec['and']}'", f"OrMethod='{spec['or']}'", f"ImpMethod='{spec['imp']}'",
             f"AggMethod='{spec['agg']}'", f"DefuzzMethod='{spec['defuzz']}'", ""]

    def block(tag, var):
        out = [f"[{tag}]", f"Name='{var['name']}'",
               f"Range=[{' '.join(fmt(v) for v in var['range'])}]", f"NumMFs={len(var['labels'])}"]
        for j, (lab, p) in enumerate(var["labels"], 1):
            if p[1] == p[2]:
                out.append(f"MF{j}='{lab}':'trimf',[{fmt(p[0])} {fmt(p[1])} {fmt(p[3])}]")
            else:
                out.append(f"MF{j}='{lab}':'trapmf',[{' '.join(fmt(v) for v in p)}]")
        return out + [""]

    for i, var in enumerate(spec["inputs"], 1):
        lines += block(f"Input{i}", var)
    lines += block("Output1", spec["output"])
    lines.append("[Rules]")
    for r in spec["rules"]:
        lines.append(f"{' '.join(str(a) for a in r['ante'])}, {r['cons']} ({fmt(r['weight'])}) : 1")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n")


# ===========================================================================
# 2. Mamdani inference (MATLAB-compatible)
# ===========================================================================

def mf(x, p):
    """Membership of x in the (a,b,c,d) set p (trimf when b == c). Vectorised."""
    a, b, c, d = p
    x = np.asarray(x, dtype=float)
    y = np.zeros_like(x)
    y[(x >= b) & (x <= c)] = 1.0
    if b > a:
        m = (x >= a) & (x < b)
        y[m] = (x[m] - a) / (b - a)
    if d > c:
        m = (x > c) & (x <= d)
        y[m] = (d - x[m]) / (d - c)
    return y


def fuzzify(spec, x):
    return [[float(mf(x[i], p)) for _, p in var["labels"]] for i, var in enumerate(spec["inputs"])]


def evaluate(spec, x):
    mu = fuzzify(spec, x)
    ante, firing = [], []
    for r in spec["rules"]:
        vals = [mu[i][a - 1] for i, a in enumerate(r["ante"]) if a > 0]
        ante.append(min(vals))
        firing.append(r["weight"] * min(vals))
    lo, hi = spec["output"]["range"]
    y = np.linspace(lo, hi, N_SAMPLES)
    out_mf = [mf(y, p) for _, p in spec["output"]["labels"]]
    rule_out = np.array([np.minimum(f, out_mf[r["cons"] - 1]) for f, r in zip(firing, spec["rules"])])
    agg = rule_out.max(axis=0)
    return {"mu": mu, "ante": np.array(ante), "firing": np.array(firing), "y": y,
            "rule_out": rule_out, "agg": agg, "centroid": defuzz(y, agg, "centroid"),
            "bisector": defuzz(y, agg, "bisector"), "mom": defuzz(y, agg, "mom"),
            "som": defuzz(y, agg, "som"), "lom": defuzz(y, agg, "lom")}


def defuzz(y, m, kind):
    """Same formulas as MATLAB defuzz.m on a sampled universe."""
    if np.sum(m) == 0:
        return float((y[0] + y[-1]) / 2.0)
    if kind == "centroid":
        return float(np.sum(y * m) / np.sum(m))
    if kind == "bisector":
        half, acc = np.sum(m) / 2.0, 0.0
        for k in range(len(m)):
            acc += m[k]
            if acc >= half:
                return float(y[k])
    if kind == "mom":
        return float(np.mean(y[m == m.max()]))
    if kind == "som":
        return float(np.min(y[m == m.max()]))
    if kind == "lom":
        return float(np.max(y[m == m.max()]))
    raise ValueError(kind)


def crisp_label(spec, value):
    """Output label with the largest membership at the defuzzified value (ties -> Medium)."""
    mus = [float(mf(value, p)) for _, p in spec["output"]["labels"]]
    best = max(mus)
    names = [l for l, _ in spec["output"]["labels"]]
    winners = [n for n, m in zip(names, mus) if abs(m - best) < 1e-12]
    return "Medium" if len(winners) > 1 else winners[0]


# ===========================================================================
# 3. Audits for Tasks 1 and 2
# ===========================================================================

def check_partition(spec):
    res = {}
    for var in spec["inputs"] + [spec["output"]]:
        x = np.linspace(*var["range"], 1001)
        s = sum(mf(x, p) for _, p in var["labels"])
        res[var["name"]] = float(np.max(np.abs(s - 1)))
    return res


def coverage(spec):
    rows = []
    for combo in itertools.product((1, 2, 3), repeat=5):
        match = [r for r in spec["rules"]
                 if all(a == 0 or a == c for a, c in zip(r["ante"], combo))]
        cons = sorted({r["cons"] for r in match})
        rows.append({"combo": combo, "rules": [r["id"] for r in match], "cons": cons})
    return rows


def risk_monotonicity(spec, cov):
    """Counts label-level violations: raising one risk factor must not lower stress.
    Risk grows with: shorter sleep, more screen, more study, less activity, more pressure."""
    table = {row["combo"]: (row["cons"][0] if row["cons"] else 0) for row in cov}
    step = [-1, +1, +1, -1, +1]
    bad = []
    for combo, out in table.items():
        if out == 0:
            continue
        for i in range(5):
            nxt = list(combo)
            nxt[i] += step[i]
            nxt_out = table[tuple(nxt)] if 1 <= nxt[i] <= 3 else 0
            if nxt_out != 0 and nxt_out < out:
                bad.append((combo, i))
    return bad


# ===========================================================================
# 4. Test students (Task 4) and dataset mapping
# ===========================================================================

STUDENTS = [
    {"id": 1, "name": "Student 1", "source": "CSV S014", "x": [8.0, 2.9, 16.8, 240, 2.0],
     "csv": "Low"},
    {"id": 2, "name": "Student 2", "source": "CSV S009", "x": [4.0, 7.6, 53.9, 30, 9.0],
     "csv": "High"},
    {"id": 3, "name": "Student 3", "source": "Invented",
     "x": [6.0, 7.0, 39.0, 112.5, 6.25], "csv": None},
    {"id": 4, "name": "Student 4", "source": "From CSV S004",
     "x": [7.2, 11.4, 46.0, 200, 3.5], "csv": "Medium"},
]

# What-if variants used in the Task 4 discussion (one or two inputs changed)
WHATIF = [
    ("4a", "Student 4 with the original S004 pressure (8)", [7.2, 11.4, 46.0, 200, 8.0]),
    ("4b", "Student 4 without exercise (75 min/week)", [7.2, 11.4, 46.0, 75, 3.5]),
    ("2a", "Student 2 active (225 min/week)", [4.0, 7.6, 53.9, 225, 9.0]),
    ("2b", "Student 2 active and low pressure (2)", [4.0, 7.6, 53.9, 225, 2.0]),
    ("3a", "Student 3 with low pressure (2)", [6.0, 7.0, 39.0, 112.5, 2.0]),
]

PA_MAP = {"No": 75.0, "Yes": 225.0}          # midpoints of the WHO bands [0,150) and [150,300]
AP_MAP = {"Low": 2.0, "Medium": 5.0, "High": 8.0}


def dataset_inputs():
    rows = list(csv.DictReader(DATA.open()))
    out = []
    for r in rows:
        x = [float(r["sleep_hours"]), float(r["screen_time_hours"]), 7 * float(r["study_hours"]),
             PA_MAP[r["physical_activity"]], AP_MAP[r["academic_pressure"]]]
        out.append((r["student_id"], x, r["stress_level"]))
    return out


# ===========================================================================
# 5. Outputs: expected CSVs for MATLAB, LaTeX tables, preview figures
# ===========================================================================

def write_expected(spec, results, ds, ds_results):
    EXPECTED_DIR.mkdir(parents=True, exist_ok=True)
    with (EXPECTED_DIR / "students.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["student", "sleep", "screen", "study", "activity", "pressure",
                    "centroid", "bisector", "mom", "som", "lom", "label"])
        for s, res in zip(STUDENTS, results):
            w.writerow([s["id"], *s["x"], f"{res['centroid']:.10f}", f"{res['bisector']:.10f}",
                        f"{res['mom']:.10f}", f"{res['som']:.10f}", f"{res['lom']:.10f}",
                        crisp_label(spec, res["centroid"])])
    with (EXPECTED_DIR / "rule_firing.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["student", "rule", "antecedent", "weight", "firing"])
        for s, res in zip(STUDENTS, results):
            for r, a, fs in zip(spec["rules"], res["ante"], res["firing"]):
                w.writerow([s["id"], r["id"], f"{a:.10f}", r["weight"], f"{fs:.10f}"])
    with (EXPECTED_DIR / "whatif.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["variant", "sleep", "screen", "study", "activity", "pressure", "centroid", "label"])
        for case, _, x in WHATIF:
            res = evaluate(spec, x)
            w.writerow([case, *x, f"{res['centroid']:.10f}", crisp_label(spec, res["centroid"])])
    with (EXPECTED_DIR / "dataset.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["student_id", "sleep", "screen", "study", "activity", "pressure",
                    "csv_label", "centroid", "label"])
        for (sid, x, lab), res in zip(ds, ds_results):
            w.writerow([sid, *x, lab, f"{res['centroid']:.10f}", crisp_label(spec, res["centroid"])])


def main(argv):
    if argv[1:] not in ([], ["checks"], ["previews"]):
        print("Usage: python3 tools/fis_mirror.py [checks|previews]", file=sys.stderr)
        sys.exit(2)
    spec = parse_build_script()
    part = check_partition(spec)
    cov = coverage(spec)
    hist = Counter(len(r["rules"]) for r in cov)
    conflicts = [r for r in cov if len(r["cons"]) > 1]
    uncovered = [r for r in cov if not r["rules"]]
    mono = risk_monotonicity(spec, cov)
    lengths = Counter(sum(a > 0 for a in r["ante"]) for r in spec["rules"])
    print(f"{spec['name']}: {len(spec['inputs'])} inputs, {len(spec['rules'])} rules")
    print("partition max |sum mu - 1|:", {SHORT[k]: v for k, v in part.items()})
    print(f"coverage: {243 - len(uncovered)}/243, rules matched per combo {dict(sorted(hist.items()))},"
          f" conflicts {len(conflicts)}, monotonicity violations {len(mono)}")
    print("rule lengths:", dict(sorted(lengths.items())))
    results = [evaluate(spec, s["x"]) for s in STUDENTS]
    for s, res in zip(STUDENTS, results):
        active = [(r["id"], round(fs, 4)) for r, fs in zip(spec["rules"], res["firing"]) if fs > 0]
        print(f"{s['name']}: centroid={res['centroid']:.4f} bisector={res['bisector']:.1f} "
              f"mom={res['mom']:.2f} som={res['som']:.0f} lom={res['lom']:.0f} -> "
              f"{crisp_label(spec, res['centroid'])}; active={active}")
    ds = dataset_inputs()
    ds_results = [evaluate(spec, x) for _, x, _ in ds]
    preds = [(lab, crisp_label(spec, res["centroid"])) for (_, _, lab), res in zip(ds, ds_results)]
    agree = sum(a == b for a, b in preds)
    print(f"dataset agreement: {agree}/{len(ds)}")
    if argv[1:] == ["checks"]:
        return
    # MATLAB (build_fis.m, validate_and_test.m) writes the .fis file and the
    # figures; the mirror only replaces them when asked for previews.
    previews = argv[1:] == ["previews"]
    if previews:
        write_fis(spec)
    write_expected(spec, results, ds, ds_results)
    summary = {"partition": part, "coverage_hist": dict(hist), "conflicts": len(conflicts),
               "uncovered": len(uncovered), "monotonicity_violations": len(mono),
               "lengths": dict(lengths), "dataset_agreement": agree}
    (EXPECTED_DIR / "audit_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    import report_assets  # noqa: E402  (figures and LaTeX tables)
    report_assets.build_all(spec, cov, results, ds, preds, previews=previews)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main(sys.argv)
