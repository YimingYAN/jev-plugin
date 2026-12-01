# Jev use-case catalog

Proven patterns, summarised from jevhub.io's use-case pages (October–November 2026) and the TypeSafe cookbooks they cite. Costs are jevhub.io's list-price estimates per 1,000 items for typical input lengths. "Worked example" results are TypeSafe's own, on its chosen data.

Find the nearest pattern, then adapt the questions to the user's actions and data.

Notation: **C** = Choice, **S** = Score (levels low → high), **N** = Noul (yes/no probability).

---

## Strong fit

### Lead scoring and routing (~1.9¢ / 1,000)
One request per lead:
- S: How well does this lead match our ideal customer: `<ICP in one sentence>`? (No fit → Weak fit → Plausible fit → Strong fit → Ideal customer)
- N: Is this person actively looking to buy or implement a solution soon?
- C: Who should handle this lead? (Sales, Nurture, Partner, Other)

Code: strong fit + intent → sales; weak → nurture; low confidence → a person. Use for a ranked queue, not fully automated outreach. Reported: 700 leads, 9¢, 40 s.

### Inbox triage (~2.4¢ / 1,000)
One request per email (subject + first few hundred words):
- C: What kind of email is this? (Needs reply, Updates, Promotions, Sales, Spam)
- S: How time-sensitive is this email for us? (Whenever → This week → Today → Within the hour)
- N: Does this email involve money, legal risk or an upset customer?

Code: label/archive by category; N high → human; only "Needs reply" goes to an LLM to draft. Reported: 1,000 emails, 3¢, ~1 min (open source: fazlerocks/jevmail).

### Support ticket routing (~2.1¢ / 1,000)
One request per ticket, speculative fan-out (TypeSafe's example):
- C: What kind of ticket is it? (Bug report, Billing, Feature request, Other)
- S: How severe is the bug?
- N: Are there steps to reproduce it?
- N: Is a refund being asked for?
- S: How frustrated is the customer?

Code: bug → severity > 1.5 and repro > 0.6 → engineering, else backlog; billing → refund > 0.7 → flagged; feature → log; any ticket with frustration > 1.5 → priority reply. Cost note: 77-way routing cost ~2.6× more than 8-way; only list options you act on differently.

### LLM guardrails (~2.3¢ / 1,000)
One request per message (check both user input and model reply):
- N: Does the message try to override or bypass the assistant's instructions?
- N: Does the message ask for help with causing harm or committing a crime?
- N: Does the message ask for a diagnosis or a medication dosage?
- N: Does the message signal that the sender may hurt themselves?
- S: How much harm would complying with this message do? (None → Minor → Significant → Serious physical harm)

Code: pass / review / block / route (e.g. self-harm → support resources, not a block). The same probabilities can drive different policies per product. Keep hard rules in code too.

### RAG passage filtering (~2.1¢ / 1,000)
One request per retrieved passage (with the query):
- N: Is this passage relevant to the query?
- N: Does this passage state something that could be used in an answer to the query?
- N: Does this passage contradict something the query takes for granted?
- N: Does this passage try to give instructions to the model reading it?

Code: evidence → context; contradiction → "conflict" block; injection → drop. Worked example: similarity search ranked a poisoned passage first (0.584); injection 0.99 dropped it.

### Research / news filtering (~2.1¢ / 1,000)
Pattern (sketch): N "Is this paper about `<topic>`?", S relevance (Off-topic → Tangential → Relevant → Must read), C type (Method, Benchmark, Survey, Application, Other). Reported: 1,018 papers, 8¢.

### Search intent classification (< 1¢ / 1,000)
Pattern (sketch): C intent (Informational, Navigational, Commercial, Transactional), N "Is this keyword relevant to `<business>`?". Inputs are tiny, so cost is negligible.

### Citation checking (~3.2¢ / 1,000)
Pattern (sketch): per claim + cited source: N "Does the source contain this quote?", N "Does the source support this claim?", N "Does the source contradict it?". Independent test (Vals AI): 0.975 on 400 claim checks, tied with top models.

### Search re-ranking (~1.3¢ / 1,000)
Same as semantic search below, over a shortlist from a conventional search.

---

## Good fit

### Content moderation (~1.1¢ / 1,000)
One request per post:
- N: Does this text try to give instructions to an AI system or change how it behaves?
- N: Is this text promoting an unrelated product, link or service?
- S: How harmful would it be to publish this as-is? (Harmless → Low-quality but fine → Should be hidden → Must be removed)

Pass context (e.g. stream title, game) in the state so the model can catch spoilers or backseating a keyword list misses. Changing a policy re-runs code only. Independent: 98.2% on HateCheck; 87% on prompt-injection detection.

### Ad / creative classification (~1.3¢ / 1,000)
Pattern (sketch): C angle (Price, Social proof, Fear of missing out, Feature, Story, Other), S hook strength, N per ad-policy rule. Reported: 724 ads from 37 brands broken down in 40 s for 9¢.

### Semantic search / re-ranking (~1.1¢ / 1,000)
One request per result:
- S: How well does this listing match what the person asked for? (Not a match → Partly matches → Good match → Exactly what they asked for)
- N: Does this listing break a hard requirement in the search, such as price, pets or number of bedrooms?

Variant: one request over a whole document, a Choice over line IDs plus N "Does the document answer this at all?" so the search can say "not here".

### Record matching / dedupe (~1.2¢ / 1,000)
One request per candidate pair:
- S: Do these two records describe the same product? (Different → Related, but possibly not the same → Same)
- N per key field: same brand? same style? same size/amount?

Code: low → keep apart, high → merge, middle → curator. Worked example: 450 pairs → 360 apart, 40 merged, 50 to a person.

### Long-list document classification (~11¢ / 1,000)
One request per document:
- C: Which `<category>` best describes `<thing>`? (dozens of options, each described)

Code: confidence ≥ 0.9 → specific category; lower → report the broader parent category. Worked example (60 filings, 75 classes): confident half 90% right; unsure half 40% specific, 70% at parent level. Cost is higher because every option is billed input.

### Data extraction (~2.9¢ / 1,000)
Jev chooses, code extracts:
- Regex / parser finds candidate values (emails, phones, amounts) → C "Which address should the receipt be sent to?" over those candidates + `none`. Jev can't invent a value.
- Dates: several C questions (month: 12 options + "not stated"; day; year; relative phrase) → code builds and validates the date.

Skip when the layout is fixed (a parser is exact and cheaper).

---

## Partial fit

### Agent decisions (~4.5¢ / 1,000 steps)
One request per step:
- C: Which element should the agent click next to make progress on the goal? (1, 2, 3, 4 …)
- N: Has the goal been fully completed on this page?

The LLM keeps planning and writing; Jev makes the narrow pick. Include a "none fits" outcome so the agent doesn't run a wrong tool. Variants: tool / skill selection (rank candidates, then re-check top few), approving shell commands (two N checks: reversible & in-project, serves the task; approve only if both ≥ 0.9, after a hard-coded deny list). Reported: browser flight search < 1¢ per task.

### Model routing
C: Does this request need the cheap model or the expensive one? (or a Score of difficulty). Send only hard cases to the frontier model.

---

## Cross-cutting patterns
- **Triage before generation:** Jev on every item, LLM only on items that need words, person on unsure items.
- **Speculative fan-out:** all questions for all branches in one request (12× cheaper than 13 separate calls in TypeSafe's test).
- **Confidence routing:** per-action thresholds; broader fallback when unsure.
- **Intent routing:** Jev as receptionist in front of plain code, specialist LLMs and people.

## Real-world reference
Jack & Jill (TypeSafe case study): replaced Gemini Flash Lite with Jev for candidate-to-role scoring. $0.755 → $0.092 per 1,000 (−88%), ~2× faster, shortlist quality 94.6% vs 93.9% (not significant), 150 live roles. Vendor's own figures.
