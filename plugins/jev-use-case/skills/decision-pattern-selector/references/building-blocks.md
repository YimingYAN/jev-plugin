# Building blocks behind the six patterns

The six patterns in the selector describe whole workflows. Each is assembled from seven smaller moves that TypeSafe documents as [patterns](https://docs.typesafe.ai/patterns) and that work on any decision model. Read 25 December 2026.

## The seven moves

| Move | What you do | Use it when | Skip it when |
| --- | --- | --- | --- |
| Speculative fan-out | Ask every question the code might need in one request, including ones that matter for only some inputs. Code ignores the rest. | The questions share one input. TypeSafe measured 13 questions in one call as 12.2× cheaper and 11.8× faster than 13 calls. | A later question needs data you can only fetch after the first answer. Or the model is a plain D3 size, which runs one pass per question. |
| Screen with a Noul first | One cheap yes/no decides whether the expensive step runs. | The later step needs a bigger state, a slower model or a person. | The later questions could run on the same state. Then fan out instead. |
| Companion Noul | Next to a Choice, ask "does any option fit?". Act on the Choice only when the Noul says yes. | The option list may not cover every input. A Choice always picks something. Also: one Noul per label for multi-label, and "is the target present?" beside every Box. | The list is truly exhaustive. On Gemini an explicit `other` option is the documented alternative. |
| Route by probability | Compare `probabilities[choice]` with a threshold per action. | Different options carry different risk: a wrong queue costs less than a wrong refund. | You only have one cheap action. A threshold chooses a workflow; it does not authorise the effect. |
| Route by confidence | For a Score, check that the answer is concentrated before trusting the level. For a boundary, sum the level probabilities on one side. | A split answer (half on level 0, half on level 4) must not read as level 2. | The scale has two levels. Use a Noul. |
| Composite scoring | Several narrow Scores, each normalised as `score / (levels − 1)`, weighted and summed in code. | One "overall quality" question hides the trade-offs. Weights should change without rewriting questions. | A hard constraint exists. Check it separately; an average must not hide a failure. |
| Collapse duplicates | Exact and normalised matches in code first, then a pairwise Noul "do these two mean the same thing?". | Near-duplicate labels, entities or tickets. | The set is large and unblocked: 10 items are 45 pairs. Block by key first; keep to about 25 short items per request. |

## How each pattern uses them

| Pattern | Typical assembly |
| --- | --- |
| Selective route | Code rules skip known cases → one request: Choice for the path + companion Noul + any gating Nouls (fan-out) → route by probability, per path. For a deep taxonomy, one Choice per level and keep a few branches when the top two are close. |
| Shortlist and rank | Retrieval or code builds the candidates → one Noul or Score per candidate in a single request → sort by probability → optional second request with fuller evidence for the top few → companion "does any candidate fit?" so "none" is possible. |
| Verify and escalate | Exact checks in code → narrow Nouls per claim or field ("does `source` state this value?") → middle band or disagreement escalates to a stronger model or a person. Evidence missing is `unavailable`, never a low probability. |
| Receipt before verdict | Code looks up the receipt or re-reads the stored object → only residual ambiguity goes to a Noul. No model call can turn a missing receipt into success. |
| Screen then investigate | Fan-out of independent Nouls on one sanitised state → code applies hard rules first, then per-signal thresholds → uncertain items go to review. This is the guardrail shape. |
| Filter then score | SQL and permission filters → Score or Noul per remaining row → persist the value with question version, model version and date → composite scoring if several criteria rank the rows. |

## Cautions by model

- **Jev**: leans to the first Choice option, so reorder and compare during testing. Probabilities can move slightly between identical calls, so keep thresholds away from knife edges and test repeat stability for gates.
- **Gemini Decision 2**: option keys are sorted before evaluation, so order tests tell you nothing. Neighbouring questions can shift a value slightly; calibrate with the batch you will ship.
- **Plain D3 sizes**: fan-out multiplies latency. Prefer a Noul screen and a small batch, or use `d3-turbo` or `d3-ultra`.
- **OpenAI Decisions**: any answer can come back as a refusal. Treat it as `unavailable`, not as "no".
- **All**: questions in one request cannot see each other's answers. If the second judgment needs the first answer to build its state or options, that is a second request. Otherwise it belongs in the first.
