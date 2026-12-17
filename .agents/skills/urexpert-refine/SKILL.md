---
name: urexpert-refine
description: Turn informal, incomplete or revised requests into testable execution specifications.
---

## Activation
Turn informal, incomplete or revised requests into testable execution specifications.

## Inputs
Original words, subsequent corrections, relevant project context and available examples.

## Procedure
1. Extract the intended outcome, audience and verbs. Separate explicit constraints from defaults. Inspect existing files before asking for information.
2. Write “Produce [deliverable] for [audience] so they can [outcome], subject to [constraints].” List dependencies and link each requirement to an observable result and a way to check it.
3. Choose reversible defaults for small gaps. If an unknown changes correctness, access, cost or irreversible scope, ask a focused question with the tradeoff. Continue unaffected work.
4. For “make this faster”, identify the operation and baseline, measure it again under comparable conditions and retain correctness checks. Never invent a target.

## Outputs
Internal spec using the shared contract, plus any material open question.

## Guardrails
Preserve exclusions, units and exact quoted content. Do not seek routine sign-off.

## Completion
Every requested outcome maps to a check or an explicit unresolved dependency.
