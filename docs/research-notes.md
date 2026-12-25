# Decision-model field research

Reviewed 15 December 2026. These are **implementation leads**, not compatibility claims or measured performance for this plugin.

| ID | Pattern | Good fit | Avoid or compare | Evidence and promotion |
| --- | --- | --- | --- | --- |
| N1 | Verify-and-escalate extraction | A small model proposes fields, the parser checks exact rules, and ambiguous source support determines which records need a stronger extractor. | Fixed form layouts or exact date/amount checks: a parser or constraint solver may be enough. Never mark a missing source as just low confidence. | [TypeSafe extraction cascade](https://docs.typesafe.ai/cookbooks/sde_cascade), vendor cookbook. Adopt as a recipe; test unsupported fields and false accepts, not just schema success. |
| N3 | Shortlist, then inspect the top few | Large allowed catalogs of skills or helpers; only expensive detail for the shortlist. Include none. | If selection changes permissions or runs side effects, the host owns that decision. If the correct option never makes the shortlist, the second stage cannot repair recall. | [TypeSafe skill suggestion](https://docs.typesafe.ai/cookbooks/skill_suggestion), vendor benchmark on Hermes catalog. Adopt as a variant of retrieval/ranking, not a new skill. |
| N2 | Hierarchical choice with a bounded beam | A deep taxonomy makes a flat Choice unwieldy; several plausible parent branches are worth checking. | Use a flat choice for small sets, exact mapping where possible, and never treat a path score as a calibrated leaf probability. | [TypeSafe hierarchical classification](https://docs.typesafe.ai/cookbooks/hierarchical_classification), vendor cookbook. Compare flat, greedy, beam and parent/unknown fallbacks on leaf and ancestor metrics and cost. |
| Variant | Composite score with explicit weights | Several independent soft criteria must be inspectable, versioned and combined consistently. | A weighted average must not hide failures on hard constraints. Audit sensitivity to weights and reasons for disagreement before using as policy. | [TypeSafe composite scoring](https://docs.typesafe.ai/patterns/composite-scoring), design documentation. Keep as an option inside ranking, not a standalone recipe. |
| Variant | SQL batch enrichment | Rows have a known label set but the data is free text. Filter in SQL first, score authorized rows, and persist labels with version and date. | A full-table semantic scan at every read, exact predicates, or a mature cheap local classifier. Check transfer/retention, concurrency limits and row cardinality. | [MotherDuck integration and benchmark](https://motherduck.com/blog/motherduck-supports-jev/), provider-reported 100,000-row experiment; not generic parity or cost. Strengthens the Workday prototype's recipe without adding a second one. |
| Evaluation | Risk versus coverage | An explicit abstain band has a real fallback and known capacity. Show wrong decisions among auto-routed cases **and** share auto-routed, by route. | Avoid one confident headline or tuning on the test cases. Very few confident cases are not a release gate. | [Geifman and El-Yaniv, selective classification](https://arxiv.org/abs/1705.08500), method evidence, not a Jev benchmark. Adopt as evaluation practice. |

## Maintenance rule

Keep three installed skills: the `jev-use-case` hub and one selector each for model and pattern. Add a skill only when it answers a new question that neither selector covers, and give it a tree and a fixed hand-back block. Each `SKILL.md` is capped at 6 KiB, each reference at 10 KiB and the package at 88 KiB; `tools/check_catalog.py` enforces this. The pattern selector is capped at six reusable patterns. Link a new industry example to an existing pattern unless it changes the decision shape, host control or evaluation. Replace weaker examples instead of growing the selector. Keep lengthy findings, dated numbers and offline fixtures in repository-level docs/examples, which the marketplace package does not include. Avoid adding dependencies or a provider adapter just to document a pattern. The model selector covers Jev, Gemini Decision, D3 and OpenAI Decisions; add a provider only when a user asks for it and a vendor document plus one independent source exist. Date every figure and re-read the sources before each release.

Add a case only when an original source identifies the task and what the system does next. Record whether it is production measurement, shadow, offline benchmark, demo or proposal; note the denominator, baseline and what was not measured when available. Add a synthetic boundary case (wrong evidence, abstention, timeout, invalid answer, forbidden action or duplicate) before promoting it. Follow upstream docs for API, pricing and model changes; do not copy a threshold between questions or versions.

The maintainer reviews one concise batch of candidates at a time. Prefer no change over another list of links. Keep publishing, new permissions, model calls and catalog edits separate.

## Model landscape, December 2026

Read 22–25 December 2026 for the 0.3.0 skills. Vendor pages state what a model accepts and costs. Independent pages supply comparisons. Nothing here was measured by this project, and no model was called.

Vendor sources:

- TypeSafe: [changelog](https://docs.typesafe.ai/changelog), [models and aliases](https://docs.typesafe.ai/models), [Jev 1.16 announcement](https://typesafe.ai/blog/jev-1-16), [how to build](https://docs.typesafe.ai/concepts/how-to-build-with-system-one), [patterns](https://docs.typesafe.ai/patterns), [confidence](https://docs.typesafe.ai/confidence), [model jaggedness](https://docs.typesafe.ai/model-jaggedness), [primitives](https://docs.typesafe.ai/primitives), [use-case map](https://docs.typesafe.ai/concepts/use-case-map), [question tuning cookbook](https://docs.typesafe.ai/cookbooks/question_tuning), [errors](https://docs.typesafe.ai/api/errors), [regional endpoints](https://docs.typesafe.ai/api/regional-endpoints).
- Google: [Decisions API guide](https://aistudio.google.com/docs/decisions-api) and the [Gemini Decision 2 model page](https://aistudio.google.com/docs/models/gemini-decision-2).
- vLLM Semantic Router: Hugging Face model cards for [`d3`](https://huggingface.co/vllm-sr/d3), [`d3-turbo`](https://huggingface.co/vllm-sr/d3-turbo), [`d3-ultra`](https://huggingface.co/vllm-sr/d3-ultra) and [`d3.1-nano`](https://huggingface.co/vllm-sr/d3.1-nano).
- OpenAI: [Decisions guide](https://developers.openai.com/api/docs/guides/decisions).

Independent sources:

- [systemonemodels.org](https://systemonemodels.org): Jev against Gemini Decision 2, the OpenAI Decisions summary and the December ranking. Source of the AA Decision Index v2.1, JevBench v1.8.52 and Jev Decision Index 0.4.1 figures.
- [nicklafferty.com](https://nicklafferty.com/blog/jev-vs-gemini-vs-openai-decision-models/), updated 19 December 2026: 29,460 requests over one person's CRM with hand labels. Source of the vague-versus-clear question result, the Jev 1.14 against 1.16 run, repeat-call flips and the rules-beat-models result.
- [latent.space](https://latent.space/p/decision-models-security/), 10 December 2026: tool-call hijack guard test on Gemini Decision 1, Jev 1.14 and Clef.

Not verified:

- D3 scores are self-reported on its model cards and use an older index version than the Jev 1.16 rows. No independent board that was read lists D3.
- No independent test of Jev 1.16 on injection resistance or repeat stability was found. The security figures describe Jev 1.14 and Gemini Decision 1.
- OpenAI's context limit, option and level limits and `confidence` formula were not found in the guide that was read.
- D3 Noul criteria key names and Score `confidence` semantics were not confirmed from the cards.
- Gateways (OpenRouter, LiteLLM) were not tested.
- MOBIUS 1.0, Perplexity Decider, Cloudflare Clef and Microsoft-Decision are outside the selector's scope.
- Accuracy figures in earlier versions of the skill came from jevhub.io summaries of Jev 1.13 and 1.14 tests and were removed where they could not be re-read.
