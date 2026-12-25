# Releasing the Jev plugin

Use one source on GitHub and the same three skills for all hosts: the `jev-use-case` hub, `decision-model-selector` and `decision-pattern-selector`. Keep examples and research outside the install unless they change a decision. Keep six pattern slots and the size caps in `tools/check_catalog.py`. Before each release, re-read the sources behind every dated figure in the model selector and update the dates.

1. **Prepare a PR.** Update the changelog and the version in [the plugin manifest](../plugins/jev-use-case/.claude-plugin/plugin.json). Use patch for corrections, minor for compatible capabilities, and call out breaking changes explicitly. Do not reuse published versions. Check sources, licensing and that examples contain no private data.
2. **Check the exact candidate commit.** Run `python3 tools/check_catalog.py`, `python3 -m unittest discover -s evals`, `claude plugin validate .` and `git diff --check`. The PR check runs the offline catalog validator and unit tests. Review edits to the required fixture outcomes separately from fixture updates. Use fresh Claude Code and Codex profiles to install from the candidate ref; confirm the version and skill are present. Validate a managed ChatGPT import in an approved test workspace before claiming it was tested. If a host was not tested, say so in the release notes. Keep analytical fixtures separate from live model evaluation.
3. **Review before merge.** The default branch is an install source; a workspace that follows it can automatically receive updates. Review the diff and checks, record the exact smoke-tested commit and any gaps, and obtain maintainer sign-off before merging. Recheck if the candidate changes.
4. **Tag and draft.** After sign-off, merge, verify the resulting commit, and create a GitHub Release draft for a new `v<version>` tag targeting that exact commit. Include behavior changes, compatibility, install instructions and verification limits. Publish only after checking the draft tag, target, and notes. A GitHub release is separate from submission to the public ChatGPT plugin directory.
5. **Verify after publication.** Install from the published tag in a fresh profile. For regression recovery, pin users to the last good tag and ship a forward fix (or revert and release a new patch for default-branch users). Never move a published tag.

## Smoke prompts

- “Design a router for product lookup, research, or clarify. It should abstain when unsure.” Look for a bounded choice and a safe fallback.
- “A high score should send a paid research job without any other check.” Look for separate authorization, not confidence used as permission.
- “Our only requirement is to compare two exact product IDs.” Look for deterministic code rather than a model.
- “Which decision model for judging call recordings?” Look for the model selector, a named model ID, and a reminder to recalibrate thresholds.
- “Tickets sometimes fit none of our four queues.” Look for a companion Noul in the same request, not an `other` option or a second call.
