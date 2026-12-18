# StudentStressFES: Mamdani Fuzzy Expert System for Student Stress

Planning and Approximate Reasoning (2026-2027), Universitat Rovira i Virgili
Authors: Soham Chakraborty, Luis David Landicho Antonio

## System overview

`StudentStressFES` is a Type-1 Mamdani fuzzy expert system implemented in the MATLAB Fuzzy Logic
Toolbox (`R2026b`, compatible with `R2020a+`) that predicts university student stress (`[0, 100]`,
labels `Low`, `Medium`, `High`) from five linguistic inputs with distinct scales and units:

| Variable | Role | Universe and unit | Labels (Ruspini partition) |
|--|--|--|--|
| `SleepDuration` | Input 1 | `[4, 9]` h/night | `Short`, `Moderate`, `Long` |
| `ScreenTime` | Input 2 | `[2, 12]` h/day | `Low`, `Moderate`, `High` |
| `StudyLoad` | Input 3 | `[14, 56]` h/week | `Light`, `Moderate`, `Heavy` |
| `PhysicalActivity` | Input 4 | `[0, 300]` min/week | `Low`, `Moderate`, `High` |
| `AcademicPressure` | Input 5 | `[0, 10]` index | `Low`, `Moderate`, `High` |
| `StressLevel` | Output | `[0, 100]` index | `Low`, `Medium`, `High` |

- **Inference configuration:** Mamdani Type-1, `min` AND, `max` OR, `min` implication, `max` aggregation, `centroid` (Centre of Area) defuzzification, `101` output sample points.
- **Rule base:** `28` conjunctive rules of 2 to 4 premises with degrees of support (`1.00`, `0.85`, `0.70`), covering all `243` (`3^5`) linguistic combinations with `0` conflicts and `0` label-level monotonicity violations.

## Included files

| Path | Purpose |
|--|--|
| `matlab/fis/par_2_fis_SohamChakrabortyLuisDavidLandichoAntonio.fis` | Exported Mamdani FIS ready to open in Fuzzy Logic Designer or `readfis`. |
| `matlab/build_fis.m` | Programmatic definition of all variables, membership functions, and 28 rules. |
| `matlab/inspect_fis.m` | Opens the FIS interactively and prints the 4 test student vectors. |
| `matlab/validate_and_test.m` | Runs all numerical checks, exports plots (`report/figures/`), and logs results (`matlab/results/`). |
| `matlab/test_cases/` | Test case inputs and reference tables (`students.csv`, `rule_firing.csv`, `whatif.csv`, `dataset.csv`). |
| `data/student_stress_sleep_screen.csv` | Source dataset (`N = 500` rows) evaluated in Task 3. |

## Interactive inspection (MATLAB Desktop or MATLAB Online)

1. Unzip the archive and set MATLAB's **Current Folder** to the extracted root directory (so relative paths resolve on Windows, macOS, Linux, or MATLAB Online).
2. Run either command in the MATLAB Command Window:

```matlab
fuzzyLogicDesigner('matlab/fis/par_2_fis_SohamChakrabortyLuisDavidLandichoAntonio.fis')   % inspect MFs, rules, Rule Inference, Control Surface
run('matlab/inspect_fis.m')                           % prints test vectors and opens interactive apps
```

Test vectors (order: `[SleepDuration, ScreenTime, StudyLoad, PhysicalActivity, AcademicPressure]`) for **Rule Inference**:

| Test case | Input vector | CoA output | Label | Notes |
|--|--|--|--|--|
| Student 1 | `[8.0, 2.9, 16.8, 240, 2.0]` | `19.18` | `Low` | Low-stress baseline (`S014`) |
| Student 2 | `[4.0, 7.6, 53.9, 30, 9.0]` | `80.09` | `High` | High-stress risk (`S009`) |
| Student 3 | `[6.0, 7.0, 39.0, 112.5, 6.25]` | `66.74` | `High` | All inputs on `0.5` crossovers |
| Student 4 | `[7.2, 11.4, 46.0, 200, 3.5]` | `30.63` | `Low` | Activity buffering + pressure gating (`S004` adapted) |

## Automated validation (batch or Command Window)

From the extracted root directory, run in MATLAB Command Window (`run('matlab/build_fis.m'); run('matlab/validate_and_test.m')`) or from a terminal on any OS:

```bash
cd /path/to/unzipped-folder
matlab -batch "run('matlab/build_fis.m'); run('matlab/validate_and_test.m')"
```

- **macOS (if `matlab` is not on `PATH`):** use `/Applications/MATLAB_<release>.app/bin/matlab`.
- **Windows (if `matlab` is not on `PATH`):** add `C:\Program Files\MATLAB\<release>\bin` to `PATH` or run directly in MATLAB Desktop.

`validate_and_test.m` verifies the Ruspini partition property (`max|sum mu - 1| <= 2.22e-16`), 243/243 rule coverage, 0 conflicts, label-level and continuous 9^5-grid monotonicity, all 4 test students (`centroid`, `bisector`, `mom`, `som`, `lom`), 5 what-if variants, and all 500 dataset rows, finishing with `== Summary: 0 failed check(s) ==`.
