"""Opt-in Claude Code run. Uses the configured account and may incur charges."""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/jev-use-case"

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--model", required=True)
parser.add_argument("--baseline", action="store_true", help="omit local plugin and slash command")
args = parser.parse_args()
command = ["claude", "-p", "--model", args.model, "--output-format", "text",
           "--no-session-persistence", "--tools", "Read,Skill", "--allowedTools", "Read,Skill"]
prefix = ""
if not args.baseline:
    command.extend(["--plugin-dir", str(PLUGIN), "--add-dir", str(PLUGIN)])
    prefix = "/jev-use-case:jev-use-case "

export = subprocess.check_output([sys.executable, ROOT / "tools/eval_skill.py"], text=True)
for case in map(json.loads, export.splitlines()):
    with tempfile.TemporaryDirectory() as folder:
        result = subprocess.run(command, input=prefix + case["prompt"], cwd=folder,
                                text=True, capture_output=True, timeout=180)
    if result.returncode:
        sys.exit(f"{case['id']}: Claude exited {result.returncode}: {result.stderr or result.stdout}")
    try:
        answer = json.loads(result.stdout)
    except ValueError:
        answer = result.stdout
    print(json.dumps({"id": case["id"], "answer": answer}), flush=True)
