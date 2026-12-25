# Full design workflow

Eight steps from a repeated judgment to a spec someone can build and test. The steps hold for any decision model; Jev figures are used where a number is needed.

## Step 1. Fit check

A decision model fits when **all** of these hold:
- The possible answers are known in advance (a category, a level on a scale, yes/no).
- The decision repeats often (hundreds to millions of times), so cost and speed compound.
- The chosen model can read the evidence. Text and JSON work everywhere. Images, audio, video and PDF depend on the model; see the `decision-model-selector` skill.
- A wrong answer can be caught: by a threshold, a review step, or a hard rule in code.

It is the wrong tool, or only part of the answer, when:
- The output must be written text, code, a summary or an explanation. Use an LLM for that, and use the decision model to decide *which* items need it.
- The task needs multi-step reasoning or planning.
- It needs counting, arithmetic or date comparison. Do that in code.
- It depends on broad specialist knowledge or very fine distinctions. Decision models trail large LLMs there; test before committing.
- A column you already hold answers it. In one field test a rule on existing data beat every model on a 7-way question.

State the verdict as **Strong fit / Partial fit (decision model for X, LLM or code for Y) / Not a fit**, with one line of reasoning. If it's not a fit, stop and say what to use instead.

## Step 2. Map the decision tree

Before writing any question, write down what the system **does** after the decision: every branch, queue, flag, block or escalation. Then list every judgment needed to choose between those actions. Each judgment becomes one question.

Sort every input to the decision into **facts** (code reads them from data), **judgments** (one question each) and **gates** (code combines the two). Do not put business rules into option descriptions. Split compound judgments into independent questions and combine them in code.

Push everything mechanical into code: counting, maths, date ordering, lookups, regex candidate-finding, filtering irrelevant text.

Then fix the two choices the rest depends on: the model (`decision-model-selector` skill, unless one is pinned) and the workflow shape (`decision-pattern-selector` skill).

## Step 3. Choose the question type from the action

| Your code will… | Type | Shape |
|---|---|---|
| send it somewhere (queue, label, handler) | **Choice** | one option from up to 255, each with a description |
| sort, rank or threshold a degree | **Score** | 2–10 ordered levels, described in words |
| gate on it (block, flag, escalate) | **Noul** | probability a single statement is true (`predicate` on OpenAI) |
| apply several labels at once | **One Noul per label** | not a Choice, which picks exactly one |

If you catch yourself writing a Choice with options like low/medium/high, use a Score. If you cannot say what the code does with an answer, the question is too big or unnecessary.

## Step 4. Write the questions

See [question design](question-design.md) and the [worked scenario](worked-scenario.md). The essentials:
- Put the **full question in `instructions`**. The question ID is never sent to the model.
- Choice: mutually exclusive options, each saying what it covers and what it does not. Only list options your code treats differently. For inputs that may fit none, add a companion Noul ("does any of these fit?") instead of an `other` option.
- Score: 3–5 levels is usually enough; word each level so two people would agree.
- Noul: one claim per question, phrased positively; use the criteria to settle edge cases. Never make "true" mean "no".
- Write literally. The model answers the question as written, not the one you meant.

## Step 5. Plan request stages

Skip the call when an exact rule already settles the action. Otherwise put every question about the same input in one request, including ones that matter for only some inputs; extra questions cost a few tokens and almost no time. Make a second request only when it needs evidence, state or options that the first answer determines (a shortlist, fetched documents, the next taxonomy level), and measure the extra latency and cost. On plain D3 sizes each question is its own pass, so keep batches small or screen with one Noul first.

Allowlist only approved fields and values needed by the questions. Measure input usage and exclude raw documents and unrelated metadata.

## Step 6. Routing rules

Tune each action's thresholds on development data. Freeze them before evaluating once on a separate held-out set:
- **High confidence:** only an already-authorized, reversible action whose host checks pass can run automatically.
- **Uncertain, mixed or no match:** keep the incumbent path, clarify or route to a named reviewer.
- **Timeout, invalid answer or unavailable evidence:** use the declared fallback; record separately from model abstention.

Threshold probabilities, because `confidence` is computed differently by each provider:
- **Noul:** the probability. Starting bands: 0.7 and above yes, 0.3 and below no, the middle to review. Lower the bar for risks that are costly to miss.
- **Choice:** the chosen option's probability, one bar per action. Below about 0.67 a calibrated pick is wrong one time in three. Require the companion Noul to pass first.
- **Score:** the summed probability of the levels on one side of the boundary. Check `confidence` to spot split answers. Do not read exact quantities off the score.

A threshold chooses a path; it does not authorise the effect. Never use the model to grant permissions, bypass hard controls or authorize consequential effects. For agent steps, check a real postcondition and recover the original operation before retrying. Log the exit, the rule that fired, the probabilities, and the question and model versions.

## Step 7. Cost

Decision models bill input tokens only: the state once per request, plus every question and option. Rates per million tokens in December 2026: Jev $0.042 (US-only endpoint 1.1×), Gemini Decision 2 $0.10, OpenAI Decisions $0.10 or $0.01 for cached shared input, D3 your own GPU time. Estimate per request:

- state ≈ words × 1.33 tokens
- each question ≈ 20 tokens + 12 per option (Score levels count as options; Noul ≈ 2)
- cost per request = tokens × rate / 1,000,000 (examples below use Jev's $0.042)

Example: 250 words + 4 questions × 5 options → 333 + 4 × 80 = 653 tokens → 2.7¢ per 1,000 → $2.74 per month at 100,000 items. If the user has real requests, use `usage.input_tokens` instead of the estimate.

For each stage, count its full state (including repeated fields) and questions. Multiply its average request cost by calls per incoming item, then sum across stages. Include bypassed items in the denominator. For example, if 40% reach stage one and half of those reach stage two, budget 0.4 × first cost + 0.2 × second cost per item. State assumptions and show totals per 1,000 items, month and year.

Treat these prices as illustrative. Verify current pricing and measure usage before claiming savings. Trimming the state usually saves more than removing questions.

## Step 8. Test plan

1. Freeze a labelled set covering normal, rare, mixed and negative cases. Split development thresholds from held-out evaluation. Pin model, taxonomy and evidence versions.
2. Compare rules, incumbent and candidate on the same cases. Report per-route precision/recall, error among accepted calls, coverage, abstention, provider failure, end-to-end p50/p95 and cost per correct decision. Report denominators; do not claim readiness from tiny confident subsets.
3. Replay identical inputs and, on Jev, reorder options; items that flip sit too close to a bar. Manually reconcile disagreements and exercise the fallback, denied claims, retries and invalid responses. Add relevant languages, missing or contradictory evidence, and injected instructions.
4. Shadow only with authorization. Keep the incumbent in control until reviewed gates and a rollback path exist; re-evaluate after any model, version, wording or taxonomy change. Thresholds never carry over.

## Output format

Give the user this spec (adapt the headings, keep the content):

```markdown
# Decision spec: <use case>

**Fit:** Strong | Partial | Not a fit: <one line>
**Model:** <pinned ID and endpoint, and why> **Pattern:** <name>
**Model judges:** … **Code decides:** … **LLM / person does:** …

## State
<exactly which fields are sent, and how they're trimmed>

## Questions by stage
<when each stage runs, its JSON request or SDK call, and when to skip it>

## Routing
| Condition (probability and facts) | Action | Reason code logged |
|---|---|---|

## Cost
<tokens per request and calls per incoming item by stage, expected cost per 1,000 items, month and year>

## Test plan
<development and held-out sample sizes, threshold selection on development data, held-out metrics>

## Risks
<which weak spots apply and how the design handles them>
```

When the user requests implementation, provide code in their language and style. Keep offline tests separate from any paid or real-data API run. Read the API key from the environment (`TYPESAFE_API_KEY`, `GEMINI_API_KEY`, `OPENAI_API_KEY`); never hard-code it.

Figures in this skill come from vendor documentation and independent public tests read in December 2026. Check the provider's current docs before shipping.
