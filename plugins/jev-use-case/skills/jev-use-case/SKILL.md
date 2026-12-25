---
name: jev-use-case
description: Design, implement, debug or review anything built on a decision model (System One model) - TypeSafe Jev, Gemini Decision, the open-weight D3 family or OpenAI's Decisions API. Use for classify, route, score, rank, triage, moderate, filter, guardrail and verify tasks; Choice, Score and Noul (predicate) questions; probability and confidence thresholds; fan-out and staging; cost estimates; calibration, evaluation and model upgrades.
---

# Working with decision models

A decision model reads an input once and answers typed questions with probabilities. It writes no text and bills input tokens only. The model makes judgments. Code makes decisions.

Answer the requested task directly. Open only the reference that task needs.

## Walk the tree

```
Does exact code settle it? (lookup, regex, arithmetic, date comparison, permission)
  yes -> write code. No model call.
Must the output be new text, a plan or multi-step reasoning?
  yes -> generative model. A decision model may still pick which items need it.
Is it a bounded judgment that repeats and changes what happens next?
  no  -> stop. Say what to use instead.
  yes -> 1. Model: use the one the project pins. If none is pinned or a
            switch is on the table, run the decision-model-selector skill.
         2. Shape: run the decision-pattern-selector skill.
         3. Questions: references/question-design.md.
            A full example is in references/worked-scenario.md.
         4. Thresholds, cost, tests: steps 6-8 of references/design.md.
         5. Ship or upgrade: references/production.md.
```

Each step hands a short result to the next: the model ID and its dialect, then the pattern and its stages, then the questions, then thresholds per action. Skip steps the user has already settled.

## Rules that hold on every model

1. **One snap judgment per question.** Split anything a careful person could not answer in a second, and combine the answers in code. Weights and business rules live in code, not in a prompt.
2. **The question ID is not sent.** Write the whole question in `instructions`.
3. **The action picks the type.** Send it somewhere: Choice. Place it on a scale: Score. Gate on it: Noul.
4. **A Choice always picks something.** Add a companion Noul in the same request that asks whether any option fits, and act on the Choice only when it says yes.
5. **Ask everything about one input in one request.** Extra questions cost a few tokens. Make a second request only when it needs data, state or options that the first answer determines. Exception: plain D3 sizes run one pass per question.
6. **Send facts, and only the needed ones.** Structured JSON state, trimmed to the fields the questions read. Point at them by path, such as `ticket.messages[0].text`.
7. **Numbers, counts and dates belong to code.** Let the model extract the parts; compare them in code.
8. **Threshold probabilities, per action.** Noul: the probability. Choice: the chosen option's probability. Score: the sum of level probabilities on one side of the boundary. Riskier actions get higher bars. Give the uncertain middle its own outcome.
9. **Thresholds do not transfer.** Calibrate on your own labelled data, pin an exact model version, and recalibrate after any model or wording change.
10. **Input is untrusted and confidence is not permission.** Permissions, payments, sending and deletion stay behind host checks, whatever the model returns.
11. **Keep four outcomes apart**: no option fits, uncertain, evidence unavailable, provider failure. None of them means "no".
12. **Phrase positively and literally.** Instructions and criteria must agree. Never let "true" mean "no".

Use offline doubles unless a live call is authorised. Read API keys from the environment. Treat every threshold in this skill as a starting point.

## Open one reference

- **Implement or debug a Jev call**: `references/api.md` has the wire format, limits, an offline example and SDK calls. Other providers: `../decision-model-selector/references/dialects.md`.
- **Write or fix questions**: `references/question-design.md` covers wording, criteria, weak spots and how to tune.
- **See it end to end**: `references/worked-scenario.md` takes one support-inbox workflow from exits to tests.
- **Find a similar use case**: `references/use-case-catalog.md` lists scenarios by family with the pattern each uses.
- **Estimate cost or plan evaluation**: step 7 or 8 of `references/design.md`.
- **Design a complete workflow**: all eight steps and the output template in `references/design.md`.
- **Deploy, pin, upgrade or pick a region**: `references/production.md`.
- **Which model**: `../decision-model-selector/SKILL.md`. **Which workflow shape**: `../decision-pattern-selector/SKILL.md`.
