---
name: discovery-archive
description: Preserve experiment history and diversity across iterative discovery runs.
---
Keep a ledger in the response or, if project writes are requested, append one JSON object per trial to a project-local runs/ledger.jsonl. Read previous entries first. Never store credentials or sensitive inputs.
Record id, parent, task, mechanism, prediction, test, measured result or null, validity, cost and next discriminator. Separate rejected, untested and valid trials. Retain the best valid result per mechanism plus surprising failures. Compare only matching tasks and budgets. Revisit a failure only when evidence or a constraint changes. Distinguish new-to-this-ledger from new-to-the-world.
