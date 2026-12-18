# PAR Assignment 3: a fuzzy expert system to predict stress in students

Planning and Approximate Reasoning (2026-2027), Universitat Rovira i Virgili.
Authors: Soham Chakraborty, Luis David Landicho Antonio.
Brief: [`PAR-FES_26-27.pdf`](PAR-FES_26-27.pdf). Deadline: 18/12/2026, extended from 14/12/2026 in the brief (one member uploads).

`StudentStressFES` is a Mamdani fuzzy rule-based system (MATLAB Fuzzy Logic Toolbox) that
estimates a student's stress level (0 to 100, labels Low / Medium / High) from five inputs with
different scales and units:

| Input | Unit, universe | Labels | Source column |
|--|--|--|--|
| `SleepDuration` | h/night, [4, 9] | Short, Moderate, Long | `sleep_hours` |
| `ScreenTime` | h/day, [2, 12] | Low, Moderate, High | `screen_time_hours` |
| `StudyLoad` | h/week, [14, 56] | Light, Moderate, Heavy | `study_hours` x 7 |
| `PhysicalActivity` | min/week, [0, 300] | Low, Moderate, High | `physical_activity` (No 75, Yes 225) |
| `AcademicPressure` | index, [0, 10] | Low, Moderate, High | `academic_pressure` (2 / 5 / 8) |

Key facts (all checked by `matlab/validate_and_test.m`):

- Every variable is a strong fuzzy partition of `trapmf` / `trimf` sets (max |sum mu - 1| = 0).
- 28 conjunctive rules with 2, 3 or 4 premises and weights 1.00 / 0.85 / 0.70.
- All 243 label combinations covered (210 by one rule, 33 by two rules with the same
  conclusion), 0 conflicts, 0 monotonicity violations.
- Mamdani min / max, min implication, max aggregation, centroid defuzzification.
- With activity and pressure at neutral values the system reproduces the dataset's labelling
  rule for 485 / 500 students; the full system departs from it where the literature says
  activity and pressure matter (310 / 500).

## Repository layout

```
data/        dataset (Kaggle CSV) and its description
docs/        literature summaries and how each source maps to rules
matlab/      build_fis.m, validate_and_test.m, inspect_fis.m, fis/par_2_fis_SohamChakrabortyLuisDavidLandichoAntonio.fis,
             test_cases/ (reference values), results/ (written by the MATLAB run)
report/      par_2_report_SohamChakrabortyLuisDavidLandichoAntonio.tex, references.bib, Makefile, figures/task1..4, tables/ (generated)
tools/       Python mirror of the MATLAB inference (design, cross-checks, preview figures)
submission/  files to upload (report PDF and .fis)
```

## How to run

Requires MATLAB (R2020a or later; verified on R2026b) with the Fuzzy Logic Toolbox. Run from the
repository root so relative paths resolve properly on macOS, Linux, Windows, or MATLAB Online:

```bash
cd /path/to/PAR-FuzzyExpertSystem
matlab -batch "run('matlab/build_fis.m'); run('matlab/validate_and_test.m')"
```

- **MATLAB Desktop / MATLAB Online (any OS):** set the Current Folder to the repository root and run `run('matlab/build_fis.m'); run('matlab/validate_and_test.m')`.
- **macOS (if `matlab` is not on `PATH`):** replace `matlab` with `/Applications/MATLAB_<release>.app/bin/matlab`.
- **Windows (if `matlab` is not on `PATH`):** add `C:\Program Files\MATLAB\<release>\bin` to `PATH` or run from MATLAB Desktop.

This rebuilds `matlab/fis/par_2_fis_SohamChakrabortyLuisDavidLandichoAntonio.fis`, prints every check (the last line must read
`Summary: 0 failed check(s)`), writes `matlab/results/`, and replaces the figures in
`report/figures/` with MATLAB exports. Interactive inspection is described in
[`matlab/README.md`](matlab/README.md).

Build the report (TeX Live or MiKTeX with `pdflatex` + `bibtex`):

```bash
make -C report                                                # Linux / macOS
cd report && pdflatex main && bibtex main && pdflatex main && pdflatex main   # Windows / without make
```

## About the Python mirror

`tools/fis_mirror.py` is an independent re-implementation of MATLAB's Mamdani inference that parses
the tables in `matlab/build_fis.m`, so `build_fis.m` stays the only definition of the system. It was
used to design and audit the rule base, and it writes `matlab/test_cases/*.csv` (the values the MATLAB
script checks against) and the LaTeX tables in `report/tables/`. The `.fis` file and every figure
in `report/figures/` come from MATLAB R2026b, where all checks pass
(`matlab/results/validation_log.txt`). The `.fis` file was also evaluated with the GNU Octave fuzzy
logic toolkit: on 504 inputs Octave and the mirror agree to 1e-12 when they use the same integration
rule.

```bash
python3 tools/fis_mirror.py            # audits, expected values and LaTeX tables
python3 tools/fis_mirror.py checks     # audits only, no files written
python3 tools/fis_mirror.py previews   # also the .fis and preview figures (replaces MATLAB's)
```

Requirements: Python 3.10+, `numpy`, `matplotlib`.

## Rubric map

| Task (points) | Where |
|--|--|
| 1. Linguistic variables (25) | report Section 2, `build_fis.m` section 2, Check 1 |
| 2. Rule base (20) | report Section 3, `build_fis.m` section 3, Check 2, `docs/references.md` |
| 3. MATLAB implementation (25) | report Section 4, `fis/par_2_fis_SohamChakrabortyLuisDavidLandichoAntonio.fis`, Check 3 |
| 4. Tests and discussion (30) | report Section 5, Check 4 |
