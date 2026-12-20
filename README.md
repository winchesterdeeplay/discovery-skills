# Discovery Skills

**Find a different way to solve a problem, then try to break it.** Six skills for Codex, Pi and Claude Code help an agent question assumptions, propose alternatives and test them against a baseline.

Use Discovery when a team keeps tuning the same design. Skip it for routine fixes or when the correct implementation is already specified.

[Quick start](#quick-start) · [Worked example](#worked-example) · [Benchmarks](#benchmarks) · [Client research and evaluation](CLIENTS.md)

## Worked example

> Our dashboard replays the entire history after each edit. Keep the count exact under retries and late deletions. Find a cheaper design and give me the smallest input that breaks it.

A faster replay still revisits history. Instead, keep the newest version and live status for each key. Change the total only when the status changes. The tricky part is remembering a deletion even when there is no live record.

~~~mermaid
flowchart LR
    A["Delete v2 arrives first"] --> B["Forget deleted key"]
    A --> C["Keep version 2"]
    B --> D["Create v1 arrives late"]
    C --> E["Create v1 arrives late"]
    D --> F["Count 1 · wrong"]
    E --> G["Count 0 · correct"]
~~~

Across 100 generated streams of 128 deliveries, incremental counts matched replay after **all 12,800 updates**. Forgetting deleted versions produced an error in **100 of 100 streams**. The cost is retained state per key. Without a safe cutoff for late deliveries, old deletion records may need to stay indefinitely.

Run `python3 cases.py` to reproduce this example and two more. These are operation counts on simulated workloads. Wall-clock time and production memory use were not measured.

| Decision | Baseline | Alternative | Where it stops helping |
|---|---|---|---|
| Refresh after each edit | 8,256 event visits per stream | 128 incremental updates | Requires ordered versions per key and retained state |
| Read 128 keys, 32 distinct | 128 single reads | 2 batches of 16 unique keys | Combining reads requires a common snapshot and access scope |
| Split five jobs across two workers | Longest job first | Exact partition wins in 360 of 3,125 inputs | 2,765 ties. Large integer durations can make exact search expensive |

[Source](cases.py) · [Output](study/cases.txt) · [Independent scheduler check](test_validation.py)

## Quick start

From a checkout, choose one destination in a trusted project. Use a clean destination to avoid mixing skill versions. The commands skip existing files.

~~~sh
git clone https://github.com/winchesterdeeplay/discovery-skills.git
cd discovery-skills
dest=../.agents/skills   # Codex and Pi
# dest=../.claude/skills # Claude Code
mkdir -p "$dest" && cp -Rn skills/discovery* "$dest/"
~~~

Open a fresh session in the parent project. Use `$discovery` in Codex, `/skill:discovery` in Pi or `/discovery` in Claude Code. Append a mode and the task.

> $discovery research. Our API makes one read per requested key. Some keys repeat. Preserve request order and access boundaries. Compare two alternatives and test them on duplicate and unique keys.

> /skill:discovery invent. Two workers keep finishing at different times. Can we change the assignment rule? Give a workload where the current rule loses and one where we should keep it.

> /discovery quick. We must cut refresh cost without losing late edits. Which assumption should we test first?

## How it works

~~~mermaid
flowchart TD
    A["Define baseline, invariants and budget"] --> B["First principles · remove one assumption"]
    B --> C["Diverge · generate distinct mechanisms"]
    C --> D["TRIZ · identify the conflicting requirements"]
    D --> E["Test · find an input that separates proposals"]
    E --> F{"Correct and measurably better?"}
    F -->|Yes| G["Recommend with limits"]
    F -->|No| H["Keep baseline and record failure"]
    G --> I["Archive evidence"]
    H --> I
~~~

The [controller](skills/discovery/SKILL.md) selects the depth. Use **quick** for a decision, **creative** for three competing mechanisms, **invent** for cross-domain ideas and **research** for a controlled comparison. **Evolve** prepares an [optional external handoff](skills/discovery/references/integrations.md). **Autonomous** repeats within a stated budget.

## Benchmarks

### Does the skill help agents?

In a small [recorded pilot](study/README.md), three contexts per arm solved the same six portfolio tasks. Mean coverage moved from **94.92% to 95.97%** and invalid proposals fell from **5/90 to 1/90**. The original controller was used. This sample cannot establish a general creativity gain or rank clients.

Try the [four counterexample challenges](challenges.py). A passing answer must make a flawed implementation fail. The grader accepts JSON and never executes submitted code.

~~~sh
python3 challenges.py schedule
printf '[3,3,2,2,2]\n' > answer.json
python3 challenges.py schedule answer.json
~~~

The greedy schedule takes 7 time units. Splitting the jobs into groups of 3+3 and 2+2+2 takes 6, the lower bound. [Run your own paired comparison](CLIENTS.md#run-a-paired-evaluation).

### How much better is the search algorithm?

The bundled Python optimizer searches for useful trade-offs when two benefits compete for one budget. Coverage measures how much of the attainable two-objective area the returned options cover. Higher is better. These comparisons use **400 synthetic instances** and **64 evaluations per method per instance**. They measure software, independently of the agent pilot.

| Task | Cases | Baseline | Challenger | Gain in percentage points | Wins / ties / losses |
|---|---:|---:|---:|---:|---:|
| [Project selection](study/holdout.csv) | 100 | Archive 62.88% | Swap 88.53% | +25.65 | 98 / 0 / 2 |
| [Facility coverage](study/holdout.csv) | 100 | Archive 98.18% | Swap 99.94% | +1.75 | 34 / 65 / 1 |
| [Additive projects](study/validation.csv) | 200 | Swap 89.29% | Guided 98.75% | +9.46 | 178 / 15 / 7 |

Guided search sees individual costs and benefits up front. Swap only sees evaluation results. Equal trial counts do not equalize information or runtime. The last row uses new seeds. [Intervals, assumptions and a losing case](study/README.md#guided-search-on-additive-projects).

### Run the optimizer

~~~sh
python3 skills/discovery/scripts/frontier.py demo/projects.json --trials 64
~~~

Each [input row](demo/projects.json) contains cost, impact and resilience. With six items, 64 trials cover every subset. At budget 10 the exact frontier includes these choices among six outcomes.

| Zero-based items | Cost | Impact | Resilience |
|---|---:|---:|---:|
| 0, 3, 4 | 10 | 21 | 9 |
| 3, 4, 5 | 10 | 13 | 17 |
| 1, 5 | 9 | 6 | 19 |

Auto uses exhaustive search when affordable and swap otherwise. Use `--method guided` for larger additive examples with comparable objective scales. Only `exhaustive: true` certifies full enumeration. The facility benchmark uses a separate non-additive evaluator.

## Reproduce

Python 3.10+ and the standard library. CI uses Python 3.14 for the recorded data. No model calls or credentials are needed.

~~~sh
python3 -m unittest -v
python3 bench.py packing examples/*.json
python3 experiment.py > study/summary.txt
python3 holdout.py > study/holdout.txt
python3 validate.py > study/validation.txt
python3 cases.py > study/cases.txt
git diff --exit-code -- study
~~~

The experiment rescoring step reads saved responses. It cannot regenerate the original conversations. See the [evaluation protocol](study/protocol.md), [holdout plan](study/holdout.md) and [guided search plan](study/validation.md).
