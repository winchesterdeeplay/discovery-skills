# Discovery Skills

Find alternatives that change how a problem is solved. Compare them under the same constraints. Keep the failures that explain when a promising idea stops working.

[Evaluation and limitations](study/README.md) · [Raw trials](study/holdout.csv)

## Try the skill

From the repository root, copy the six skill directories into your client. Use one command. Check for existing names first because the copy skips existing files.

```sh
mkdir -p ~/.agents/skills && cp -Rn skills/discovery* ~/.agents/skills/
# Alternatively for Claude Code
mkdir -p ~/.claude/skills && cp -Rn skills/discovery* ~/.claude/skills/
```

Open a fresh session in Codex and try this request.

> $discovery invent. Our dashboard replays every event after each edit. Find ways to cut refresh latency while preserving exact counts under late deletions. Give a counterexample for each option and test the strongest candidate.

The controller routes to first principles, TRIZ, divergent generation, falsification and experiment history. For a one-off trial, ask your agent to read [the controller](skills/discovery/SKILL.md). [External integrations](skills/discovery/references/integrations.md) are optional manual handoffs.

## Run the optimizer

Python 3.10+ and the standard library are enough. No API keys or model calls.

```sh
python3 skills/discovery/scripts/frontier.py demo/projects.json --trials 64
```

Each row in [the input](demo/projects.json) holds cost, impact and resilience as nonnegative integers. The output lists zero-based indices for each nondominated outcome found within budget. The default swap method targets binary resource allocation. Use exact enumeration if affordable. The search makes no guarantee of optimality.

## Evidence

On 200 fresh synthetic cases at 64 evaluations each, the swap search covered 88.53% of attainable objective area for project selection and 99.94% for facility coverage. The earlier archive covered 62.88% and 98.18%. These numbers measure the Python search algorithm.

The separate six-context language model pilot yielded 95.97% with the controller and 94.92% without it. This small pilot does not establish a general creativity gain. [Protocol](study/protocol.md) · [Agent scores](study/agents.csv) · [Holdout design](study/holdout.md)

## Reproduce

```sh
python3 -m unittest -v
python3 experiment.py > study/summary.txt
python3 holdout.py > study/holdout.txt
git diff --exit-code -- study
```

The first experiment rescores recorded agent responses and reruns the initial search comparison. The second regenerates the held-out algorithm trials. Use Python 3.14 for byte-level comparison. Future changes should record the failure, fix the protocol before collecting fresh cases and report negative results.
