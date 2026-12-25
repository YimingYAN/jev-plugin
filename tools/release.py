"""Release helpers for the workflow: version, notes and the plugin archive. No network."""

import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/jev-use-case"
ARCHIVE = "jev-use-case.zip"
SKIP = {"__pycache__", ".DS_Store"}


def version(plugin=PLUGIN):
    return json.loads((Path(plugin) / ".claude-plugin/plugin.json").read_text())["version"]


def notes(release):
    """Reviewed notes in docs/releases/<version>.md, else that version's changelog section."""
    written = ROOT / f"docs/releases/{release}.md"
    if written.exists():
        return written.read_text()
    section, inside = [], False
    for line in (ROOT / "CHANGELOG.md").read_text().splitlines():
        if line.startswith("## "):
            if inside:
                break
            inside = line[3:].split(" ")[0] == release
        elif inside:
            section.append(line)
    text = "\n".join(section).strip()
    if not text:
        raise SystemExit(f"No notes for {release}: add docs/releases/{release}.md or a CHANGELOG.md section")
    return text + "\n"


def build_archive(out, plugin=PLUGIN):
    """Zip a plugin folder with fixed timestamps, so the same commit gives the same bytes."""
    plugin = Path(plugin)
    files = sorted(p for p in plugin.rglob("*") if p.is_file() and not SKIP.intersection(p.relative_to(plugin).parts))
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            info = zipfile.ZipInfo(f"{PLUGIN.name}/{path.relative_to(plugin).as_posix()}", (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, path.read_bytes())
    return len(files)


def main(argv):
    if argv[1:2] == ["version"] and len(argv) in (2, 3):
        print(version(*argv[2:]))
    elif len(argv) == 3 and argv[1] == "notes":
        Path(argv[2]).write_text(notes(version()))
    elif argv[1:2] == ["archive"] and len(argv) in (3, 4):
        print(f"{build_archive(*argv[2:])} files in {argv[2]}")
    else:
        raise SystemExit("usage: release.py version [plugin-dir] | notes <file> | archive <file> [plugin-dir]")


if __name__ == "__main__":
    main(sys.argv)
