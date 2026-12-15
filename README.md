# jev-use-case plugin

A Claude Code plugin with one skill, `jev-use-case`. It turns a repeated judgment (classify, route, score, triage, moderate, filter, gate) into a Jev decision spec:
fit check, pattern selection, Choice/Score/Noul questions, routing policy, cost estimate and a calibration test plan.

## Contents
- `plugins/jev-use-case/skills/jev-use-case/SKILL.md`: the 8-step workflow and output template
- [Pattern selector](plugins/jev-use-case/skills/jev-use-case/references/pattern-selector.md): six decision patterns, with when to use or avoid each
- [Use-case catalog](plugins/jev-use-case/skills/jev-use-case/references/use-case-catalog.md): optional examples for specific domains
- `references/question-design.md`: question-writing rules and Jev's known weak spots
- `references/api.md`: request/response shapes, Python SDK, limits

## Install
```bash
claude plugin marketplace add YimingYAN/jev-plugin
claude plugin install jev-use-case@jev-tools
```
Then ask "design a Jev use case for …", or run `/jev-use-case:jev-use-case`.

## Evidence and examples (not installed)
- [Summit casebook](docs/summit-examples.md): five talks, with recipes and evidence limits.
- [Field research and maintenance rules](docs/research-notes.md): original sources, candidate patterns and the bar for adding one.
- [Synthetic boundary fixtures](examples/decision-fixtures.jsonl): expected host behavior, not model outputs or accuracy measurements.

The installed API/cost reference uses historical public material. Check TypeSafe's current docs before shipping. This project is independent of TypeSafe.

## Dev helpers (not part of the plugin)
`tools/` holds standard-library Python scripts for developing the plugin:
- `tools/estimate_cost.py`: monthly cost from volume, input size and questions
- `tools/calibrate.py`: accuracy by confidence band from a labelled CSV, and a suggested threshold
- `python3 tools/check_catalog.py`: offline check for package size, case IDs, and fixture coverage. No API key needed.

## License
MIT. See [LICENSE](LICENSE).
