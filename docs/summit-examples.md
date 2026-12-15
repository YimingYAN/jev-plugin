# Jev in practice: AI Engineer CODE 2026

Use this as a field catalog, not a leaderboard. The numbers are speaker-reported, not plug-in acceptance results. The questions below are adaptations, not exact speaker prompts. Start from a hard rule where one works, a bounded choice for semantic ambiguity, and an investigator or writer when new evidence or text is needed. Timestamp ranges are on the [Day 1 recording](https://www.youtube.com/watch?v=ZZ19zhYnDKY); the reading editions embed the individual talks.

## Glean: five bounded tasks

[Glean talk, 5:34:33–5:50:08](https://ai.engineer/code/2026/talks/chinmay-goyal). [Standalone recording](https://www.youtube.com/watch?v=K5_ST-kMrvY).

### Query intent (G1)

- **State/question:** The user query and only context needed to resolve references. Choice: “What is the main job this query asks for?” Give every label an inclusion/exclusion rule plus unknown or mixed.
- **Host:** Freeze the label version; distinguish unknown from a provider error. Label changed boundaries before reuse. Compare rules, the incumbent model and a stable fine-tuned classifier when worthwhile.
- **Evidence:** On 6,318 records, agreement with production model labels was 66.8% for zero-shot Jev, 74.5% for tuned Laya and 35.9% for base Laya. This measures agreement, not human-grounded accuracy. The ratio of the first two results is about 90%, not 90% accuracy.

### Selective expert routing (G2)

- **State/question:** A short, sanitized request plus current intent; Choice selects a specialist or no transfer. Distinguish “there is no right specialist” from “cannot tell yet.”
- **Host:** Skip the router for explicit or deterministic requests, and keep the default on no transfer, timeout, low confidence or contradictory results. Use authenticated metadata for the tool allowlist, approvals and spending. On replay, reuse the accepted route/job receipt; do not dispatch twice.
- **Evidence:** On 751 examples, precision by expert was 70→87%, 47→87% and 13→86%; no-expert precision was 96→98%. Expert 2 recall rose 38.1→61.9%. The 8.1× median applies only to expert-routed calls. The additional blocking call mattered for 669/751 no-expert examples; the third expert had six examples. Measure both traffic-weighted end-to-end latency and per-route errors. Glean hand-adjudicated 59 router disagreements.

### Follow-up suggestion selection (G3)

- **State/question:** User request, delivered answer and a short candidate list built upstream. Choice picks a candidate ID or none. Generate candidates outside Jev; don't ask it to invent a follow-up.
- **Host:** Drop stale or incompatible options, after-answer and off the reply's critical path. An empty list, abstention or timeout displays nothing. Validate ID and revision before rendering.
- **Evidence:** Ranker p50 fell 4.67→0.67 s and p95 6.92→3.35 s; whole-engine p50 fell 6.66→3.79 s. Suggestion timeouts fell 10.2→0.8%; observed invalid selections went 10→0. Coverage rose 83→91%, not proof of usefulness. Live experiment ramped 10%→50% of internal chat; published thresholds are not defaults.

### Citation support (G4)

- **State/question:** One claim and the authorized, complete cited passage. Choice: supported, contradicted, not shown, or ambiguous. Keep exact quote matching, IDs, versions and arithmetic in code. Missing evidence is a separate data failure, not a negative judgement.
- **Host:** Compare against blinded human labels per claim. Keep the answer displayed, stored and used by the next turn consistent. A delivery pass is not a grounding pass.
- **Evidence:** One 28-paragraph response over three repetitions: Jev changed 1/28 verdicts, the no-reasoning judge 7/28, the higher-reasoning judge 5/28. Jev was 6.6 s / $0.014, vs 81.3–85.5 s / $0.030–0.047 for the no-reasoning judge. Repeatability, not accuracy.

### First-stage screening (G5)

- **State/question:** One input or proposed output with the least necessary context. Independent Noul questions ask about specific review signals. Don't combine a policy, a consequence and an intent into one question.
- **Host:** Apply hard policy and permission checks independently. A signal can escalate to a stronger checker; no signal does not grant access. Keep controls in place if the classifier is unavailable.
- **Evidence:** Speaker reported first-stage recall improving from 31.5% to 90.2%. The stronger final checker remained. This is not overall safety, release approval or accuracy.

## ZoomInfo: verify the tool outcome (Z1)

[ZoomInfo talk, 6:11:43–6:22:59](https://ai.engineer/code/2026/talks/brian-kennedy).

- **State/question:** Requested operation, actual tool permissions and observations, and the agent's report. Adapt the bounded output as accept, redo or stop; add narrow checks for evidence of the requested operation. The talk does not provide enough detail to reproduce all seven original checks.
- **Host:** A deterministic failed action or absent receipt vetoes acceptance. An uncertain result or lost response calls for looking up the original operation before retrying. Retry only idempotent, authorized actions within budget. Never trust “scheduled,” “sent,” or “saved” without the corresponding receipt. Do not confuse a saved email draft with a sent email.
- **Evidence:** The illustrative agent claimed it had scheduled mail although the CRM step failed and it lacked an email tool. In roughly 37,000 shadow verdicts, Jev caught 623/728 explicit tool failures vs the incumbent's 294/728. The 500-step adjudicated set was separate. Only the incumbent controlled live decisions.

## UiPath: put investigation behind an evidence test

[UiPath talk, 5:52:15–6:07:31](https://ai.engineer/code/2026/talks/uipath). Demos and speaker comparisons, not outcome studies.

### Incident escalation (U1)

- **State/question:** Screen candidate records independently for one defined signal. For the main case, separately ask whether the evidence supports resolving it now.
- **Host:** Bound the parallel screen. Missing evidence goes to authorized research or review. A human retains consequential action authority; the classifier cannot freeze an account.
- **Evidence:** Four of 60 records flagged in the demo. The main case required further investigation. The presenters reported 50× faster and 7.1× lower cost in their comparison, not real fraud prevention.

### Grouped reranking (U2)

- **State/question:** Query and small groups from a fixed hybrid shortlist. Choice picks the best supporting item or none; parallelize independent groups.
- **Host:** Cap fan-out, retries and depth. Benchmark a conventional reranker on the same pool, vary group and option order, test ties and relevant losers, and measure recall@k/NDCG plus total deadline/cost.
- **Evidence:** Reported about 15× faster in the experiment, not a general improvement over every baseline.

### Mailbox taxonomy design (U3)

- **State/question:** During design, have an LLM propose a rough taxonomy, then classify a labelled sample with Jev. At runtime, submit subject and minimal permitted evidence with a versioned Choice set.
- **Host:** Inspect the confused, mixed and unknown buckets, merge or split labels and test on a holdout. Routing to a queue is separate from sending, deleting or forwarding mail.
- **Evidence:** Demo started from roughly 15 labels, refined after seeing the distribution. Not a verified live-volume claim.

## Workday: action cards and semantic predicates

[Workday talk, 6:24:42–6:36:46](https://ai.engineer/code/2026/talks/scott-roberts). Synthetic prototypes, not shipped.

### Action-card autocomplete (W1)

- **State/question:** Partial typed text only as needed; Choice picks a UI surface or none. The demo previews time off, pay slip, meeting and person lookup surfaces.
- **Host:** Debounce requests; discard stale replies; fill fields with deterministic, authorized domain logic. A preview is not submission. A partial request can change intent, and never unmasks sensitive data or sends an invite.
- **Evidence:** Speaker reported about 96% in a seven-card setup with chat fallback; not a generalized accuracy claim. Treat UI stability and relevant previews as distinct metrics.

### Semantic filter or order in SQL (W2)

- **State/question:** One row's permitted snippet and one explicit semantic criterion, such as evidence supporting a product attribute; filter using Noul or order with Score. The talk used a synthetic resume example; a semantic filter is not an employment decision.
- **Host:** Apply access controls and exact constraints first, cap candidate count, use parameterized fixed SQL, and batch/cache only under appropriate permission and freshness rules. Keep the original rows and scores inspectable.
- **Evidence:** DuckDB prototype processed 117 synthetic records in about 2.3 seconds; test cardinality, repeat runs, and cost locally. The fish-as-pet illustration (bowl vs meal) shows why the evidence context matters, not a database benchmark.

## TypeSafe keynote: experiment menu, not measured cases

[TypeSafe talk, 5:06:58–5:29:53](https://ai.engineer/code/2026/talks/diogo-almeida). Adapt the proposed directions as bounded experiments:

| ID | Direction | Safe experiment |
| --- | --- | --- |
| T1 | Semantic predicate / input plausibility | Separate parser-verified syntax from whether a message appears to express the requested intent. |
| T2 | Agent memory, shared state and specialist delegation | Rank authorized candidate memories or specialists; code owns state, freshness, scoping and delegation budgets. |
| T3 | Intent versus letter of a policy | Compare policy rationale and labelled examples in a human review queue; do not infer approval. |
| T4 | Real-time defensive screening of proposed actions | Review sanitized logged actions alongside hard permissions. Alert only; do not use model confidence to expand access. |
| T5 | Semantic typing or linting | Suggest a code-review comment about a narrowly worded invariant. Exact tests and types remain authoritative. |
| T6 | Adaptive UI and voice intent | Select a preview from a typed UI catalog or route an already-transcribed utterance; no implied audio API. Evaluate cancellations and changed intent. |
| T7 | Inbound quality triage | Flag likely duplicate, unsupported or low-value items for review rather than deleting or suppressing automatically. |

The software-engineering lesson is to decompose work into explicit state, narrow decisions and verifiable steps. The keynote's analogies and playful UI examples are not Jev deployments.

## Adjacent references, not Jev results

- [Cloudflare, 0:40:09–0:59:44](https://ai.engineer/code/2026/talks/michelle-chen): used Clef and Claric in its CI demo. The architecture is reusable: narrow the tool set, extract a small typed record, then let the writer explain. Do not attribute the demo or timings to Jev.
- [Duolingo, 4:42:54–4:55:30](https://ai.engineer/code/2026/talks/online-duolingo-tests): classifier-assisted test-PR triage was a future idea, not part of the measured test-writing gains.
- [ArtCraft, Day 2](https://ai.engineer/code/2026/talks/brandon-thomas): passing name-check only; no described workflow or result.

## Promote a recipe only after a test

1. Replay the incumbent and Jev against the **same** cases and permissions. Keep development thresholds separate from held-out evaluation. Report class-wise results, including low-volume and no-route classes.
2. Re-run identical cases and vary Choice order. Adjudicate disagreements using original evidence. Log timeout, abstention, unsupported evidence and actual error separately.
3. Arm a shadow run only with authorization; it advises but cannot change live actions. A later limited experiment needs a safe fallback, rollback and a named owner.
4. Track the full outcome: end-to-end p50/p95, cost per correct decision, review burden, wrong actions and coverage by route. Use the included [synthetic scenario set](../examples/decision-fixtures.jsonl) for boundary regressions, not to claim model accuracy.
