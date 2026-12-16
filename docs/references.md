# Knowledge sources and their translation into rules

Each rule in `matlab/build_fis.m` (and Table 4 of the report) lists the codes below as its basis.

## Sources

**D. Dataset labelling rule** (`data/README.md`). In all 500 rows: High iff sleep < 6 h and screen
> 7 h; Low iff sleep >= 7 h and screen < 5 h; Medium otherwise. Gives the sleep x screen backbone of
the three blocks and the crossover points of the two fuzzy partitions.

**G. Gardani, M., Bradford, D. R. R., Russell, K., Allan, S., Beattie, L., Ellis, J. G., & Akram, U.
(2022).** A systematic review and meta-analysis of poor sleep, insomnia symptoms and stress in
undergraduate students. *Sleep Medicine Reviews*, 61, 101565.
<https://doi.org/10.1016/j.smrv.2021.101565>
34 studies, pooled associations of 0.39 (sleep quality and stress) and 0.41 (insomnia and stress).
Translation: short sleep is a stressor on its own; no short-sleep rule concludes Low (R1 to R10).

**C. Chandler, M. C., Ellison, O. K., McGowan, A. L., Fenn, K. M., & Pontifex, M. B. (2024).** Physical
activity and sleep moderate the relationship between stress and screen time in college-aged adults.
*Journal of American College Health*, 72(5), 1401-1411. <https://doi.org/10.1080/07448481.2022.2077110>
513 undergraduates; three-way interaction screen time x sleep x physical activity. For highly active
students screen time is unrelated to stress; for less active students longer sleep attenuates the
screen-stress relationship. Translation: high activity buffers high screen time (R7, R8, R23, R24);
long sleep caps the screen effect at Medium for inactive students (R27, R28); short sleep with low
activity is the most screen-sensitive profile (R1, R3).

**S. Steare, T., Gutiérrez Muñoz, C., Sullivan, A., & Lewis, G. (2023).** The association between
academic pressure and adolescent mental health problems: A systematic review. *Journal of Affective
Disorders*, 339, 302-317. <https://doi.org/10.1016/j.jad.2023.07.028>
52 studies, most report a positive association between academic pressure and depression, anxiety or
self-harm. Translation: high pressure aggravates short sleep (R4), escalates a heavy study load (R19)
and prevents Low stress even with long sleep (R20).

**H. Hirshkowitz, M., Whiton, K., Albert, S. M., et al. (2015).** National Sleep Foundation's sleep
time duration recommendations: methodology and results summary. *Sleep Health*, 1(1), 40-43.
<https://doi.org/10.1016/j.sleh.2014.12.010>
7 to 9 h for young adults (18 to 25). Translation: the Moderate/Long crossover at 7 h and the
protective role of long sleep (R21 to R24).

**W. World Health Organization (2020).** *WHO guidelines on physical activity and sedentary
behaviour.* Geneva: WHO. ISBN 978-92-4-001512-8.
150 to 300 min/week of moderate activity for adults. Translation: the `PhysicalActivity` partition
(Moderate peak at 150, High from 225) and activity as a protective factor (R13).

**E. European Commission (2015).** *ECTS Users' Guide 2015.* Luxembourg: Publications Office of the EU.
1,500 to 1,800 h of student workload per year (about 37.5 to 45 h/week). Translation: the
`StudyLoad` partition (Heavy from 44 h/week).

**B. Assignment brief.** "If you have low academic pressure probably the effect of study hours is less
than when the academic pressure is high." Translation: `StudyLoad` appears only in rules with high
pressure (R15 to R19); under low or moderate pressure it is absent from the premises.

**X. Our extrapolation (LLM-assisted).** Combinations not observed directly in any source were reasoned
from the findings above with the help of an LLM assistant (Anthropic, 2026; reference below) and reviewed by us: R3
(inactive short sleepers react to moderate screen time), R13 (active moderate sleepers under low
pressure reach Low), R18 (screen time breaks the tie for a moderate load under high pressure), R20
(high pressure prevents Low even for long sleepers).

**Anthropic (2026).** *Claude* [Large language model]. <https://claude.ai>. Accessed December 2026.
Used only for the four code X rules above; every rule it helped draft was reviewed by the authors.

## Degree of support

| Weight | Tier | Rule | Criterion |
|--|--|--|--|
| 1.00 | convergent | R1, R5, R19, R21, R27 | two independent sources agree and no moderator is at a level that could change the conclusion |
| 0.85 | supported | 19 rules | one direct source, or two sources with a moderator at an intermediate level |
| 0.70 | extrapolated | R3, R13, R18, R20 | code X |

## Rule groups

| Block | Rules | Variables used besides sleep | Conditional relation |
|--|--|--|--|
| A, short sleep | R1 to R10 | screen, activity, pressure | activity buffers screen time; high pressure alone gives High |
| B, moderate sleep | R11 to R19 | activity, pressure, study, screen | pressure gates study load (brief) |
| C, long sleep | R20 to R28 | screen, activity, pressure | sleep attenuates screen time; study load never matters |
