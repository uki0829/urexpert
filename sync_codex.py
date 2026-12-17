"""Build portable, namespaced Codex skills from the canonical Markdown modules."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def entries():
    for source in sorted((ROOT / "skills").glob("*/SKILL.md")):
        name = source.parent.name
        native = f"urexpert-{name}"
        target = ROOT / ".agents" / "skills" / native
        body = source.read_text(encoding="utf8")
        header = f"---\nname: {name}\n"
        if not body.startswith(header):
            raise ValueError(f"Expected matching skill name in {source}")
        yield target / "SKILL.md", f"---\nname: {native}\n" + body[len(header):]
        description = body.splitlines()[2].removeprefix("description: ")
        yield target / "agents" / "openai.yaml", (
            f'interface:\n  display_name: "urexpert · {name.title()}"\n'
            f'  short_description: "{description}"\n'
            f'  default_prompt: "Use ${native} to {description[0].lower()}{description[1:]}"\n'
        )


if __name__ == "__main__":
    for path, text in entries():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf8")
