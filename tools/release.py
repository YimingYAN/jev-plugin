"""Release helpers for the workflow: version, notes and the plugin archive. No network."""

import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/jev-use-case"
ARCHIVE = "jev-use-case.zip"
SKIP = {"__pycache__", ".DS_Store"}


def version():
    return json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text())["version"]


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


def build_archive(out):
    """Zip the installed plugin folder with fixed timestamps, so the same commit gives the same bytes."""
    files = sorted(p for p in PLUGIN.rglob("*") if p.is_file() and not SKIP.intersection(p.parts))
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            info = zipfile.ZipInfo(f"{PLUGIN.name}/{path.relative_to(PLUGIN).as_posix()}", (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, path.read_bytes())
    return len(files)


def main(argv):
    if argv[1:] == ["version"]:
        print(version())
    elif len(argv) == 3 and argv[1] == "notes":
        Path(argv[2]).write_text(notes(version()))
    elif len(argv) == 3 and argv[1] == "archive":
        print(f"{build_archive(argv[2])} files in {argv[2]}")
    else:
        raise SystemExit("usage: release.py version | notes <file> | archive <file>")


if __name__ == "__main__":
    main(sys.argv)
