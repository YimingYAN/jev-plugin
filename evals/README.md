# Jev skill evaluations

Fifteen constrained decision prompts cover the six patterns, staged cost, threshold selection, exact arithmetic, original writing, model selection, version pinning, porting between providers and no-fit handling. Each case passes only if every field matches, including JSON types. The score measures decisions and format compliance. It does not measure automatic skill discovery, full spec quality or Jev API accuracy.

## Offline

Run from the repository root with Python 3.9+.

```sh
python3 -m unittest discover -s evals
python3 tools/eval_skill.py > /tmp/prompts.jsonl
```

The tests use synthetic answers to check the grader. For any assistant, send just each exported prompt in a fresh session with the skill loaded. Keep the answer key out of context. Save one line per case, for example `{"id":"exact","answer":{"method":"code","jev_calls":0}}`. Grade with `python3 tools/eval_skill.py /tmp/answers.jsonl`. Exit codes are 0 for all passed, 1 for failed or missing answers, 2 for invalid input including duplicate or unknown IDs.

## Optional Claude Code comparison

Use an authenticated Claude Code CLI with no global Jev installation or unrelated skills. Set MODEL to a pinned model ID. Each run makes fifteen Claude requests and may incur charges. Neither command needs Jev credentials.

```sh
python3 evals/run_claude.py --model "$MODEL" --baseline > /tmp/baseline.jsonl
python3 evals/run_claude.py --model "$MODEL" > /tmp/skill.jsonl
python3 tools/eval_skill.py /tmp/baseline.jsonl
python3 tools/eval_skill.py /tmp/skill.jsonl
```

The runner starts each prompt in an empty directory. The skill arm explicitly invokes the hub skill, which hands off to the model and pattern selectors. The baseline omits both plugin and slash command. Check raw responses for invocation errors or extra prose before interpreting failures. Record the git revision, CLI version and model alongside both files. Compare paired failures and repeat before attributing small changes to the skill.
