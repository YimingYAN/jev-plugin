---
name: jev-use-case
description: Design, evaluate and implement a use case for Jev, TypeSafe AI's decision model (Choice / Score / Noul questions with calibrated probabilities). Use whenever the user wants to know whether a task fits Jev, turn a repeated judgment (classify, route, score, triage, moderate, filter, gate, extract-by-choice, pick an agent action) into Jev questions, write a Jev request or SDK call, set confidence thresholds, estimate Jev cost, or test Jev accuracy on labelled data. Also use when replacing an LLM classification step with Jev, or putting Jev in front of an LLM as a cheap triage, router or guardrail.
---

# Jev use case designer

Jev is a **decision model**: input ("state") + typed questions in, one of *your* answers out, with a probability per option and a confidence score. It never writes text. It answers in 70–500 ms and costs $0.042 per million input tokens; output is free.

Your job with this skill is to turn the user's task into a **Jev decision spec** that their code can run: questions, routing rules, cost and a test plan. Work through the steps below in order. Keep the output concrete: real question text, real criteria, real thresholds.

Reference files (read when the step needs them):
- `references/use-case-catalog.md`: 16 proven use cases with their question sets and costs. Start here to find the nearest pattern.
- `references/question-design.md`: rules for writing questions, and Jev's known weak spots.
- `references/api.md`: request and response shapes, Python SDK, limits, where Jev is hosted.
- `scripts/estimate_cost.py`: monthly cost from volume, input length and questions.
- `scripts/calibrate.py`: accuracy by confidence band from a labelled CSV, and suggested thresholds.

## Step 1. Fit check

Jev fits when **all** of these hold:
- The possible answers are known in advance (a category, a level on a scale, yes/no).
- The decision repeats often (hundreds to millions of times), so cost and speed compound.
- The input is text (or can be turned into text). Images are experimental only; no audio or video.
- A wrong answer can be caught: by a threshold, a review step, or a hard rule in code.

Jev is the wrong tool, or only part of the answer, when:
- The output must be written text, code, a summary or an explanation. Use an LLM for that, and use Jev to decide *which* items need it.
- The task needs multi-step reasoning or planning.
- It needs counting, arithmetic or date comparison. Do that in code.
- It depends on broad specialist knowledge or very fine distinctions (published tests: last of 12 on legal questions; 78.8% vs 84% on 77-way intent routing).

State the verdict as **Strong fit / Partial fit (Jev for X, LLM or code for Y) / Not a fit**, with one line of reasoning. If it's not a fit, stop and say what to use instead.

## Step 2. Map the decision tree

Before writing any question, write down what the system **does** after the decision: every branch, queue, flag, block or escalation. Then list every judgment needed to choose between those actions. Each judgment becomes one question.

Split any judgment that hides several judgments. One broad question loses accuracy badly. In one published phishing test, a single yes/no scored 62.6%; the same job as five narrow questions scored 95%.

Push everything mechanical into code: counting, maths, date ordering, lookups, regex candidate-finding, filtering irrelevant text.

## Step 3. Choose the question type from the action

| Your code will… | Type | Shape |
|---|---|---|
| send it somewhere (queue, label, handler) | **Choice** | one option from up to 255, each with a description |
| sort, rank or threshold it | **Score** | 2–10 ordered levels, described in words |
| gate on it (block, flag, escalate) | **Noul** | probability a single statement is true |

If you catch yourself writing a Choice with options like low/medium/high, use a Score. If you cannot say what the code does with an answer, the question is too big or unnecessary.

## Step 4. Write the questions

Follow `references/question-design.md`. The essentials:
- Put the **full question in `instructions`**. The question ID is never sent to the model.
- Choice: mutually exclusive options, a few words of description each, plus an `other` / `none` escape option. Only list options your code treats differently; every option is billed input.
- Score: 4–5 levels is usually enough; word each level so two people would agree.
- Noul: one claim per question; use the `true` / `false` criteria to settle edge cases. Never make "true" mean "no".
- Write literally. Jev answers the question as written, not the one you meant.

## Step 5. Fan out in one request

Put every question about the same input into **one request**, including ones only some branches use ("speculative fan-out"). The input is billed once, questions are answered in parallel and independently, and latency barely changes. Only make a second call when a question needs an earlier answer written into it.

Trim the state to what the decisions need (subject + first part of an email, not the whole thread). Input length is the biggest cost lever and long noisy input lowers accuracy.

## Step 6. Routing rules

Turn answers into actions with thresholds, never with the top answer alone:
- **High confidence → act automatically.**
- **Middle → confirm, review, or send to a stronger model.**
- **Low (below ~0.5), or `other` → a person.**

Scale the threshold with the cost of being wrong: TypeSafe's examples use 0.6–0.7 for low-risk, reversible actions and 0.85–0.9 for risky ones (moving money). Noul answers have no confidence value: use the probability itself (e.g. act at ≥ 0.8, review at 0.5–0.8). For long category lists, fall back to a broader category when confidence is low instead of guessing the specific one.

Define the **in-between path first**: who owns the review queue and how fast it is worked. Keep hard safety rules in code ahead of Jev; a confident answer can still be wrong, and text in the input can steer it.

## Step 7. Cost

Run `scripts/estimate_cost.py` with the user's volume, words per item and question count, e.g.:

```bash
python3 scripts/estimate_cost.py --items-per-month 100000 --words-per-item 250 --questions 4 --options-per-question 5
```

Typical results land at 1–12¢ per 1,000 items. Mention that the price is TypeSafe's list price and may change.

## Step 8. Test plan

1. Label 100–300 real items by hand (the right answer for each question that drives an action).
2. Run them through Jev and save `label, prediction, confidence` per question to CSV.
3. Run `scripts/calibrate.py results.csv --target-accuracy 0.95` to see accuracy per confidence band and the lowest safe auto-act threshold.
4. Reorder Choice options and re-run a sample; Jev leans toward the first option, so answers should not change.
5. Include adversarial and edge cases (injected instructions, non-English text if relevant).
6. Log Jev's answer next to the reviewer's decision in production and re-tune thresholds after a few hundred items, and again whenever the model version changes.

## Output format

Give the user this spec (adapt the headings, keep the content):

```markdown
# Jev spec: <use case>

**Fit:** Strong | Partial | Not a fit: <one line>
**Jev decides:** … **Code does:** … **LLM / person does:** …

## State
<exactly which fields are sent, and how they're trimmed>

## Questions (one request)
<JSON request body, or Python SDK call>

## Routing
| Condition | Action |
|---|---|

## Cost
<estimate_cost.py output: per 1,000 and per month>

## Test plan
<labelled sample size, which questions to check, thresholds to tune>

## Risks
<which weak spots apply and how the design handles them>
```

When the user has a codebase, also write the integration code (Python SDK or HTTP call plus the routing function) in their language and style. Read the API key from `TYPESAFE_API_KEY`; never hard-code it.

All figures in this skill come from TypeSafe's documentation and public tests as summarised by jevhub.io (an independent site) in October–November 2026. Check TypeSafe's current docs for API details before shipping.
