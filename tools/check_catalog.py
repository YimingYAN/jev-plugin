"""Check the installed skills and synthetic fixture metadata offline."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "plugins/jev-use-case"
SKILLS = PACKAGE / "skills"
# The hub routes; each selector answers one question. Add a skill only for a new question.
EXPECTED_SKILLS = {"jev-use-case", "decision-model-selector", "decision-pattern-selector"}
SELECTOR = SKILLS / "decision-pattern-selector/SKILL.md"
# An agent loads one SKILL.md and usually one reference per task, so cap each file.
MAX_SKILL_BYTES = 6 * 1024
MAX_REFERENCE_BYTES = 10 * 1024
MAX_PACKAGE_BYTES = 88 * 1024
PATH = re.compile(r"`((?:references|\.\.)/[^\s`]+\.md)`")
LINK = re.compile(r"\]\(([^)#\s]+\.md)(?:#[^)]*)?\)")


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def check_required_outcomes(rows, required):
    actual = {row["id"]: row["expected"] for row in rows}
    missing = sorted(required.keys() - actual.keys())
    changed = sorted(key for key in required.keys() & actual.keys()
                     if required[key] != actual[key])
    require(not missing, f"Missing required synthetic fixtures: {', '.join(missing)}")
    require(not changed, f"Changed required synthetic outcomes: {', '.join(changed)}")


def pattern_names():
    # The selector holds one table. Its second column starts with the bold pattern name.
    rows = [line.strip().split("|") for line in SELECTOR.read_text().splitlines()
            if line.lstrip().startswith("|")][2:]
    require(all(len(row) >= 4 for row in rows), "Malformed pattern row.")
    return [row[2].partition(".")[0].strip(" *").casefold() for row in rows]


def check_skills():
    found = {path.name for path in SKILLS.iterdir() if path.is_dir()}
    require(found == EXPECTED_SKILLS, f"Unexpected skill set: {sorted(found)}")
    for name in sorted(found):
        folder = SKILLS / name
        entry = folder / "SKILL.md"
        text = entry.read_text()
        front = re.match(r"---\nname: (\S+)\ndescription: (.+)\n---\n", text)
        require(front and front[1] == name, f"{name}: front matter must name the skill.")
        require(len(front[2]) <= 1024, f"{name}: description exceeds 1,024 characters.")
        require("\n## Walk the tree\n" in text, f"{name}: SKILL.md needs its decision tree.")
        require(entry.stat().st_size <= MAX_SKILL_BYTES, f"{name}: SKILL.md exceeds 6 KiB.")
        for relative in PATH.findall(text):
            require((folder / relative).is_file(), f"{name}: missing {relative}")
        for doc in folder.rglob("*.md"):
            require(doc == entry or doc.stat().st_size <= MAX_REFERENCE_BYTES,
                    f"{doc.relative_to(PACKAGE)} exceeds 10 KiB.")
            for relative in LINK.findall(doc.read_text()):
                require("://" in relative or (doc.parent / relative).is_file(),
                        f"{doc.relative_to(PACKAGE)}: broken link {relative}")


def main():
    manifest = json.loads((PACKAGE / ".claude-plugin/plugin.json").read_text())
    market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
    require((ROOT / market["plugins"][0]["source"]).resolve() == PACKAGE,
            "Marketplace must point to the plugin, not the evidence repository.")
    require(market["plugins"][0]["name"] == manifest["name"], "Plugin name mismatch.")
    size = sum(p.stat().st_size for p in PACKAGE.rglob("*") if p.is_file())
    require(size <= MAX_PACKAGE_BYTES, f"Installed package grew to {size} bytes.")
    check_skills()
    names = pattern_names()
    require(len(names) == len(set(names)) == 6 and all(names),
            "Expected six rows with distinct, nonempty pattern names.")
    for case in map(json.loads, (ROOT / "evals/cases.jsonl").read_text().splitlines()):
        options = case["fields"].get("pattern", [])
        require({option.casefold() for option in options} <= set(names),
                f"Eval case {case['id']} names an unknown pattern.")

    summit = (ROOT / "docs/summit-examples.md").read_text()
    summit_ids = set(re.findall(r"\(([GZUW]\d+)\)", summit))
    summit_ids.update(re.findall(r"^\| (T\d+) \|", summit, re.M))
    research_ids = set(re.findall(r"^\| (N\d+) \|",
                                  (ROOT / "docs/research-notes.md").read_text(), re.M))
    all_ids = summit_ids | research_ids
    rows = [json.loads(line) for line in
            (ROOT / "examples/decision-fixtures.jsonl").read_text().splitlines() if line.strip()]
    require(len({row["id"] for row in rows}) == len(rows), "Duplicate synthetic fixture IDs.")
    require({row["example"] for row in rows} == all_ids, "Missing or unknown example ID.")
    for row in rows:
        require(set(row) == {"id", "example", "state", "expected", "rule"}
                and all(isinstance(v, str) and v.strip() for v in row.values()),
                f"Malformed fixture: {row!r}")
    required = json.loads((ROOT / "examples/required-fixture-outcomes.json").read_text())
    check_required_outcomes(rows, required)
    print(f"{size} installed bytes, {len(EXPECTED_SKILLS)} skills, six patterns, "
          f"{len(all_ids)} documented fixture groups, "
          f"{len(rows)} synthetic fixtures verified; no model invoked.")


if __name__ == "__main__":
    main()
