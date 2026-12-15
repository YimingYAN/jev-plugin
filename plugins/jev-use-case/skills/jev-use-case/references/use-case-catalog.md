# Small example catalog

Choose the nearest example only after reading [when to use each pattern](pattern-selector.md). These are sketches, not validated deployments or thresholds. Use the labels as starting points and test them on the intended data. C = Choice, S = Score, N = Noul.

| Example | Model question and host rule |
| --- | --- |
| Lead triage | S fit, N intent, C queue. Rank for review, not automatic outreach. |
| Inbox triage | C reply/update/promotion/unknown, S urgency. Route to a queue or draft; do not send, delete or forward based on a label. |
| Support routing | C issue family, N repro steps, N refund request. Give engineering usable bugs; don't issue refunds. |
| LLM guardrail | One N per hazard. Escalate to an independent control; missing model signal never grants permission. |
| RAG filtering | N relevance and N evidence of claim. Confirm access first; keep conflicting passages visible to the writer. |
| Research/news | S relevance against a stated topic and C result kind. Deduplicate stable IDs in code. |
| Search intent | C intent buckets with mixed/unknown. Skip exact known patterns, inspect errors on rare routes. |
| Citation check | C supported/contradicted/not shown/ambiguous on one claim and full passage. Exact quote and evidence availability remain code checks. |
| Search reranking | S relevance or C best from a fixed shortlist plus none. Compare with a conventional reranker; judge shortlist recall separately. |
| Moderation | Independent N signals for a single policy distinction. Human review for unresolved and material decisions; maintain an appeal path. |
| Creative analysis | C message angle and S rubric-defined hook. Don't turn subjective labels into claims of actual conversion lift. |
| Semantic product matching | S match across a shortlist; exact price/stock/domain constraints remain hard filters. |
| Record linking | S same/related/different and N field agreement. Flag likely duplicate; do not merge ambiguous identities automatically. |
| Deep document taxonomy | C branch with parent/unknown fallback and a bounded beam only when needed. Benchmark leaf and ancestor accuracy separately. |
| Pre-parsed extraction | Code finds candidate spans; C selects a candidate ID or none. Validate the chosen value and exact format in code. |
| Agent or model routing | C known ability/tool surface/default. Check allowed options before scoring and actual tool receipts afterward; the suggestion never grants a capability. |

The repository's [research notes](https://github.com/YimingYAN/jev-plugin) lead to dated primary sources and fuller examples. Do not copy historic vendor costs, quality levels or measurements into a new design without checking them.
