# Decision-model skill evaluations

Two sets live here. `cases.jsonl` holds fifteen constrained prompts with exact answer keys. `cases/` holds four open-ended prompts graded against written checks.

## Constrained prompts

Fifteen constrained decision prompts cover the six patterns, staged cost, threshold selection, exact arithmetic, original writing, model selection, version pinning, porting between providers and no-fit handling. Each case passes only if every field matches, including JSON types. The score measures decisions and format compliance. It does not measure automatic skill discovery, full spec quality or Jev API accuracy.

### Offline

Run from the repository root with Python 3.9+.

```sh
python3 -m unittest discover -s evals
python3 tools/eval_skill.py > /tmp/prompts.jsonl
```

The tests use synthetic answers to check the grader. For any assistant, send just each exported prompt in a fresh session with the skill loaded. Keep the answer key out of context. Save one line per case, for example `{"id":"exact","answer":{"method":"code","jev_calls":0}}`. Grade with `python3 tools/eval_skill.py /tmp/answers.jsonl`. Exit codes are 0 for all passed, 1 for failed or missing answers, 2 for invalid input including duplicate or unknown IDs.

### Optional Claude Code comparison

Use an authenticated Claude Code CLI with no global Jev installation or unrelated skills. Set MODEL to a pinned model ID. Each run makes fifteen Claude requests and may incur charges. Neither command needs Jev credentials.

```sh
python3 evals/run_claude.py --model "$MODEL" --baseline > /tmp/baseline.jsonl
python3 evals/run_claude.py --model "$MODEL" > /tmp/skill.jsonl
python3 tools/eval_skill.py /tmp/baseline.jsonl
python3 tools/eval_skill.py /tmp/skill.jsonl
```

The runner starts each prompt in an empty directory. The skill arm explicitly invokes the hub skill, which hands off to the model and pattern selectors. The baseline omits both plugin and slash command. Check raw responses for invocation errors or extra prose before interpreting failures. Record the git revision, CLI version and model alongside both files. Compare paired failures and repeat before attributing small changes to the skill.

## Open-ended cases

Each folder under `cases/` is one realistic request: `prompt.md` (run settings, then the user's message), `case.yaml` (the name and what a good answer looks like) and `graders/` (one pass/fail statement per file). The layout is the one `claude plugin eval` reads. An offline test checks that every folder is complete.

| Case | Request | Checks |
| --- | --- | --- |
| `pick-model-us-only-tickets` | Choose a model for 2M tickets a month that must be processed in the US | 6 |
| `design-returns-inbox` | Design questions, routing code, thresholds and tests for a returns inbox on Jev | 8 |
| `port-jev-to-gemini-decision-2` | Port a Jev 1.14 call to Gemini Decision 2 | 6 |
| `fix-vague-lead-question` | Repair a single vague yes/no question that is acted on at 0.5 | 7 |

To run one by hand, start a fresh session with the plugin installed, send only the prompt, save the answer, then have a second session judge the answer against each statement without seeing which version produced it. Repeat with the previous release as the baseline.

### Results, 25 December 2026

One run per case and version. The new three-skill plugin was compared with the single-skill 0.2.0 release candidate. Each run was told to read the skill, so this does not measure automatic triggering.

| Case | 0.3.0 | 0.2.0 |
| --- | --- | --- |
| `pick-model-us-only-tickets` | 6 of 6 | 4 of 6 |
| `design-returns-inbox` | 8 of 8 | 7 of 8 |
| `port-jev-to-gemini-decision-2` | 6 of 6 | 0 of 6 |
| `fix-vague-lead-question` | 7 of 7 | 5 of 7 |
| Total | 27 of 27 | 16 of 27 |

Read these with care:

- The checks were written by the author of 0.3.0, and a perfect score means they cannot show where 0.3.0 is weak.
- Sixteen checks pass for both versions. The Gemini case accounts for six of the eleven that differ, and all six follow from 0.2.0 having no Gemini reference.
- Four results for 0.2.0 were close calls. Graded strictly it scores 14, leniently 18.
- No check verifies that the facts in an answer are right or that its code runs.
- 0.3.0 used about 10% more tokens per run. Time was about the same.

Before the next comparison: split checks that bundle two claims, add checks for factual accuracy and for code that runs, add a no-plugin baseline, and run each case at least three times.
