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
- [x] Rebuild the report with `make -C report` and check that `pdfinfo report/par_2_report_SohamChakrabortyLuisDavidLandichoAntonio.pdf` reports at
      most 25 pages and that the log has no undefined references.
- [x] Read the figures once in the PDF: the MATLAB exports have a different style from the
      previews, so check that captions and sizes still fit.

## Files to upload

1. `report/par_2_report_SohamChakrabortyLuisDavidLandichoAntonio.pdf`
2. `matlab/fis/par_2_fis_SohamChakrabortyLuisDavidLandichoAntonio.fis`
