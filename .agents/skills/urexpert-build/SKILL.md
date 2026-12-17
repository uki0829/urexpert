---
name: urexpert-build
description: Implement a deliverable or repair a failed requirement.
---

## Activation
Implement a deliverable or repair a failed requirement.

## Inputs
Spec, ready task, local conventions, interfaces and constraints.

## Procedure
1. Inspect existing components and establish a reproducible baseline. Choose the smallest working end-to-end slice that exercises the hardest assumption.
2. Implement the real data flow, handling empty, invalid and failure states. Preserve unrelated edits. Record commands and changed artifacts.
3. Exercise the slice immediately. Expand to remaining criteria, using canvas for exploration and verify for independent checks. For failures reduce to a reproducer before changing code.

## Outputs
Runnable artifact or directly usable content, run instructions and checks to perform.

## Guardrails
Use authorized dependencies and data. Label samples. Avoid hidden external operations.

## Completion
A consumer can use the core path and every remaining gap has an explicit owner.
