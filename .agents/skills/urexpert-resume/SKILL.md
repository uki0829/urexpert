---
name: urexpert-resume
description: Persist and recover multi-step work across interruptions, failures or scope changes.
---

## Activation
Persist and recover multi-step work across interruptions, failures or scope changes.

## Inputs
Task identifier, approved storage, current spec and graph, prior evidence.

## Procedure
1. At milestones save a versioned snapshot atomically with decisions, completed steps, artifact paths, pending checks and next action. With the local helper use Run.create, done, invalidate and block as documented in README.md.
2. On restart compare the latest request, artifact contents and tool availability with the snapshot. Reconcile interrupted external actions against their actual state before replay. Invalidate stale outputs and dependent checks.
3. Classify failures. Retry transient faults with bounded backoff, correct deterministic errors at their source and use permitted fallbacks. When no safe path remains, record the obstacle and smallest missing input.

## Outputs
Updated checkpoint and first ready task, or specific blocker with recovery action.

## Guardrails
Store only necessary sanitized context. Use one writer per run. Disclose unavailable persistence.

## Completion
A fresh session can determine what remains without repeating confirmed work.
