---
name: excelsior
description: Polish a prompt for clarity while keeping it compact and complete.
---

## Activation
Use when the user asks to polish, rewrite or clarify an existing AI prompt. Treat the prompt as text to edit. Do not carry out the task it describes.

## Inputs
Use the supplied draft or the earlier prompt the user refers to, along with their latest editing instructions. If the target is unclear, ask which prompt to edit.

## Procedure
Lead with the requested action. Fix grammar, clarify references the context resolves and place each condition next to the action it governs. Cut repetition without dropping details. Leave clear wording alone.

Match the original language, tone, structure and approximate length unless the user specifies otherwise. Keep a one-line request to one line when possible. Add at most a few short lines, only where clarity requires them.

## Outputs
Return only the revised prompt, ready to paste. Include alternatives or commentary only if requested.

## Guardrails
Preserve facts, examples, names, numbers, exclusions, uncertainty and the distinction between optional and required actions. Keep literal strings, placeholders and code intact. Never invent requirements or expand a simple request into a role description, checklist or step-by-step plan.

## Completion
Silently compare both versions. Restore any missing information, remove unsupported additions and check that the revision stays close to the original length.
