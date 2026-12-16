"""Check the installed decision catalog and synthetic fixture metadata offline."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "plugins/jev-use-case"
SKILL = PACKAGE / "skills/jev-use-case"
MAX_PACKAGE_BYTES = 26 * 1024
MAX_SELECTOR_BYTES = 4 * 1024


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


def main():
    manifest = json.loads((PACKAGE / ".claude-plugin/plugin.json").read_text())
    market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
    require((ROOT / market["plugins"][0]["source"]).resolve() == PACKAGE,
            "Marketplace must point to the plugin, not the evidence repository.")
    require(market["plugins"][0]["name"] == manifest["name"], "Plugin name mismatch.")
    size = sum(p.stat().st_size for p in PACKAGE.rglob("*") if p.is_file())
    require(size <= MAX_PACKAGE_BYTES, f"Installed package grew to {size} bytes.")
    selector = SKILL / "references/pattern-selector.md"
    require(selector.stat().st_size <= MAX_SELECTOR_BYTES, "Pattern selector exceeds 4 KiB.")
    # The second column starts with the pattern name followed by a period.
    rows = [line.strip().split("|") for line in selector.read_text().splitlines()
            if line.lstrip().startswith("|")][2:]
    names = [row[2].partition(".")[0].strip(" *").casefold() for row in rows if len(row) >= 4]
    require(len(rows) == len(set(names)) == 6 and all(names),
            "Expected six rows with distinct, nonempty pattern names.")
    skill = (SKILL / "SKILL.md").read_text()
    for relative in re.findall(r"`(references/[^\s`]+)`", skill):
        require((SKILL / relative).is_file(), f"Missing packaged reference: {relative}")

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
    print(f"{size} installed bytes, six patterns, {len(all_ids)} documented fixture groups, "
          f"{len(rows)} synthetic fixtures verified; no model invoked.")


if __name__ == "__main__":
    main()
