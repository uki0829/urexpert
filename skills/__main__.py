"""Run a repository skill with Codex, or preview its prompt offline."""
import argparse
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def discover():
    return {"/" + p.parent.name: p for p in sorted(ROOT.glob("*/SKILL.md"))
            if re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", p.parent.name)
            and p.is_file() and p.resolve().is_relative_to(ROOT)}


def dispatch(line, preview):
    commands = discover()
    parts = line.strip().split(maxsplit=1)
    if not parts or parts[0] in ("/", "/help"):
        print("Available skills:", "  ".join(commands))
        return 0
    command = parts[0]
    if command not in commands:
        print("Unknown skill. Type / to list commands.", file=sys.stderr)
        return 2
    if len(parts) == 1:
        print(f"Usage: {command} <task>", file=sys.stderr)
        return 2
    path = commands[command]
    prompt = (f"Apply {path.relative_to(ROOT.parent)} to the user request below. "
              "Stay within the requested scope and follow AGENTS.md.\n\n"
              f"{path.read_text(encoding='utf8')}\nUser request:\n{parts[1]}\n")
    if preview:
        print(prompt, end="")
        return 0
    return subprocess.run(["codex", "exec", "-"], input=prompt, encoding="utf8").returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true", help="print the prompt without calling Codex")
    parser.add_argument("request", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.request:
        return dispatch(" ".join(args.request), args.preview)
    dispatch("/", args.preview)
    while True:
        try:
            line = input("urexpert> ")
        except EOFError:
            return 0
        if line.strip() == "/exit":
            return 0
        if line.strip():
            status = dispatch(line, args.preview)
            if status:
                print(f"Command failed (exit {status}).", file=sys.stderr)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
    except OSError as error:
        sys.exit(f"{error}. Check the skill files and Codex CLI, or use --preview.")
