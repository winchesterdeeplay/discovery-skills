---
name: discovery
description: Explore original mechanisms for open-ended engineering problems or explicit discovery requests. Skip routine implementation and known fixes.
---
# Discovery
Use the user's language. Preserve constraints, tools and budget. Record the objective, a measurable baseline, invariants and a stop rule. If unspecified use creative mode and one round. Use sibling skills when available, otherwise follow the steps here.

## Generate before selecting
Inspect local evidence. Subject to required checks, defer looking up solutions until the first ideas are recorded. Mark any existing solution already seen. Separate hard constraints from conventions (discovery-first-principles). Generate independent proposals from different starting points, e.g. change when work happens, change the representation, eliminate work. For a conflict use discovery-triz. Merge by causal mechanism (discovery-diverge). Do not count parameter tweaks as inventions.

## Choose depth
- quick: compare two plausible mechanisms and the cheapest discriminating test.
- creative: aim for three families, challenge the strongest assumption and include a risky but falsifiable alternative.
- invent: add inversion and transfer from another domain. Check prior art after ideation when available and permitted. State the scope of any novelty claim.
- research: test a baseline and a challenger under equal conditions (discovery-test). If blocked, label predictions untested.
- evolve: only with an evaluator and authorized compute, follow references/integrations.md. Otherwise give a bounded manual comparison.
- autonomous: within an explicit time or trial budget, alternate exploration and testing. Without a budget do one local research round. Stop on success, budget, or two rounds with no new mechanism or evidence. No implicit spending or background jobs.

## Break a tie
Write a concrete input on which the two leading proposals predict different outcomes.
If they agree on every available test, look for a resource they consume differently.
If the proposals all retain one operation, try removing it and state the weakest
extra assumption that makes removal safe. Discard any proposal requiring an
unavailable assumption. Keep a simple baseline eligible to win.
For worked examples read [case notes](references/cases.md) only after drafting
candidates. Skip examples during blind evaluation.

## Decide
Use discovery-archive to separate useful outliers from verified winners. Try to falsify the leader with a counterexample. Deliver mechanisms, actual evidence, remaining uncertainty and a recommendation in the requested format. Report only completed tests. For strict machine output keep notes out of the response.

## When the user needs a portfolio
Define diversity by what changes for the user. For conflicting objectives, build an anchor at each extreme, then deliberately fill the largest uncovered gap. Work backwards from a desired outcome and change the bottleneck, rather than nudging the current winner. Check each constraint again. Remove dominated options and duplicates in outcome space. If the task is discrete and small, prefer exact enumeration when allowed. In larger spaces use scripts/frontier.py with a trusted local evaluator, neighbors and domain-specific cell function. Never treat coverage as proof of originality.

For a binary portfolio with additive nonnegative integer costs and two benefits, use the bundled CLI when computation is permitted. From this skill directory run `python3 scripts/frontier.py input.json --trials 64` with input like `{"budget":4,"items":[[4,5,1],[3,2,6]]}`. Respect the user's evaluation limit. Auto enumerates all masks when they fit the trial limit and uses swap otherwise. Try --method guided for additive items with known costs and comparable objective scales. Output indices start at zero. Recompute cost and benefits before reporting. Label results as the observed frontier unless verified exhaustively.
