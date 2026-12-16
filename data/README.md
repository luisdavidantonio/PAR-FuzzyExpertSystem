# Dataset

`student_stress_sleep_screen.csv`: Kaggle, *Student Stress, Sleep and Screen Time Dataset*
(<https://www.kaggle.com/datasets/arpitabhaskar/student-stress-sleep-and-screen-time-dataset>),
500 rows, 10 columns, no missing values.

| Column | Type | Values | Stress Low (60) | Stress Medium (338) | Stress High (102) | Use in the FIS |
|--|--|--|--|--|--|--|
| `student_id` | identifier | S001 to S500 | | | | excluded |
| `age` | numeric | 18 to 25 (mean 21.53) | mean 21.47 | 21.59 | 21.36 | excluded |
| `gender` | nominal | Male 171, Other 168, Female 161 | | | | excluded |
| `sleep_hours` | numeric | 4.0 to 9.0 h (median 6.5) | 7.0 to 9.0 | 4.0 to 9.0 | 4.0 to 5.9 | `SleepDuration` |
| `screen_time_hours` | numeric | 2.0 to 12.0 h (median 7.3) | 2.1 to 4.8 | 2.0 to 12.0 | 7.1 to 12.0 | `ScreenTime` |
| `study_hours` | numeric | 2.0 to 8.0 h/day (median 5.0) | mean 4.96 | 5.11 | 4.74 | `StudyLoad` = x 7 (h/week) |
| `physical_activity` | binary | No 266, Yes 234 | Yes 26 / 60 | 162 / 338 | 46 / 102 | `PhysicalActivity` (No 75, Yes 225 min/week) |
| `caffeine_intake` | discrete | 0 to 4 cups (median 2) | mean 2.00 | 1.98 | 1.96 | excluded |
| `academic_pressure` | ordinal | Low 173, Medium 166, High 161 | | | | `AcademicPressure` (2 / 5 / 8) |
| `stress_level` | ordinal | Low 60, Medium 338, High 102 | | | | output `StressLevel` |

## Labelling rule

The label is a deterministic function of two columns, true for all 500 rows:

```
High   if sleep_hours < 6 and screen_time_hours > 7
Low    if sleep_hours >= 7 and screen_time_hours < 5
Medium otherwise
```

Study hours, physical activity, caffeine, academic pressure, age and gender are distributed the same
way in the three classes, so the data are synthetic. The fuzzy sets of `SleepDuration` (crossovers
6.0 and 7.0 h) and `ScreenTime` (crossovers 5 and 7 h) are placed on these thresholds; the effects of
activity and pressure come from the literature (see `docs/references.md`).

## Mapping to the fuzzy inputs

- `StudyLoad` = `study_hours` x 7, in h/week, so its unit differs from the daily variables and can be
  compared with the ECTS workload norm (1,500 to 1,800 h/year, about 37.5 to 45 h/week).
- `PhysicalActivity`: No -> 75, Yes -> 225 min/week, the midpoints of the WHO insufficient
  `[0, 150)` and recommended `[150, 300]` bands. Both values are fully in one label.
- `AcademicPressure`: Low -> 2, Medium -> 5, High -> 8 on a 0 to 10 scale, the centres of the label
  cores.
