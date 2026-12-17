# jev-use-case plugin

A decision-design plugin with one skill, `jev-use-case`. It turns a repeated judgment (classify, route, score, triage, moderate, filter, gate) into a Jev decision spec:
fit check, pattern selection, Choice/Score/Noul questions, routing policy, cost estimate and a calibration test plan.

## Contents
- `plugins/jev-use-case/skills/jev-use-case/SKILL.md`: task-specific starting points
- [Full design](plugins/jev-use-case/skills/jev-use-case/references/design.md) contains the eight steps and output template
- [Pattern selector](plugins/jev-use-case/skills/jev-use-case/references/pattern-selector.md): six decision patterns, with when to use or avoid each
- [Use-case catalog](plugins/jev-use-case/skills/jev-use-case/references/use-case-catalog.md): optional examples for specific domains
- `references/question-design.md`: question-writing rules and Jev's known weak spots
- `references/api.md`: request and answer fields, SDK links and an offline Python example
- [Production checklist](plugins/jev-use-case/skills/jev-use-case/references/production.md) covers model pins, regional processing and safe rollback.

## Install

The plugin helps design and test a decision spec. Installing it does not call Jev, configure an API key, or give the skill permission to act on its recommendations.

### Claude Code

```sh
claude plugin marketplace add YimingYAN/jev-plugin
claude plugin install jev-use-case@jev-tools
```

Ask "Design a Jev use case for …", or run `/jev-use-case:jev-use-case`.

### Codex CLI and desktop

```sh
codex plugin marketplace add YimingYAN/jev-plugin
codex plugin add jev-use-case@jev-tools
```

Alternatively, after adding the marketplace, open **Plugins** in Codex in the ChatGPT desktop app, choose the `jev-tools` source, and install `jev-use-case`. Start a new Codex session and ask it to use the `jev-use-case` skill. These commands set up Codex, not ChatGPT web. See [OpenAI’s Codex marketplace guide](https://developers.openai.com/plugins/build/plugins#add-a-marketplace-from-the-cli).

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

The installed API/cost reference uses historical public material. Check TypeSafe's current docs before shipping. This project is independent of TypeSafe.

## Skill evaluations

[Run the ten decision cases](evals/README.md) against the plugin and a baseline. Test the grader offline with `python3 -m unittest discover -s evals`.

## Dev helpers (not part of the plugin)
`tools/` holds standard-library Python scripts for developing the plugin:
- `tools/estimate_cost.py`: monthly cost from volume, input size and questions
- `tools/calibrate.py`: accuracy by confidence band from a labelled CSV, and a suggested threshold
- `python3 tools/check_catalog.py`: offline check for package size, case IDs, and fixture coverage. No API key needed.

## Releases

See the [changelog](CHANGELOG.md) and [release checklist](docs/releasing.md).

## License
MIT. See [LICENSE](LICENSE).
