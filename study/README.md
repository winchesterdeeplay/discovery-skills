# Evidence and limits

## Recorded agent pilot

Six contexts solved the same six portfolio questions. Three saw the [task](task.txt)
alone and three also saw the creative controller. No computation or lookup was allowed.
The prompt requested at most 400 output tokens. The model snapshot, actual tokens,
time and reasoning effort were unrecorded. The five slots in each answer are dependent.

| Arm | Mean area | True frontier hits | Invalid slots |
|---|---:|---:|---:|
| Control | 94.92% | 82 | 5/90 |
| Discovery | 95.97% | 84 | 1/90 |

The 1.05 percentage point difference is descriptive. Rescoring [saved answers](raw)
cannot establish a general effect on creativity. See [protocol](protocol.md) and [scores](agents.csv).

## Search evaluation

Both objectives are maximized. Coverage divides the union area of rectangles from
the origin to observed feasible points by that of all feasible points. For example,
(2, 4) and (4, 2) cover 12 units after subtracting their overlap. Best sum compares
the highest observed sum with the exact maximum. It assumes equal objective weights.

The [initial experiment](summary.txt) showed the archive could lose to random sampling
on projects. We then froze a [follow-up](holdout.md) with direct exchanges.
Each method used 64 calls per instance including invalid and repeated masks.
An independent enumeration of 4096 masks per instance provided the denominator.

| Swap vs archive | Change in area (pp) | 95% interval | Win/tie/loss |
|---|---:|---:|---:|
| Projects | +25.65 | 22.79 to 28.63 | 98/0/2 |
| Facilities | +1.75 | 1.10 to 2.49 | 34/65/1 |

Intervals use 5000 paired bootstrap samples of seeds within each generator without
multiple comparison correction. CPU time can differ. The facility scores approach
the ceiling, with 65 ties. [Raw data](holdout.csv) and [summary](holdout.txt).
