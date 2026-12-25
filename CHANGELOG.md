# Changelog

## 0.3.0

- Widen the plugin from Jev to decision models in general. Add a `decision-model-selector` skill: a tree for choosing between Jev 1.16, Gemini Decision 2, the D3 family and OpenAI's Decisions API, a dated comparison with sources, request dialects per provider and a porting checklist.
- Move the six-pattern selector into its own `decision-pattern-selector` skill with a tree, and add a reference that maps the patterns to fan-out, companion Nouls, probability routing and composite scoring.
- Give the `jev-use-case` hub a fit-check tree and twelve rules that hold on every model. Add a worked support-inbox scenario with tested decision code, and regroup the use-case catalog by scenario family.
- Update Jev facts to 1.16: pin `jev-1.16.0` (the `jev-latest` alias still serves 1.14), long-term support dates, limits, opt-in headers, promotional price. Cover the Jev 1.14 → 1.16 and Gemini Decision 1 → 2 upgrades.
- Replace the `other` option with a companion Noul for no-fit inputs, and threshold probabilities instead of provider-specific `confidence`.
- Breaking for anyone linking to it: `references/pattern-selector.md` moved to `skills/decision-pattern-selector/SKILL.md`.
- Replace the single 26 KiB package cap with per-file caps. Add five eval cases and offline tests for the layout and the worked scenario.
- Add four open-ended eval cases under `evals/cases/` with written checks, and record the first comparison with 0.2.0 in `evals/README.md`.
- Publish releases from a workflow: when `main` carries an untagged version, it tags the commit, publishes the GitHub release and attaches `jev-use-case.zip` for ChatGPT web. Document installation per host in the README.

## 0.2.0 (not released on its own; included in 0.3.0)

- Add a compact selector for six decision patterns: when to use each, when to avoid it, and what to do when the model abstains.
- Keep the summit casebook, primary-source research and synthetic fixtures in the repository, outside the installed skill.
- Separate model recommendations from authorization. Prefer narrow questions and evidence checks over blanket fan-out.
- Document GitHub installation for Claude Code, Codex, and managed ChatGPT workspaces. Add offline release checks.

## 0.1.2

- Move developer cost and calibration scripts out of the installed plugin.
