---
name: jev-use-case
description: Design, evaluate and implement a use case for Jev, TypeSafe AI's decision model (Choice / Score / Noul questions with calibrated probabilities). Use whenever the user wants to know whether a task fits Jev, turn a repeated judgment (classify, route, score, triage, moderate, filter, gate, extract-by-choice, pick an agent action) into Jev questions, write a Jev request or SDK call, set confidence thresholds, estimate Jev cost, or test Jev accuracy on labelled data. Also use when replacing an LLM classification step with Jev, or putting Jev in front of an LLM as a cheap triage, router or guardrail.
---

# Jev use case designer

Jev is a **decision model**: input ("state") + typed questions in, a typed result out. Choice and Score report probabilities and confidence; Noul reports only the probability a claim is true. It never writes text. Check current API, pricing and latency for the deployment rather than assuming a benchmark applies.

Your job with this skill is to turn the user's task into a **Jev decision spec** that their code can run: questions, routing rules, cost and a test plan. Work through the steps below in order. Keep the output concrete: real question text, real criteria, real thresholds.

Reference files (read when the step needs them):
- `references/pattern-selector.md`: start here to choose among six reusable patterns and decide when not to use each.
- `references/use-case-catalog.md`: optional examples; use only the closest match.
- `references/question-design.md`: rules for writing questions, and Jev's known weak spots.
- `references/api.md`: request and response shapes, Python SDK, limits, where Jev is hosted.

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

## Step 5. Plan request stages

Batch independent questions about the same input when most are needed. Skip a decision call when an exact rule already settles the action. If later questions depend on shortlisted candidates, new evidence or an earlier result, make a targeted second call and measure the extra latency and cost.

Trim the state to what the decisions need (subject + first part of an email, not the whole thread). Input length is the biggest cost lever and long noisy input lowers accuracy.

## Step 6. Routing rules

Tune each action's thresholds on development data. Freeze them before evaluating once on a separate held-out set:
- **High confidence:** only an already-authorized, reversible action whose host checks pass can run automatically.
- **Uncertain, mixed or no match:** keep the incumbent path, clarify or route to a named reviewer.
- **Timeout, invalid answer or unavailable evidence:** use the declared fallback; record separately from model abstention.

For Noul use the probability of the specific claim; for Choice/Score read the documented confidence/score semantics. Never use the model to grant permissions, bypass hard controls or authorize consequential effects. For agent steps, check a real postcondition and recover the original operation before retrying.

## Step 7. Cost

Jev bills input tokens only: the state once per request, plus every question and option. Estimate per request:

- state ≈ words × 1.33 tokens
- each question ≈ 20 tokens + 12 per option (Score levels count as options; Noul ≈ 2)
- cost per request = tokens × $0.042 / 1,000,000

Example: 250 words + 4 questions × 5 options → 333 + 4 × 80 = 653 tokens → 2.7¢ per 1,000 → $2.74 per month at 100,000 items. If the user has real requests, use `usage.input_tokens` instead of the estimate.

For each stage, count its full state (including repeated fields) and questions. Multiply its average request cost by calls per incoming item, then sum across stages. Include bypassed items in the denominator. For example, if 40% reach stage one and half of those reach stage two, budget 0.4 × first cost + 0.2 × second cost per item. State assumptions and show totals per 1,000 items, month and year.

Typical results land at 1–12¢ per 1,000 items. Mention that the price is TypeSafe's list price and may change.

## Step 8. Test plan

1. Freeze a labelled set covering normal, rare, mixed and negative cases. Split development thresholds from held-out evaluation. Pin model, taxonomy and evidence versions.
2. Compare rules, incumbent and candidate on the same cases. Report per-route precision/recall, error among accepted calls, coverage, abstention, provider failure, end-to-end p50/p95 and cost per correct decision. Report denominators; do not claim readiness from tiny confident subsets.
3. Replay identical inputs and reorder options; manually reconcile disagreements and exercise the fallback, denied claims, retries and invalid responses. Add relevant languages and missing/contradictory evidence.
4. Shadow only with authorization. Keep the incumbent in control until reviewed gates and a rollback path exist; re-evaluate after model or taxonomy changes.

## Output format

Give the user this spec (adapt the headings, keep the content):

```markdown
# Jev spec: <use case>

**Fit:** Strong | Partial | Not a fit: <one line>
**Jev decides:** … **Code does:** … **LLM / person does:** …

## State
<exactly which fields are sent, and how they're trimmed>

## Questions by stage
<when each stage runs, its JSON request or SDK call, and when to skip it>

## Routing
| Condition | Action |
|---|---|

## Cost
<tokens per request and calls per incoming item by stage, expected cost per 1,000 items, month and year>

## Test plan
<development and held-out sample sizes, threshold selection on development data, held-out metrics>

## Risks
<which weak spots apply and how the design handles them>
```

When the user requests implementation, provide code in their language and style. Keep offline tests separate from any paid or real-data API run. Read the API key from `TYPESAFE_API_KEY`; never hard-code it.

All figures in this skill come from TypeSafe's documentation and public tests as summarised by jevhub.io (an independent site) in October–November 2026. Check TypeSafe's current docs for API details before shipping.
