<p align="center">
  <img src="docs/banner.svg" width="100%" alt="urexpert — From prompt to tested result.">
</p>

<p align="center">
  <strong>Eight Markdown skills for coding agents.</strong><br>
  Give your agent a goal. It picks the skills it needs, checks its work, and shows you the evidence.
</p>

<p align="center">
  <a href="#quick-start"><strong>Quick start</strong></a> ·
  <a href="#slash-commands">Commands</a> ·
  <a href="#skill-library">Skill library</a> ·
  <a href="#chart-demo">Chart demo</a> ·
  <a href="#python-runner">Python runner</a> ·
  <a href="TESTING.md">Test results</a>
</p>

## Quick start

```sh
git clone https://github.com/uki0829/urexpert.git
cd urexpert
```

Open the folder in an agent that reads [AGENTS.md](AGENTS.md). If your agent needs a pointer, ask it to follow that file. Then try this prompt.

> Make the chart demo easier for a first-time contributor to run. Try the steps yourself and show me what worked.

A useful answer includes a revised guide, the exact command the agent ran, and what it saw in the browser. If a step fails, the agent should fix the instructions and try again.

**Using an existing project?** Copy the skills you want from [`skills/`](skills/) and merge the relevant routing instructions into your own `AGENTS.md`. The skills need no Python installation or API key of their own. Your host agent provides the model, tools and permissions.

## Slash commands

In a chat that reads `AGENTS.md` and forwards slash text, start a message with a skill name. For example, try one of these requests.

```text
/refine Make the demo easier to use
/plan Outline keyboard accessibility improvements
/verify Run the chart tests and explain any failures
```

Some clients reserve slash commands or use their own discovery folders. These instructions do not register native menu entries. If your client intercepts a command, use the terminal from the project root.

```sh
python skills
```

Type `/` to list skills, enter `/build <task>` to run a task, or type `/exit` to quit. Each request starts a fresh `codex exec` in your working directory using your configured permissions. Include the task or checkpoint path each time. Execution requires Python 3.10+ and a signed-in Codex CLI. Only run skills you trust.

For a single command, use either form below. Preview works offline with Python alone.

```sh
python skills --preview /plan "Plan a CSV import feature"
python skills /verify "Check the README links"
```

Add `skills/my-skill/SKILL.md` to make `/my-skill` available automatically. Update the routing table in `AGENTS.md` if the agent should also select it from ordinary requests.

## How it works

The [principal engineer profile](.agents/rules/urexpert.md) describes how urexpert makes decisions. [AGENTS.md](AGENTS.md) routes requests to the [skills](skills/) that carry them out.

![Refine and plan the request with the audience in mind. Build, optionally add a visual, verify, and deliver. A failed check returns to build. Save checkpoints throughout.](docs/workflow.svg)

For the onboarding request, the agent can review the guide and run the demo in parallel. If the chart works but the instructions miss a step, it revises the guide and tests the corrected steps. A simple question can skip the full workflow.

## Skill library

Each skill is a standalone `SKILL.md`. Follow a link to inspect its inputs, procedure, guardrails and completion criteria.

| Command | When to use it | What it produces |
| :--- | :--- | :--- |
| [`/refine`](skills/refine/SKILL.md) | The goal is vague | A concrete request with acceptance criteria |
| [`/adapt`](skills/adapt/SKILL.md) | The reader's experience matters | Tone and detail suited to the audience |
| [`/plan`](skills/plan/SKILL.md) | Some tasks depend on others | Priorities and work that can run in parallel |
| [`/build`](skills/build/SKILL.md) | A change needs implementation | A working first version |
| [`/canvas`](skills/canvas/SKILL.md) | Users need to explore an idea | An editable diagram, dashboard or prototype |
| [`/verify`](skills/verify/SKILL.md) | A result needs checking | Evidence for each requirement and fixes for failures |
| [`/resume`](skills/resume/SKILL.md) | Work spans sessions or changes direction | A checkpoint and the next safe action |
| [`/deliver`](skills/deliver/SKILL.md) | The work is ready or blocked | Usable outputs, limitations and next steps |

## Chart demo

> Chart weekly orders: Monday 146, Tuesday 208, Wednesday 172, Thursday 245, Friday 193

![Chart studio showing five weekdays. Thursday has the highest order count at 245. Controls allow sorting, editing, resetting and exporting CSV.](docs/chart.png)

Open [example/index.html](example/index.html) locally. Choose **Highest first**, change Monday to **500**, and watch it move above Thursday. Export the table as CSV to keep your changes, or reset to the sample values.

<details>
<summary><strong>Generate a chart from your own numbers</strong></summary>

Run these commands from the project root with Python 3.10 or later.

```sh
python demo.py "Compare quarterly sales: Q1 60, Q2 95, Q3 72, Q4 108" --out .runs/sales
python workflow.py .runs/sales/state.json
python -m http.server 8765 --bind 127.0.0.1 --directory .runs/sales
```

Visit http://127.0.0.1:8765/ and stop the server with Ctrl+C. The server also exposes the checkpoint on loopback. Share only the generated HTML after checking its contents.

The offline demo uses a small parser. Start with chart, plot, compare or visualize, then an optional title, a colon and comma-separated label/value pairs. Supply at least two distinct labels and nonnegative values in one unit, up to one billion with at most two decimals.

Use a fresh folder for each request. Rerunning the same command restores the generated HTML and replaces manual changes. Browser edits last until reload. CSV export prefixes formula-like labels with an apostrophe.

</details>

## Python runner

The optional [workflow.py](workflow.py) helper runs trusted Python functions in dependency order and saves progress to JSON. It checks whether every criterion has recorded evidence. Your agent evaluates whether the evidence supports the claim.

<details>
<summary><strong>Run two checks in parallel and save a checkpoint</strong></summary>

Use stable IDs and store sanitized observations. For example, run the following once in a fresh project run directory.

```python
from pathlib import Path
from workflow import Run

spec = dict(request="Check the guide and chart template exist",
            objective="Confirm both files are readable and nonempty",
            constraints=["Read only"], dependencies=["local files"],
            deliverables=["file sizes"], assumptions=[],
            criteria={"files": "Both files have content"})
paths = {"guide": Path("AGENTS.md"), "chart": Path("chart.html")}
tasks = {key: dict(action=f"Read {path}") for key, path in paths.items()}
run = Run.create(".runs/check/state.json", spec, tasks)
run.execute({key: lambda p=p: str(len(p.read_bytes())) for key, p in paths.items()},
            workers=2)
sizes = run.data["completed"]
if not run.data["blocked"] and all(int(size) > 0 for size in sizes.values()):
    run.verify("files", str(sizes))
print(run.complete)
```

- Resume with `Run(path)`. Inspect `run.ready()` and `run.data["blocked"]`. Confirm actual side effects before retry. Only one process should write a checkpoint. Keep credentials and sensitive prompts out of it.
- Set task `needs` to a list of prerequisite IDs and `priority` to a number. The runner dispatches ready tasks in batches. Use multiple workers only for independent handlers. Each returns nonempty result text or raises an exception. Use `done(id, result)` for host-executed steps.
- Use `block(id, reason)` for an obstacle and `invalidate(id, reason)` after resolving it or changing an input. This reopens descendants and clears final evidence. Submit fresh dictionaries to `revise(spec, tasks, reason)` for plan changes. Explicitly invalidate tasks affected by changed meaning even if their definitions look identical.
- Record passing observations through `verify(criterion, observation)` after all tasks finish. The helper checks presence and coverage. The host must judge truth, relevance and freshness. On failure reopen the responsible task and retest.
- Add a skill by copying a module into a new kebab-case folder, updating its front matter and six sections, and adding its trigger to AGENTS.md. Keep domain references beside the module and load them on demand. Add a representative success case and a failure case.

</details>

## Verification

Run `python -m unittest -v`. For browser checks install Playwright with `python -m pip install playwright` and provide Chromium on PATH or run `python -m playwright install chromium`. Then run `python browser_test.py`. Screenshots go into .runs/. See [observed results](TESTING.md).
