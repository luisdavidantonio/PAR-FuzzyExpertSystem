# MATLAB files

Target: MATLAB R2026b with the Fuzzy Logic Toolbox. The scripts only use the object API that has
been stable since R2018b to R2020a (`mamfis`, `addInput`, `addMF`, `addRule`, `writeFIS`,
`readfis`, `evalfis`, `plotmf`, `plotfis`, `gensurf`, `exportgraphics`).

| File | Purpose |
|--|--|
| `build_fis.m` | Single definition of the system: variables, `(a,b,c,d)` labels, 28 weighted rules. Writes `fis/par_2_fis_SohamChakrabortyLuisDavidLandichoAntonio.fis`. |
| `fis/par_2_fis_SohamChakrabortyLuisDavidLandichoAntonio.fis` | The system in the toolbox's text format, loadable with `readfis` or Fuzzy Logic Designer. |
| `validate_and_test.m` | Checks 1 to 4 of the report, figure export to `report/figures/`, results to `results/`. |
| `inspect_fis.m` | Opens the system in the interactive apps and prints the test students. |
| `test_cases/` | Reference values from the independent Python mirror (`tools/fis_mirror.py`). |
| `results/` | Written by `validate_and_test.m`: `validation_log.txt` and the MATLAB numbers as CSV. |

## Batch run

Start from the repository root so relative paths resolve properly on macOS, Linux, Windows, or MATLAB Online:

```bash
cd /path/to/PAR-FuzzyExpertSystem
matlab -batch "run('matlab/build_fis.m'); run('matlab/validate_and_test.m')"
```

- **MATLAB Desktop / MATLAB Online (any OS):** set the Current Folder to the repository root (or use absolute paths in `run`) and execute `run('matlab/build_fis.m'); run('matlab/validate_and_test.m')`.
- **macOS (if `matlab` is not on `PATH`):** replace `matlab` with `/Applications/MATLAB_<release>.app/bin/matlab`.
- **Windows (if `matlab` is not on `PATH`):** add `C:\Program Files\MATLAB\<release>\bin` to `PATH` or run from MATLAB Desktop.

What the log reports:

1. **Check 1**: `max|sum mu - 1|` for the six variables (PASS when below 1e-12).
2. **Check 2**: rule count, premise lengths, coverage of the 243 label combinations, conflicts and
   monotonicity violations, followed by `showrule` of all rules.
3. **Check 3**: value range of the six rule surfaces.
4. **Check 4**: for each student, the non-zero memberships, every active rule (antecedent degree,
   weight, firing strength), centroid, bisector and mom, all compared with `test_cases/`. It also
   reports whether this release's `ruleFiring` output includes the rule weight. Check 4b repeats
   the comparison for the what-if variants and Check 4c for all 500 dataset students
   (confusion matrix included).

The last line must be `== Summary: 0 failed check(s) ==`. A `WARN` on bisector or mom only means
that this release implements those defuzzifiers slightly differently from the legacy `defuzz.m`
formulas used by the mirror; centroids and firing strengths must PASS.

## Interactive inspection (MATLAB Desktop)

With the repository root as the current folder:

```matlab
run("matlab/inspect_fis.m")                               % everything below in one step
fuzzyLogicDesigner("matlab/fis/par_2_fis_SohamChakrabortyLuisDavidLandichoAntonio.fis")       % variables, MFs, rules, inference, surfaces
ruleview(readfis("matlab/fis/par_2_fis_SohamChakrabortyLuisDavidLandichoAntonio.fis"))        % legacy Rule Viewer, if still shipped
surfview(readfis("matlab/fis/par_2_fis_SohamChakrabortyLuisDavidLandichoAntonio.fis"))        % legacy Surface Viewer, if still shipped
```

If `ruleview` or `surfview` are no longer shipped in R2026b, use the Rule Inference and Control
Surface views inside Fuzzy Logic Designer. Test inputs, in the order Sleep, Screen, Study,
Activity, Pressure:

```
Student 1: [8.0 2.9 16.8 240 2]      Student 2: [4.0 7.6 53.9 30 9]
Student 3: [6.0 7.0 39.0 112.5 6.25] Student 4: [7.2 11.4 46.0 200 3.5]
```

`report/figures/task3/designer_screenshot.png` is a capture of Fuzzy Logic Designer with
`fis/par_2_fis_SohamChakrabortyLuisDavidLandichoAntonio.fis` loaded, shown as a figure in Section 4.1 of the report. To refresh it, open
the app with the command above (light theme) and replace the file.
