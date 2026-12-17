# Choose the decision pattern

Start with code if the decision is exact. Use a decision model only where a repeatable, bounded semantic judgment changes what happens next. Use generation or investigation if the answer needs new text or new evidence.

| Use this when | Pattern and example | Don't use it when |
| --- | --- | --- |
| A short fixed label list selects a next path | **Selective route.** Skip known lookups; Choice picks a specialist or none. If the list is a deep taxonomy, retain a few parent paths or return a parent label. | Most inputs are simple and an extra blocking call costs more than it saves. Compare rules + incumbent, all-turn and gated variants. |
| A system already has a candidate set | **Shortlist and rank.** Choose an existing follow-up, UI card, record or eligible skill; allow none. For a long catalog, retrieve first and inspect the top few. | The right option may be missing, or the user needs original content. Measure shortlist recall, end-to-end latency and the useful result rate. |
| Existing sources must support a proposed answer | **Verify and escalate.** Check exact rules in code; use narrow semantic checks on proposed fields or claims and ask a stronger reasoner only where necessary. | The source cannot be read, a parser can do it exactly, or a stable labeler costs less. No evidence means unknown; it is not a verdict. |
| An agent claims an action is complete | **Receipt before verdict.** Confirm the stored report reopens or the requested operation has a matching success receipt; judge only residual ambiguity. | The judge would see the model's prose but not outcomes. Failed/no receipt means never accept as complete. Recover the original ID before retrying. |
| One item has several independent risk or quality questions | **Screen then investigate.** Ask a few bounded questions on the same sanitized state, then apply hard rules and send uncertain items to review. | The model would replace permission, safety or high-impact policy. Keep the final decision in the host, not in a confidence threshold. |
| Many records need the same semantic predicate | **Filter then score.** Apply exact SQL/permission filters first, then score an allowed shortlist. Persist score, criterion and evidence version. | Every query would scan the whole corpus, exact filters work, or data may not be sent to the provider. |

Treat **no applicable answer**, **uncertain decision**, **unavailable evidence** and **provider failure** as distinct outcomes. Host code validates response fields, permissions and allowed effects. A confident result alone must not authorize tool execution, sending, payment, access, publication or safety exceptions.

For a complete design, include the smallest permitted state, explicit questions/options, deterministic action/fallback, incumbent baseline, held-out errors and coverage per route, end-to-end latency and cost, and one negative test. Use a pinned model and a versioned taxonomy for comparisons. The repository README links to optional evidence and synthetic cases; the installed skill works without them.
