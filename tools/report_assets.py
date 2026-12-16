"""LaTeX tables and optional preview figures for the report, from the Python mirror.

Tables and numeric macros always go to report/tables/. Preview figures are
only drawn on request (previews=True): they use the same file names as the
figures that matlab/validate_and_test.m exports, so drawing them replaces the
MATLAB figures. Each preview carries a small corner tag so it is never
mistaken for a MATLAB export.
"""
from __future__ import annotations

import itertools
from collections import Counter

import numpy as np

from fis_mirror import (FIG_DIR, SHORT, STUDENTS, TAB_DIR, UNITS, WHATIF,
                        crisp_label, evaluate, mf)

# Palette (validated with the dataviz skill's validator): categorical slots 1-3
# for the three labels of each input, a one-hue ordinal ramp for stress classes.
LABEL_COLORS = ["#257de0", "#f47230", "#00b894"]
STRESS_COLORS = ["#84b9f3", "#257de0", "#0f4a96"]
INK, INK2, GRID = "#191919", "#666666", "#e3e3e3"
TAG = "Python preview (replaced by MATLAB export)"

plt = None
mcm = None


def _init_mpl():
    global plt, mcm
    if plt is not None:
        return
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as _plt
    from matplotlib import cm as _mcm
    _plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 8.5, "axes.edgecolor": INK2,
        "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
        "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
        "savefig.dpi": 200, "figure.dpi": 100,
    })
    plt, mcm = _plt, _mcm


def tag(fig):
    fig.text(0.995, 0.004, TAG, ha="right", va="bottom", fontsize=6, color="#9c9c9c")


def save(fig, sub, name):
    path = FIG_DIR / sub / name
    path.parent.mkdir(parents=True, exist_ok=True)
    tag(fig)
    fig.savefig(path, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)


# ===========================================================================
# Task 1: membership functions
# ===========================================================================

def plot_var(ax, var, colors, x0=None, mus=None):
    x = np.linspace(*var["range"], 1001)
    total = np.zeros_like(x)
    for j, ((lab, p), c) in enumerate(zip(var["labels"], colors)):
        y = mf(x, p)
        total += y
        ax.plot(x, y, color=c, lw=1.8)
        ha = "left" if j == 0 else ("right" if j == 2 else "center")
        if j == 0:
            xt = var["range"][0] + 0.01 * (var["range"][1] - var["range"][0])
        elif j == 2:
            xt = var["range"][1] - 0.01 * (var["range"][1] - var["range"][0])
        else:
            xt = (p[1] + p[2]) / 2
        ax.text(xt, 1.05, lab, ha=ha, va="bottom", fontsize=7.5, color=INK)
    ax.plot(x, total, ls=(0, (4, 3)), lw=1.0, color=INK2)
    ax.set_xlim(*var["range"])
    ax.set_ylim(0, 1.22)
    ax.set_yticks([0, 0.5, 1])
    ax.set_xlabel(f"{var['name']} [{UNITS[var['name']]}]")
    if x0 is not None:
        ax.axvline(x0, color="#ec4647", lw=1.2)
        for (lab, p), c, m in zip(var["labels"], colors, mus):
            if m > 0:
                ax.plot([x0], [m], "o", ms=4.5, color=c, mec="white", mew=0.8, zorder=5)


def fig_mfs(spec):
    fig, axes = plt.subplots(3, 2, figsize=(7.0, 6.2))
    for ax, var in zip(axes.flat, spec["inputs"] + [spec["output"]]):
        colors = STRESS_COLORS if var is spec["output"] else LABEL_COLORS
        plot_var(ax, var, colors)
        ax.set_ylabel(r"$\mu(x)$")
    axes.flat[0].plot([], [], ls=(0, (4, 3)), color=INK2, label=r"$\sum_i \mu_i(x) = 1$")
    axes.flat[0].legend(loc="center right", fontsize=7, frameon=False)
    fig.tight_layout(h_pad=1.2)
    save(fig, "task1", "mf_all_variables.png")


# ===========================================================================
# Task 2: coverage map of the 243 label combinations
# ===========================================================================

def fig_coverage(spec, cov):
    ab = lambda name: "Mod" if name == "Moderate" else name  # noqa: E731
    lab = lambda v, k: v["labels"][k - 1][0]  # noqa: E731
    ins = spec["inputs"]
    rows = list(itertools.product((1, 2, 3), (1, 2, 3), (1, 2, 3)))  # Sleep, Screen, Activity
    cols = list(itertools.product((1, 2, 3), (1, 2, 3)))  # Pressure, Study
    table = {r["combo"]: r for r in cov}
    grid = np.zeros((len(rows), len(cols)))
    fig, ax = plt.subplots(figsize=(7.0, 7.4))
    ax.grid(False)
    for i, (s, t, a) in enumerate(rows):
        for j, (p, l) in enumerate(cols):
            e = table[(s, t, l, a, p)]
            cons_val = e["cons"][0] if e["cons"] else 0
            grid[i, j] = cons_val
            ids = ",".join(str(k) for k in e["rules"])
            dark = cons_val >= 2
            ax.text(j, i, ids, ha="center", va="center", fontsize=6.4,
                    color="white" if dark else INK)
    from matplotlib.colors import ListedColormap
    ax.imshow(grid, cmap=ListedColormap(STRESS_COLORS), vmin=0.5, vmax=3.5, aspect="auto")
    for k in range(len(cols) + 1):
        ax.axvline(k - 0.5, color="white", lw=2.0 if k % 3 == 0 else 0.6)
    for k in range(len(rows) + 1):
        ax.axhline(k - 0.5, color="white", lw=2.0 if k % 9 == 0 else (1.2 if k % 3 == 0 else 0.4))
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels([f"P {ab(lab(ins[4], p))}\nL {ab(lab(ins[2], l))}" for p, l in cols], fontsize=6.8)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f"S {ab(lab(ins[0], s))} | T {ab(lab(ins[1], t))} | A {ab(lab(ins[3], a))}"
                        for s, t, a in rows], fontsize=6.8)
    ax.tick_params(length=0)
    ax.xaxis.tick_top()
    for spine in ax.spines.values():
        spine.set_visible(False)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in STRESS_COLORS]
    ax.legend(handles, [f"Stress {n}" for n, _ in spec["output"]["labels"]], ncol=3,
              loc="upper center", bbox_to_anchor=(0.5, -0.01), frameon=False, fontsize=7.5)
    fig.tight_layout()
    save(fig, "task2", "coverage_map.png")


# ===========================================================================
# Task 3: structure and rule surfaces
# ===========================================================================

def fig_structure(spec):
    fig, ax = plt.subplots(figsize=(7.0, 3.0))
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    for i, var in enumerate(spec["inputs"]):
        y = 5.4 - i * 1.2
        ax.add_patch(plt.Rectangle((0.1, y - 0.4), 2.6, 0.8, fc="#eef5fd", ec=LABEL_COLORS[0], lw=1))
        ax.text(1.4, y, f"{var['name']} (3)", ha="center", va="center", fontsize=8)
        ax.annotate("", xy=(3.8, 3.0), xytext=(2.7, y), arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
    ax.add_patch(plt.Rectangle((3.8, 1.8), 2.6, 2.4, fc="white", ec=INK, lw=1.2))
    ax.text(5.1, 3.0, f"{spec['name']}\n\n(mamdani)\n\n{len(spec['rules'])} rules", ha="center",
            va="center", fontsize=8.5)
    ax.annotate("", xy=(7.4, 3.0), xytext=(6.4, 3.0), arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
    ax.add_patch(plt.Rectangle((7.4, 2.6), 2.5, 0.8, fc="#eef5fd", ec=STRESS_COLORS[2], lw=1))
    ax.text(8.65, 3.0, "StressLevel (3)", ha="center", va="center", fontsize=8)
    save(fig, "task3", "fis_structure.png")


SURFACES = [
    # file, x index, y index, reference input vector (NaN for the plotted pair)
    ("surf_sleep_screen.png", 0, 1, [np.nan, np.nan, 34, 150, 5]),
    ("surf_pressure_study_modsleep.png", 4, 2, [6.5, 3, np.nan, 225, np.nan]),
    ("surf_pressure_study_longsleep.png", 4, 2, [8.5, 3, np.nan, 225, np.nan]),
    ("surf_screen_activity_shortsleep.png", 1, 3, [5.0, np.nan, 34, np.nan, 5]),
    ("surf_screen_activity_longsleep.png", 1, 3, [8.5, np.nan, 34, np.nan, 5]),
    ("surf_sleep_pressure.png", 0, 4, [np.nan, 3, 34, 150, np.nan]),
]
GRID_POINTS = 31


def surface(spec, ix, iy, ref):
    xs = np.linspace(*spec["inputs"][ix]["range"], GRID_POINTS)
    ys = np.linspace(*spec["inputs"][iy]["range"], GRID_POINTS)
    Z = np.zeros((len(ys), len(xs)))
    for a, yv in enumerate(ys):
        for b, xv in enumerate(xs):
            v = list(ref)
            v[ix], v[iy] = xv, yv
            Z[a, b] = evaluate(spec, v)["centroid"]
    return xs, ys, Z


def fig_surfaces(spec, draw=True):
    stats = {}
    for name, ix, iy, ref in SURFACES:
        xs, ys, Z = surface(spec, ix, iy, ref)
        stats[name] = (float(Z.min()), float(Z.max()))
        if not draw:
            continue
        X, Y = np.meshgrid(xs, ys)
        fig = plt.figure(figsize=(3.4, 2.9))
        ax = fig.add_subplot(projection="3d")
        ax.plot_surface(X, Y, Z, cmap=mcm.Blues, vmin=-10, vmax=100, edgecolor="#4a4a4a",
                        linewidth=0.15, antialiased=True)
        ax.set_xlabel(SHORT[spec["inputs"][ix]["name"]], fontsize=8, labelpad=1)
        ax.set_ylabel(SHORT[spec["inputs"][iy]["name"]], fontsize=8, labelpad=1)
        ax.set_zlabel("StressLevel", fontsize=8, labelpad=0)
        ax.set_zlim(0, 100)
        ax.tick_params(labelsize=6.5, pad=0)
        ax.view_init(elev=28, azim=-130 if ix in (4, 1) else -60)
        fig.subplots_adjust(left=0, right=0.93, bottom=0.04, top=1)
        save(fig, "task3", name)
    return stats


# ===========================================================================
# Task 4: per-student inference figures
# ===========================================================================

def fig_student(spec, s, res):
    fig = plt.figure(figsize=(7.0, 4.4))
    gs = fig.add_gridspec(2, 5, height_ratios=[1, 1.45], hspace=0.75, wspace=0.42)
    for i, var in enumerate(spec["inputs"]):
        ax = fig.add_subplot(gs[0, i])
        plot_var(ax, var, LABEL_COLORS, x0=s["x"][i], mus=res["mu"][i])
        ax.set_xlabel(f"{SHORT[var['name']]} = {s['x'][i]:g}", fontsize=7.5)
        ax.tick_params(labelsize=6)
        for txt in list(ax.texts):
            txt.remove()
        ax.set_ylim(0, 1.08)
        if i:
            ax.set_yticklabels([])
    handles = [plt.Line2D([], [], color=c, lw=1.8) for c in LABEL_COLORS]
    handles.append(plt.Line2D([], [], color="#ec4647", lw=1.2))
    fig.legend(handles, ["label 1 (Short / Low / Light)", "label 2 (Moderate)",
                         "label 3 (Long / High / Heavy)", "crisp input"],
               loc="center", bbox_to_anchor=(0.5, 0.525), ncol=4, frameon=False, fontsize=7)
    # firing strengths of the active rules
    ax = fig.add_subplot(gs[1, :2])
    active = [(r, f) for r, f in zip(spec["rules"], res["firing"]) if f > 0]
    ids = [f"R{r['id']}" for r, _ in active]
    ax.barh(range(len(active)), [f for _, f in active], height=0.62,
            color=[STRESS_COLORS[r["cons"] - 1] for r, _ in active])
    ax.set_yticks(range(len(active)))
    ax.set_yticklabels(ids, fontsize=7)
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_xlabel("firing strength = weight x min(memberships)", fontsize=7.5)
    for k, (_, f) in enumerate(active):
        ax.text(f + 0.015, k, f"{f:.3f}", va="center", fontsize=6.5, color=INK)
    ax.grid(axis="y", visible=False)
    # aggregated output
    ax = fig.add_subplot(gs[1, 2:])
    y = res["y"]
    for c in (1, 2, 3):
        rows = [k for k, r in enumerate(spec["rules"]) if r["cons"] == c and res["firing"][k] > 0]
        if rows:
            clip = res["rule_out"][rows].max(axis=0)
            ax.fill_between(y, clip, color=STRESS_COLORS[c - 1], alpha=0.55, lw=0,
                            label=f"{spec['output']['labels'][c - 1][0]} (clipped)")
    for (_, p), c in zip(spec["output"]["labels"], STRESS_COLORS):
        ax.plot(y, mf(y, p), color=c, lw=0.8, ls=(0, (3, 2)))
    ax.plot(y, res["agg"], color=INK, lw=1.4, label="aggregated (max)")
    for key, ls in (("centroid", "-"), ("bisector", "--"), ("mom", ":")):
        ax.axvline(res[key], color="#ec4647", ls=ls, lw=1.2, label=f"{key} {res[key]:.2f}")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 1.15)
    ax.set_xlabel("StressLevel [index]", fontsize=7.5)
    ax.legend(fontsize=6.3, frameon=False, loc="upper left" if res["centroid"] > 50 else "upper right")
    save(fig, "task4", f"student{s['id']}_inference.png")


# ===========================================================================
# LaTeX tables and numeric macros
# ===========================================================================

BASIS = {1: "D, G, C", 2: "D, G", 3: "C, X", 4: "G, S", 5: "D, G", 6: "D, G", 7: "C", 8: "C",
         9: "D", 10: "D", 11: "D, B", 12: "D, B", 13: "W, C, X", 14: "D", 15: "B, S", 16: "B, S",
         17: "B, S", 18: "B, X", 19: "B, S", 20: "S, X", 21: "D, H", 22: "D, H", 23: "C, H",
         24: "C, H", 25: "D", 26: "D", 27: "D, C", 28: "D"}
BLOCK = {1: "A", 11: "B", 20: "C"}


def tex_rules(spec):
    ins, out = spec["inputs"], spec["output"]
    lines = []
    for r in spec["rules"]:
        if r["id"] in BLOCK:
            title = {"A": "Block A: short sleep", "B": "Block B: moderate sleep",
                     "C": "Block C: long sleep"}[BLOCK[r["id"]]]
            if r["id"] != 1:
                lines.append(r"\midrule")
            lines.append(rf"\multicolumn{{10}}{{l}}{{\textit{{{title}}}}}\\")
        cells = [ins[i]["labels"][a - 1][0] if a else "--" for i, a in enumerate(r["ante"])]
        cells = [c if c != "--" else r"{\color{gray}--}" for c in cells]
        n = sum(a > 0 for a in r["ante"])
        lines.append(f"R{r['id']} & " + " & ".join(cells) + f" & \\textbf{{{out['labels'][r['cons'] - 1][0]}}}"
                     f" & {n} & {r['weight']:.2f} & {BASIS[r['id']]}\\\\")
    (TAB_DIR / "rules.tex").write_text("\n".join(lines) + "\n")


def tex_mf(spec):
    lines = []
    for var in spec["inputs"] + [spec["output"]]:
        first = True
        for lab, p in var["labels"]:
            kind = r"\texttt{trimf}" if p[1] == p[2] else r"\texttt{trapmf}"
            head = (rf"\multirow{{3}}{{*}}{{\begin{{tabular}}[c]{{@{{}}l@{{}}}}\texttt{{{var['name']}}}\\"
                    rf"\footnotesize [{var['range'][0]:g}, {var['range'][1]:g}] {UNITS[var['name']]}"
                    r"\end{tabular}}") if first else ""
            lines.append(f"{head} & {lab} & ({', '.join(f'{v:g}' for v in p)}) & {kind} \\\\")
            first = False
        lines.append(r"\midrule")
    lines[-1] = r"\bottomrule"
    (TAB_DIR / "mf_params.tex").write_text("\n".join(lines) + "\n")


def tex_students(spec, results):
    ins = spec["inputs"]
    # overview
    rows = []
    for s, res in zip(STUDENTS, results):
        rows.append(f"{s['id']} & {s['source']} & " + " & ".join(f"{v:g}" for v in s["x"]) +
                    f" & {res['centroid']:.2f} & {res['bisector']:.0f} & {res['mom']:.1f} & "
                    f"\\textbf{{{crisp_label(spec, res['centroid'])}}} & {s['csv'] or '--'}\\\\")
    (TAB_DIR / "students_overview.tex").write_text("\n".join(rows) + "\n")
    for s, res in zip(STUDENTS, results):
        mem = []
        for i, var in enumerate(ins):
            parts = [f"{lab} {m:.3g}" for (lab, _), m in zip(var["labels"], res["mu"][i]) if m > 0]
            mem.append(f"{SHORT[var['name']]} = {s['x'][i]:g}: " + ", ".join(parts))
        (TAB_DIR / f"student{s['id']}_memberships.tex").write_text("; ".join(mem) + ".\n")
        act = []
        for r, a, f in zip(spec["rules"], res["ante"], res["firing"]):
            if f <= 0:
                continue
            prem = []
            for i, idx in enumerate(r["ante"]):
                if idx:
                    m = res["mu"][i][idx - 1]
                    prem.append(f"{SHORT[ins[i]['name']]} {ins[i]['labels'][idx - 1][0]} ({m:.3g})")
            act.append(f"R{r['id']} & " + r" $\wedge$ ".join(prem) +
                       f" & {spec['output']['labels'][r['cons'] - 1][0]} & {a:.3f} & {r['weight']:.2f}"
                       f" & {f:.3f}\\\\")
        (TAB_DIR / f"student{s['id']}_rules.tex").write_text("\n".join(act) + "\n")


def tex_whatif(spec):
    rows = []
    for case, desc, x in WHATIF:
        res = evaluate(spec, x)
        act = ", ".join(f"R{r['id']} ({f:.2f})" for r, f in zip(spec["rules"], res["firing"]) if f > 0)
        rows.append(f"{case} & {desc} & {res['centroid']:.2f} & {crisp_label(spec, res['centroid'])} & {act}\\\\")
    (TAB_DIR / "whatif.tex").write_text("\n".join(rows) + "\n")


def tex_numbers(spec, cov, results, ds, preds, neutral_preds):
    hist = Counter(len(r["rules"]) for r in cov)
    lengths = Counter(sum(a > 0 for a in r["ante"]) for r in spec["rules"])
    outs = Counter(r["cons"] for r in spec["rules"])
    weights = Counter(r["weight"] for r in spec["rules"])
    agree = sum(a == b for a, b in preds)
    agree_n = sum(a == b for a, b in neutral_preds)
    cls = Counter(r["cons"][0] for r in cov if r["cons"])
    m = {
        "NumRules": len(spec["rules"]), "CombosOne": hist.get(1, 0), "CombosTwo": hist.get(2, 0),
        "LenTwo": lengths.get(2, 0), "LenThree": lengths.get(3, 0), "LenFour": lengths.get(4, 0),
        "RulesLow": outs[1], "RulesMedium": outs[2], "RulesHigh": outs[3],
        "WeightOne": weights[1.0], "WeightEightyFive": weights[0.85], "WeightSeventy": weights[0.7],
        "CellsLow": cls[1], "CellsMedium": cls[2], "CellsHigh": cls[3],
        "AgreeAll": agree, "AgreeAllPct": f"{100 * agree / len(ds):.1f}",
        "AgreeNeutral": agree_n, "AgreeNeutralPct": f"{100 * agree_n / len(ds):.1f}",
    }
    for k, (s, res) in enumerate(zip(STUDENTS, results), 1):
        w = "ABCD"[k - 1]
        m[f"Cent{w}"] = f"{res['centroid']:.2f}"
        m[f"Bis{w}"] = f"{res['bisector']:.0f}"
        m[f"Mom{w}"] = f"{res['mom']:.1f}"
        m[f"Som{w}"] = f"{res['som']:.0f}"
        m[f"Lom{w}"] = f"{res['lom']:.0f}"
        m[f"Label{w}"] = crisp_label(spec, res["centroid"])
        m[f"Active{w}"] = int(np.sum(res["firing"] > 0))
    lines = [f"\\newcommand{{\\v{k}}}{{{v}}}" for k, v in m.items()]
    (TAB_DIR / "numbers.tex").write_text("\n".join(lines) + "\n")
    # confusion matrices
    names = ["Low", "Medium", "High"]
    for title, pr in (("full", preds), ("neutral", neutral_preds)):
        c = Counter(pr)
        rows = [f"{t} & " + " & ".join(str(c[(t, p)]) for p in names) + f" & {sum(c[(t, p)] for p in names)}\\\\"
                for t in names]
        (TAB_DIR / f"confusion_{title}.tex").write_text("\n".join(rows) + "\n")
    return m


def build_all(spec, cov, results, ds, preds, previews=False):
    TAB_DIR.mkdir(parents=True, exist_ok=True)
    if previews:
        _init_mpl()
        fig_mfs(spec)
        fig_coverage(spec, cov)
        fig_structure(spec)
        stats = fig_surfaces(spec)
        print("surface ranges:", {k: (round(a, 1), round(b, 1)) for k, (a, b) in stats.items()})
        for s, res in zip(STUDENTS, results):
            fig_student(spec, s, res)
    neutral = [(lab, crisp_label(spec, evaluate(spec, [x[0], x[1], x[2], 150, 5])["centroid"]))
               for _, x, lab in ds]
    tex_rules(spec)
    tex_mf(spec)
    tex_students(spec, results)
    tex_whatif(spec)
    m = tex_numbers(spec, cov, results, ds, preds, neutral)
    print("macros:", m)
