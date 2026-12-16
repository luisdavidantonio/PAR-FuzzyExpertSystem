# Delete before submitting

## Submission checklist (URV Virtual Campus)

Only one member of the pair uploads. Deadline: 18/12/2026 (extended from 14/12/2026 in the brief).

## Before uploading

- [x] `cd` into the repository root, then run:
      `matlab -batch "run('matlab/build_fis.m'); run('matlab/validate_and_test.m')"`.
- [x] `matlab/results/validation_log.txt` ends with `== Summary: 0 failed check(s) ==`.
- [x] The log lists 19 `exported ...` figures, so every Python preview in `report/figures/` has been
      replaced by a MATLAB export (previews show a grey "Python preview" tag in a corner).
- [x] Fuzzy Logic Designer screenshot saved as `report/figures/task3/designer_screenshot.png`
      (Figure 4 of the report).
- [x] Rebuild the report with `make -C report` and check that `pdfinfo report/main.pdf` reports at
      most 25 pages and that the log has no undefined references.
- [x] Read the figures once in the PDF: the MATLAB exports have a different style from the
      previews, so check that captions and sizes still fit.

## Files to upload

1. `report/main.pdf` (rename for example to `PAR_A3_Chakraborty_LandichoAntonio.pdf`).
2. A zip of the MATLAB files and reviewer README:
   - `README.md` (from `submission/README.md`, placed at the zip root)
   - `matlab/build_fis.m`
   - `matlab/validate_and_test.m`
   - `matlab/inspect_fis.m`
   - `matlab/fis/student_stress.fis`
   - `matlab/test_cases/` (needed by `validate_and_test.m`)
   - `data/student_stress_sleep_screen.csv` (optional, used only for the dataset check)

```bash
rm -f submission/PAR_A3_matlab.zip
zip -r submission/PAR_A3_matlab.zip matlab/build_fis.m matlab/validate_and_test.m matlab/inspect_fis.m \
    matlab/fis/student_stress.fis matlab/test_cases data/student_stress_sleep_screen.csv
(cd submission && zip -u PAR_A3_matlab.zip README.md)
```
