"""Print a reversible Codex config fragment. Never write to the installation."""
import argparse
import json
from pathlib import Path
import re
import sys


def profile(skills, catalog, keep=()):
    """Accept a packaged Codex tree or standalone adapters sharing an original tree."""
    keep = {"poteto-mode", *keep}
    names = set(catalog["skills"])
    if keep - names:
        raise ValueError(f"Unknown skills: {sorted(keep - names)}")
    skills = skills.absolute()  # Keep stable junction paths across adapter updates.
    main = skills / "poteto-mode"
    packaged = (main / "ORIGINAL.md").is_file()
    if packaged:
        if not (main / "references/HOST.md").is_file():
            raise ValueError("Missing Codex HOST.md")
        originals = skills
    else:
        entry = (main / "SKILL.md").read_text("utf-8")
        match = re.search(r"^原版根目录 `([^`]+)`$", entry, re.MULTILINE)
        if not match or not Path(match[1]).is_absolute():
            raise ValueError("Unrecognized standalone poteto-mode adapter")
        originals = Path(match[1]) / "skills"

    for book in catalog["playbooks"]:
        path = originals / "poteto-mode/playbooks" / (book + ".md")
        if not path.is_file():
            raise ValueError(f"Missing playbook: {path}")

    lines = ["# BEGIN pstack-harness"]
    for name in sorted(names):
        path = skills / name / "SKILL.md"
        source = originals / name / ("ORIGINAL.md" if packaged else "SKILL.md")
        if not source.is_file():
            raise ValueError(f"Missing original: {source}")
        # Standalone installations may expose only a subset of the shared tree.
        if not packaged and name not in keep and not path.parent.exists():
            continue
        lines_in_entry = path.read_text("utf-8").splitlines()
        if packaged:
            owned = f"# pstack · codex · {name}" in lines_in_entry
        else:
            owned = (f"# Codex · ${name}" in lines_in_entry
                     and f"本次原文 `{source.as_posix()}`" in lines_in_entry)
        if not owned:
            raise ValueError(f"Check adapter and original before disabling: {path}")
        if name not in keep:
            lines.extend(["[[skills.config]]", "path = " + json.dumps(path.as_posix(), ensure_ascii=False),
                          "enabled = false", ""])
    return "\n".join([*lines, "# END pstack-harness", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skills", type=Path, help="Installed directory containing poteto-mode/")
    parser.add_argument("--keep", action="append", default=[], help="Keep another shortcut (repeatable)")
    args = parser.parse_args()
    try:
        catalog = json.loads(Path(__file__).with_name("sync.json").read_bytes())
        snippet = profile(args.skills, catalog, args.keep)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    sys.stdout.buffer.write(snippet.encode("utf-8"))


if __name__ == "__main__":
    main()
