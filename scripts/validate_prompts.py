"""Validate PromptForge prompt files using only the Python standard library."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
PROMPTS = ROOT / "prompts"
REQUIRED_HEADINGS = (
    "## Description",
    "## Use case",
    "## Prompt",
    "## Expected input",
    "## Expected output",
    "## Tags",
)
EXCLUDED = {"_template.md", "README.md"}
MIN_PROMPT_CHARS = 120


def validate(path: Path) -> list[str]:
    errors = []
    text = path.read_text(encoding="utf-8")
    name = path.name

    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*\.md", name):
        errors.append(f"{path.relative_to(ROOT)}: filename must use lowercase kebab-case")

    for heading in REQUIRED_HEADINGS:
        if heading not in text:
            errors.append(f"{path.relative_to(ROOT)}: missing heading: {heading}")

    prompt_section = ""
    if "## Prompt" in text:
        prompt_section = text.split("## Prompt", 1)[1].split("\n## ", 1)[0]
    if len(prompt_section.strip()) < MIN_PROMPT_CHARS:
        errors.append(
            f"{path.relative_to(ROOT)}: prompt section must contain at least "
            f"{MIN_PROMPT_CHARS} characters"
        )

    if "<!--" in text and "-->" in text:
        errors.append(f"{path.relative_to(ROOT)}: remove unfilled template comments")

    if not text.endswith("\n"):
        errors.append(f"{path.relative_to(ROOT)}: file must end with a newline")

    return errors


def main() -> int:
    if not PROMPTS.exists():
        print("ERROR: prompts/ directory not found")
        return 1

    prompt_files = [
        p for p in PROMPTS.rglob("*.md")
        if p.name not in EXCLUDED and not p.name.startswith("_")
    ]
    errors = []
    for path in sorted(prompt_files):
        errors.extend(validate(path))

    if errors:
        print("Prompt validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"Prompt validation passed ({len(prompt_files)} prompt file(s)).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
