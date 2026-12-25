---
name: decision-model-selector
description: Choose or compare decision models (System One models) - TypeSafe Jev 1.16, Gemini Decision 2, the open-weight D3 family, OpenAI's Decisions API. Use for "which decision model should we use", vendor comparisons, benchmark, price, latency and calibration questions, self-hosting, and porting or upgrading (Jev 1.14 to 1.16, Gemini Decision 1 to 2).
---

# Choose the decision model

Skip this skill when the project already pins a model and nobody asked to change it. Reviewed 25 December 2026; figures move, so check the linked sources before quoting them.

## Walk the tree

Ask in order. Stop at the first yes.

```
1. Must inputs stay on hardware you control, or do you need open weights
   or no per-token bill?
   yes -> D3 (Apache-2.0). Pick the size in references/d3.md
2. Is the evidence audio, video or a PDF you cannot turn into text,
   or do you need more than 10 Score levels?
   yes -> gemini-decision-2
3. Is the input routinely larger than 64k tokens?
   yes -> gemini-decision-2 (262k standard). Jev reaches 262k only
          through an opt-in header that is slower and may be less accurate
4. Do you need a dated support guarantee, US-only processing,
   the lowest price per token or the lowest latency?
   yes -> jev-1.16.0
5. Will the questions stay loosely worded (written by people who will
   not tune them), or is calibration the top concern?
   yes -> gemini-decision-2
6. Is the evidence an OpenAI-format transcript with tool calls, or is
   the team limited to OpenAI or Azure?
   yes -> gpt-6-luna, with the cautions below
7. Otherwise -> jev-1.16.0 for volume and speed, gemini-decision-2 for
   headroom. Run both on the same labelled cases before committing.
```

## One line per model

| Model | Pick it for | Watch for |
| --- | --- | --- |
| `jev-1.16.0` (TypeSafe) | Cheapest paid tokens ($0.042/M), fastest, 24-month support promise, US-only endpoint | Reads literally; leans to the first Choice option; 1.14 changed some answers between identical calls in field tests; images are opt-in and not production-ready |
| `gemini-decision-2` (Google) | Top of independent boards, best calibration, native audio/video/PDF, 1,000 questions per request, free tier | $0.10/M; slower tail latency; sibling questions can shift numbers slightly; not a drop-in upgrade from Decision 1 |
| D3 (`vllm-sr/d3-ultra`, `d3.1-nano`, ...) | Self-hosting, data residency, fixed GPU cost, images and video | You run it; plain sizes answer each question in its own pass; scores are self-reported |
| `gpt-6-luna` (OpenAI Decisions) | Conversation and tool-call input, prompt caching, repeatable answers | Near the bottom of the broad index (35th of 37), priced like Gemini at more than twice Jev, rarely signals doubt |

## Rules for any choice

- A clear question closes most of the gap. In one independent test a 10-point spread between models on a vague question shrank to about 3 points once the rule was written down. Fix the question before switching model.
- Benchmarks rank models; they do not predict your task. Compare candidates on your own labelled cases: error among auto-acted items, coverage, p95 latency, cost per decision.
- Probabilities, confidence values and thresholds do not transfer between models or versions. Recalibrate every threshold after any switch.
- The request shapes differ. Hide the provider behind one function that takes state and questions and returns normalised answers. See `references/dialects.md`.
- Pin an exact version and log the `model` the response reports. For Jev pin `jev-1.16.0`: `jev-latest` still points to 1.14.

## Hand back

State the pick in this form so the next step can use it:

```
Model: <exact id> via <endpoint or runtime>
Why: <the branch of the tree that decided it>
Dialect: <state|input>, <Noul criteria keys>, <threshold field per question type>
Fan-out: one request for all questions | split, because <reason>
To verify on our data: <2-3 checks>
```

Then choose the workflow shape with the `decision-pattern-selector` skill and write the questions with the `jev-use-case` skill.

## References

- `references/comparison.md`: limits, prices, benchmark and field results with sources and dates.
- `references/dialects.md`: request and answer shapes per provider, what `confidence` means in each, and a porting checklist.
- `references/d3.md`: D3 sizes, hardware, serving commands and the fan-out difference.
