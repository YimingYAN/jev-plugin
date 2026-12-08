# jev-use-case plugin

A Claude Code plugin with one skill, `jev-use-case`. It turns a repeated judgment (classify, route, score, triage, moderate, filter, gate) into a Jev decision spec:
fit check, Choice/Score/Noul questions, a single fan-out request, confidence routing, cost estimate and a calibration test plan.

## Contents
- `plugins/jev-use-case/skills/jev-use-case/SKILL.md`: the 8-step workflow and output template
- `references/use-case-catalog.md`: 16 proven use cases with question sets and costs
- `references/question-design.md`: question-writing rules and Jev's known weak spots
- `references/api.md`: request/response shapes, Python SDK, limits

## Install
```bash
claude plugin marketplace add YimingYAN/jev-plugin
claude plugin install jev-use-case@jev-tools
```
Then ask "design a Jev use case for …", or run `/jev-use-case:jev-use-case`.

Content is summarised from jevhub.io (independent of TypeSafe AI) as of November 2026. Check TypeSafe's docs before shipping.

## Dev helpers (not part of the plugin)
`tools/` holds two Python scripts (standard library only) for working on the plugin's numbers:
- `tools/estimate_cost.py`: monthly cost from volume, input size and questions
- `tools/calibrate.py`: accuracy by confidence band from a labelled CSV, and a suggested threshold

## License
MIT. See [LICENSE](LICENSE).
