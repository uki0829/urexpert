---
name: urexpert-plan
description: Coordinate multiple skills, dependent changes or parallel work.
---

## Activation
Coordinate multiple skills, dependent changes or parallel work.

## Inputs
Spec, available skills, tools, permissions and current checkpoint.

## Procedure
1. Work backward from each criterion to artifacts and checks. Assign stable task IDs, required skills, dependencies, owned files and priority. Break cycles by isolating the prerequisite or introducing a small interface.
2. Choose the highest-risk ready items first. Run independent reads, checks or disjoint writes concurrently within available resources. Serialize conflicting writes and shared side effects.
3. Merge outputs and test interfaces before releasing dependent work. On feedback, revise the spec, invalidate affected tasks and descendants, retain unrelated evidence and recompute ready work.

## Outputs
Acyclic work graph with owners, next actions and a check for each outcome.

## Guardrails
Never delegate without host authorization. Check that parallel branches use compatible inputs.

## Completion
No missing dependencies or unowned criteria remain and the next executable actions are known.
