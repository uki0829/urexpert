---
name: urexpert-verify
description: Evaluate a build, revised result or completion claim against requirements.
---

## Activation
Evaluate a build, revised result or completion claim against requirements.

## Inputs
Original request, latest spec, artifacts and relevant test environment.

## Procedure
1. Map each criterion to an expected result, test action, actual result and evidence reference. Start with a representative user journey.
2. Run applicable unit, boundary, error and integration checks. For UI automate real browser interactions and inspect screenshots at wide and narrow sizes. For prose check claims against sources, audience and required format.
3. For each failure isolate the cause, fix the smallest responsible component, rerun the reproducer and relevant regression suite. Invalidate old evidence when inputs change.
4. Compare the final artifact to the request again, including exclusions. Mark untested items explicitly.

## Outputs
Criterion-level pass, fail or blocked record with reproducible evidence.

## Guardrails
Never substitute simulated results for observed results. Report test environment limitations.

## Completion
All applicable criteria have current passing evidence or unresolved work returns to build or recovery.
