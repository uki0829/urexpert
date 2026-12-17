# Agent skills repository

Open this directory in a coding agent that reads AGENTS.md. Give it one sentence, for example “Make our onboarding guide easier for a first-time contributor to follow and check the setup steps.” The host interprets the goal, chooses modules, operates tools and evaluates results. A host without automatic discovery can read AGENTS.md explicitly and follow the routing table. When integrating into another project, merge the guide with its existing instructions and copy the relevant hidden .agents/skills directories.

The eight Markdown skills work without Python. The optional Python 3.10+ helper coordinates trusted functions and records evidence. It has no bundled language model, background process or external API. Host permissions determine which actions and visual surfaces are available.

## Try the offline example

Open [the sample chart](example/index.html) in a browser. Change a value, sort, reset or export the edited table. The five numbers are illustrative. To generate your own from the repository root, run

```sh
python demo.py "Compare quarterly sales: Q1 60, Q2 95, Q3 72, Q4 108" --out .runs/sales
python workflow.py .runs/sales/state.json
python -m http.server 8765 --bind 127.0.0.1 --directory .runs/sales
```

Visit http://127.0.0.1:8765/ and stop the server with Ctrl+C. The server also exposes the checkpoint on loopback. For sharing, distribute only the generated index.html after checking its contents.

The demo recognizes chart, plot, compare or visualize followed by an optional title, a colon and comma-separated label/value pairs. Use at least two distinct labels, one unit and nonnegative values up to one billion with at most two decimals. Use a dedicated empty folder for each request. Repeating the command repairs missing or changed generated HTML and overwrites manual changes. Browser edits last until reload. CSV export prefixes formula-like labels with an apostrophe.

## Build a workflow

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

## Verification

Run `python -m unittest -v`. For browser checks install Playwright with `python -m pip install playwright` and provide Chromium on PATH or run `python -m playwright install chromium`. Then run `python browser_test.py`. Screenshots go into .runs/. See [observed results](TESTING.md).
