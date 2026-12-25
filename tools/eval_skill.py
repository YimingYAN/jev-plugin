"""Export skill prompts or grade captured JSONL responses without network access."""
import argparse
import json
from pathlib import Path

CASES = Path(__file__).resolve().parents[1] / "evals/cases.jsonl"


def load(path):
    records = {}
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        row = json.loads(line)
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"].strip():
            raise ValueError(f"{path}:{i}: expected a nonempty string id")
        if row["id"] in records:
            raise ValueError(f"{path}:{i}: duplicate id {row['id']}")
        records[row["id"]] = row
    return records


def validate(cases):
    if not cases:
        raise ValueError("Empty suite")
    for key, case in cases.items():
        fields, expected = case["fields"], case["expected"]
        if not case["prompt"].strip() or not fields or fields.keys() != expected.keys():
            raise ValueError(f"{key}: incomplete case")
        for name, spec in fields.items():
            value = expected[name]
            if isinstance(spec, list):
                valid = len(set(spec)) >= 2 and value in spec
            else:
                valid = type(value) in {"boolean": (bool,), "integer": (int,),
                                         "number": (int, float)}[spec]
            if not valid:
                raise ValueError(f"{key}: invalid expectation for {name}")


def prompts(cases):
    for key, case in cases.items():
        yield {"id": key, "prompt": case["prompt"] +
               " Return only a JSON object with these fields. For lists choose one exact "
               "value. Use JSON primitives for typed fields. " + json.dumps(case["fields"])}


def grade(cases, responses):
    unknown = responses.keys() - cases.keys()
    if unknown:
        raise ValueError(f"Unexpected IDs: {sorted(unknown)}")
    passed = 0
    for key, case in cases.items():
        answer = responses.get(key, {}).get("answer")
        if not isinstance(answer, dict):
            print(f"FAIL {key} missing or invalid answer")
            continue
        errors = []
        for name, value in case["expected"].items():
            actual = answer.get(name)
            numeric = case["fields"][name] == "number"
            correct_type = type(actual) in (int, float) if numeric else type(actual) is type(value)
            if not correct_type or actual != value:
                errors.append(f"{name} expected {value!r}, got {actual!r}")
        if answer.keys() - case["fields"].keys():
            errors.append("unexpected fields")
        if errors:
            print(f"FAIL {key}", ", ".join(errors))
        else:
            print(f"PASS {key}")
            passed += 1
    print(f"{passed}/{len(cases)} cases passed")
    return passed == len(cases)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("responses", nargs="?", type=Path, help="omit to export prompts")
    args = parser.parse_args()
    try:
        cases = load(CASES)
        validate(cases)
        if args.responses:
            return int(not grade(cases, load(args.responses)))
        for prompt in prompts(cases):
            print(json.dumps(prompt))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
