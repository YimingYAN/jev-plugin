# Scenarios and typical use cases

Find the nearest row, then confirm the shape with the `decision-pattern-selector` skill. These are sketches, not validated deployments. C = Choice, S = Score, N = Noul. "Fits?" means a companion Noul beside the Choice.

## Signs a workflow needs a decision model

- An LLM call whose whole output is a label, a number or yes/no.
- A keyword or regex rule that keeps growing exceptions.
- A human queue where most items take a second to judge.
- A filter in front of an expensive step: a reasoning model, a search, a person.
- A judgment that repeats thousands of times and has a safe fallback.

## Routing and triage

| Scenario | Questions | Code keeps |
| --- | --- | --- |
| Support or inbox triage | C queue + fits?, N asks for a person, N unrecognised charge, S urgency | Refund eligibility, security holds, sending. See the [worked scenario](worked-scenario.md) |
| Lead triage | S fit, N buying intent, C segment | Outreach; rank for review, not automatic contact |
| Search or chat intent | C intent + fits? | Exact patterns skip the model; rare routes get inspected |
| Agent, tool or model routing | C capability + fits?, N needs multi-step reasoning | The allowlist before, tool receipts after; a suggestion grants nothing |
| Function calling from plain language | C function, one C per enumerated argument | Calling it; arguments the request does not mention stay empty |
| Security alert triage | N unauthorised, N explained by a ticket or schedule, S evidence strength | Containment; explained alerts close, unclear ones queue |

## Guardrails and verification

| Scenario | Questions | Code keeps |
| --- | --- | --- |
| LLM input and output guardrail | One N per hazard (override attempt, harm, medical advice, self-harm), S severity | The block; a missing signal never grants permission |
| Tool-call safety gate | N the user asked for this call, N arguments match the request | The allowlist and irreversible-action rules; thresholds tuned on attack examples |
| RAG passage filter | Per passage: N relevant, N contains the answer, N contradicts the premise, N carries instructions | Access checks; contradicting passages stay visible, marked |
| Citation or claim check | C supported / contradicted / not stated, per claim and passage | Exact quote match; an unreadable source is `unavailable`, not a verdict |
| LLM answer check | N the paragraphs state every needed fact, N the answer declines, N the steps lead to the answer | Combining them into a risk score and the review bar |
| Cheap-model cascade | Per extracted field: N the value is wrong for this field | Escalating only the doubted fields to a stronger model |
| Finished agent run review | N irreversible actions were permitted, N the task was done, S user satisfaction | Paging, closing, filing issues |

## Search, ranking and matching

| Scenario | Questions | Code keeps |
| --- | --- | --- |
| Rerank a shortlist | N or S per candidate in one request; second pass on the top few with fuller text | Retrieval and shortlist recall, measured separately |
| Find the line that answers a query | N per line, N the document answers it at all | Ranking and the answered / partly / not answered label |
| Product or listing match | S match per candidate | Price, stock and region as hard filters |
| Record linking and dedup | C same / related / different, N per field agreement | Blocking by key; merges for clear matches only |
| Deep taxonomy (patents, products, filings) | One C per level, keep a few branches when the top two are close | The tree walk; parent label as fallback |
| Skill or helper suggestion | N a skill is needed, N per skill, then the top three again with full descriptions | At most one suggestion, or none below the bar |

## Extraction and enrichment

| Scenario | Questions | Code keeps |
| --- | --- | --- |
| Pre-parsed value extraction | Regex finds candidates; C picks the candidate ID + fits? | Copying the exact text and normalising the format |
| Date extraction | C day, C month, C year, each with "not stated" | Building, validating and comparing the date |
| SQL or batch enrichment | S or N per row after exact filters | Persisting the value with question and model version |
| Feature discovery for a classical model | Many N and S per record | Training; a question stays only if it lowers error |
| Composite rubric (pitch, resume, creative) | Several narrow S, one per criterion | Normalising, weighting, and hard constraints checked separately |

## Moderation

| Scenario | Questions | Code keeps |
| --- | --- | --- |
| Community or chat moderation | C message kind, one N per policy line (insult, spam, spoiler) | Hide, blur or highlight; people review material actions and appeals |
| Marketplace or ad review | N per prohibited category, S severity | Takedown and the audit record |

## Real-time and media

| Scenario | Questions | Code keeps |
| --- | --- | --- |
| Voice or smart-home command | C request kind, C area, C device, C action | Running the command; open questions go to an LLM |
| Order to cart | N per menu item, C per item option | Building the cart and prices |
| Live transcript coverage | S coverage per open note | Ticking a note once it passes its bar |
| Image or document checks | N present, Box where, C which | Use Gemini Decision 2 or D3 for production media; Jev images are opt-in and experimental |
| Audio, video or PDF evidence | N, C and S as above | Gemini Decision 2 reads these natively; D3 reads video; otherwise transcribe first |

TypeSafe's [use-case map](https://docs.typesafe.ai/concepts/use-case-map) links runnable cookbooks for most rows (read 25 December 2026). Do not copy vendor costs or accuracy figures into a design without checking them on your own data.
