---
name: jev-use-case
description: Implement, debug or design TypeSafe Jev integrations. Use for Choice, Score and Noul questions, API requests, routing, confidence gates, cost estimates and evaluation.
---

# Working with Jev

Answer the requested task directly. Open only the relevant reference. For a narrow API question, give the field or code the user needs and stop.

- **Implement or debug** — `references/api.md` for the wire format, SDK links and a runnable decision function.
- **Deploy or upgrade** — `references/production.md` for model pins, regional processing, workspace limits and rollback.
- **Write questions** — `references/question-design.md` for Choice (pick an option), Score (rate on a scale) or Noul (probability of one claim).
- **Pick a pattern** — `references/pattern-selector.md` for tradeoffs. Open `references/use-case-catalog.md` only for a domain example.
- **Estimate cost or evaluate** — use just step 7 or 8 of `references/design.md`.
- **Design a complete workflow** — follow all eight steps and the output template in `references/design.md`.

Keep exact rules, permissions and actions in application code. Send only approved evidence. Batch independent questions over the same state. On missing, invalid or uncertain answers, preserve the existing path or request review. Use offline doubles unless a live call is authorized. Treat thresholds as examples until calibrated.
