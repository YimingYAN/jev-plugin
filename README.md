# jev-use-case plugin

Best practices for decision models, packaged for coding agents. A decision model (also called a System One model) reads an input and answers typed questions with probabilities: pick one option, rate on a scale, or say how likely a statement is true. The plugin covers TypeSafe Jev 1.16, Gemini Decision 2 and the open-weight D3 family, with OpenAI's Decisions API as a comparison point.

After installing it, an agent knows when a decision model fits, which model to use, which workflow shape to build, how to word the questions, where to set thresholds and how to test the result.

## Three skills, one decision tree

```
Task arrives
 |
 +- exact rule settles it? ---------------> code, no model
 +- needs new text or reasoning? ---------> generative model
 +- bounded, repeated judgment
     |
     1. Which model?      decision-model-selector    -> model ID, dialect, fan-out rule
     2. Which shape?      decision-pattern-selector  -> pattern, stages, outcomes
     3. Which questions?  jev-use-case               -> question design, worked scenario
     4. Thresholds, cost, tests                      -> design steps 6-8
     5. Ship or upgrade                              -> production checklist
```

| Skill | Answers | Hands back |
| --- | --- | --- |
| [`jev-use-case`](plugins/jev-use-case/skills/jev-use-case/SKILL.md) | Is this a decision-model task, and how do I build it? | A decision spec or working code |
| [`decision-model-selector`](plugins/jev-use-case/skills/decision-model-selector/SKILL.md) | Jev, Gemini Decision, D3 or OpenAI? | Model ID, endpoint, request dialect, what to verify |
| [`decision-pattern-selector`](plugins/jev-use-case/skills/decision-pattern-selector/SKILL.md) | Which of six workflow shapes? | Pattern, stages, question types, outcomes |

`jev-use-case` is the hub. It carries the fit check and twelve rules that hold on every model, so an agent that loads only this skill already avoids the common mistakes. The two selectors each answer one question and return a short fixed block that the next step consumes. Each skill also triggers on its own: "which decision model should we use?" loads only the model selector. Every `SKILL.md` stays under 6 KiB and opens with a tree; detail sits in references that are read only when needed.

## Contents

Hub, `plugins/jev-use-case/skills/jev-use-case/`:
- [Question design](plugins/jev-use-case/skills/jev-use-case/references/question-design.md): facts, judgments and gates; wording rules with before and after; criteria structure; no-fit handling; tuning against labels; weak spots.
- [Worked scenario](plugins/jev-use-case/skills/jev-use-case/references/worked-scenario.md): a support inbox from exits to request, decision code, tests, cost and porting.
- [Use-case catalog](plugins/jev-use-case/skills/jev-use-case/references/use-case-catalog.md): scenarios by family with the questions each asks and what stays in code.
- [Full design](plugins/jev-use-case/skills/jev-use-case/references/design.md): eight steps and the output template.
- [Jev API](plugins/jev-use-case/skills/jev-use-case/references/api.md): wire format, limits for Jev 1.16, an offline Python example, SDK calls.
- [Production](plugins/jev-use-case/skills/jev-use-case/references/production.md): version pins, regions, operations, and the Jev 1.14 → 1.16 and Gemini Decision 1 → 2 upgrades.

Model selector, `plugins/jev-use-case/skills/decision-model-selector/`:
- [Comparison](plugins/jev-use-case/skills/decision-model-selector/references/comparison.md): limits, prices, independent benchmarks and field tests, with sources and dates.
- [Dialects](plugins/jev-use-case/skills/decision-model-selector/references/dialects.md): request and answer shapes per provider, what `confidence` means in each, porting checklist.
- [D3](plugins/jev-use-case/skills/decision-model-selector/references/d3.md): sizes, hardware, serving, and why fan-out behaves differently.

Pattern selector, `plugins/jev-use-case/skills/decision-pattern-selector/`:
- [Building blocks](plugins/jev-use-case/skills/decision-pattern-selector/references/building-blocks.md): fan-out, Noul screen, companion Noul, probability and confidence routing, composite scoring, duplicate collapse, and how the six patterns use them.

## Install

The plugin helps design and test a decision spec. Installing it does not call any model, configure an API key, or give a skill permission to act on its recommendations.

### Claude Code

```sh
claude plugin marketplace add YimingYAN/jev-plugin
claude plugin install jev-use-case@jev-tools
```

Ask "Design a decision-model workflow for …" or "Which decision model should we use for …", or run `/jev-use-case:jev-use-case`, `/jev-use-case:decision-model-selector` or `/jev-use-case:decision-pattern-selector`.

### Codex CLI and desktop

```sh
codex plugin marketplace add YimingYAN/jev-plugin
codex plugin add jev-use-case@jev-tools
```

Alternatively, after adding the marketplace, open **Plugins** in Codex in the ChatGPT desktop app, choose the `jev-tools` source, and install `jev-use-case`. Start a new Codex session and ask it to use the `jev-use-case` skill; it hands off to the two selectors. These commands set up Codex, not ChatGPT web. See [OpenAI’s Codex marketplace guide](https://developers.openai.com/plugins/build/plugins#add-a-marketplace-from-the-cli).

### ChatGPT web (managed workspace)

A workspace admin can import the same GitHub marketplace from [Admin Console](https://admin.openai.com/) → **Plugins** → **Add** → **Import marketplace**.

1. Set **Source** to `https://github.com/YimingYAN/jev-plugin`. Leave **Path** blank. Leave the ref blank to follow the default branch, or enter a published release tag for a fixed version.
2. Authorize GitHub and confirm `jev-use-case` appears in the import results. Set its installation policy to **Available** for the intended users.
3. Open **Plugins** in the workspace and install `jev-use-case`. In a new chat, mention it and ask it to design a decision.

See [OpenAI’s GitHub import guide](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github). Direct GitHub sync is a workspace admin feature. For personal ChatGPT, a compatible plugin ZIP is a manual copy where **Add ZIP file** is available, and does not sync with GitHub. See [personal plugin ZIPs](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt) (upload availability depends on your account).

## Evidence and examples (not installed)
- [Summit casebook](docs/summit-examples.md): five talks, with recipes and evidence limits.
- [Field research and maintenance rules](docs/research-notes.md): original sources, candidate patterns and the bar for adding one.
- [Synthetic boundary fixtures](examples/decision-fixtures.jsonl): expected host behavior, not model outputs or accuracy measurements.

The installed references cite vendor documentation and independent tests read on 22–25 December 2026; [research notes](docs/research-notes.md#model-landscape-december-2026) list the sources and what was not verified. Prices, limits and rankings change, so check current docs before shipping. This project is independent of TypeSafe, Google, OpenAI and the vLLM project. TypeSafe publishes its own [agent skill](https://docs.typesafe.ai/agent-skill) for SDK detail; the two can be installed together.

## Skill evaluations

[Run the fifteen decision cases and four open-ended cases](evals/README.md) against the plugin and a baseline; the first open-ended comparison is recorded there. Test the grader offline with `python3 -m unittest discover -s evals`.

## Dev helpers (not part of the plugin)
`tools/` holds standard-library Python scripts for developing the plugin:
- `tools/estimate_cost.py`: monthly cost from volume, input size and questions
- `tools/calibrate.py`: accuracy by confidence band from a labelled CSV, and a suggested threshold
- `python3 tools/check_catalog.py`: offline check for the three-skill layout, file size caps, links between skills, the six patterns and fixture coverage. No API key needed.

## Releases

See the [changelog](CHANGELOG.md) and [release checklist](docs/releasing.md).

## License
MIT. See [LICENSE](LICENSE).
