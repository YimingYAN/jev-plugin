# Decision models compared

Read 22–25 December 2026. Vendor facts come from each vendor's docs; scores come from the sources named beside them. Treat every number as a lead to re-check, not a guarantee for your task.

## Facts

| | Jev 1.16 | Gemini Decision 2 | D3 (Decision 3.0) | OpenAI Decisions |
| --- | --- | --- | --- | --- |
| Maker, licence | TypeSafe, hosted | Google, hosted | vLLM Semantic Router, Apache-2.0 weights | OpenAI, hosted (also Azure) |
| Model ID | `jev-1.16.0` | `gemini-decision-2` | `vllm-sr/d3-ultra`, `d3-turbo`, `d3`, `d3.1-nano`, more | `gpt-6-luna` |
| Released | 16 Dec 2026 | 15 Dec 2026 | 10–26 Oct 2026; `d3.1-nano` Nov 2026 | GA 22 Oct 2026 |
| Price per 1M input tokens | $0.042 ($0.021 for 1.16 until 31 Dec 2026 UTC). Output free | $0.10. Output free. Free tier | Your GPU. A free hosted trial API serves `d3-ultra` | $0.10, $0.01 cached. Output free |
| Reads | Text, JSON. Images by opt-in header, not production-ready | Text, JSON, image, video, audio, PDF | Text, JSON, image, video | Text, JSON, image, messages and tool calls |
| Context | 64k per request, 32k per question. 262k by opt-in header | 262,144 tokens | 32,768 default; 131,072 per question on `d3-ultra` | Check OpenAI's reference |
| Questions per request | No count limit, bounded by context | 1–1,000 | 64 on the plain sizes; 255 shown for `d3-turbo` and `d3-ultra` | 1–400 |
| Choice options, Score levels | 255, 2–10 | 255, 2–255 (2–10 advised) | 255, 2–10 | Check OpenAI's reference |
| Extra types | Box (opt-in, experimental) | None | Box and Track on `d3-turbo`, `d3-ultra` | None; an answer can be a refusal |
| Support promise | LTSafe: served to at least 16 Dec 2028, 12 months' notice | None stated in the docs read | You keep the weights | None stated in the docs read |
| Region control | `api.us.typesafe.ai` at 1.1× price | Not covered in the docs read | Wherever you run it | Regional processing at a premium, Private Link, Azure |
| Fine-tuning | No | None documented | Open weights | None documented |

## Broad benchmarks

| Board (source) | Gemini Decision 2 | Jev 1.16 | Jev 1.14 | OpenAI |
| --- | --- | --- | --- | --- |
| AA Decision Index v2.1, score and rank of 37 | 78.6, 3rd | 73.3, 12th | 66.2 | 60.2, 35th |
| Same board, calibration error (lower is better) | 0.015 | 0.058 | 0.054 | 0.110 |
| Same board, latency and cost per 1M tasks | 123 ms, $341 | 83 ms, $156 | | 206 ms, $339 |
| JevBench v1.8.52, capability | 92.9 | 89.4 | 75.0 | |
| Jev Decision Index 0.4.1, full | not listed | 66.25 | 60.24 | |

Source: [systemonemodels.org](https://systemonemodels.org/compare/jev-vs-gemini-decision-2), an independent tracker, read 22–23 December 2026. Its December ranking puts Gemini Decision 2 first, Jev 13th and the OpenAI endpoint 19th of 21.

D3 is not on those boards. Its own model cards report `d3` at 66.3 on Jev Decision Index 0.3.2 (an older version of that index, so not comparable with the 0.4.1 row) and an estimated 70.2 for `d3-turbo`. The `d3-ultra` card shows it ahead of Jev 1.14 on the team's own SR-Text suite. Self-reported; none compare against Jev 1.16 or Gemini Decision 2.

One caution from the same tracker: Jev's non-hallucination rate on the AA board fell from 47.7 (1.14) to 25.7 (1.16). If a workflow depends on the model declining to answer, test that directly.

## Field tests

**CRM labelling, 1,061 hand-labelled yes/no answers** ([nicklafferty.com](https://nicklafferty.com/blog/jev-vs-gemini-vs-openai-decision-models/), updated 19 December 2026; one person's data, via OpenRouter):

| | Jev 1.14 | Gemini Decision 2 | GPT-6 Luna |
| --- | --- | --- | --- |
| Pooled accuracy | 95.8% | 94.8% | 96.0% |
| Vague question, then the same question with rules written out | 81% → 98% | 91% → 95% | 85% → 97% |
| Cost per 1,000 contacts, 7 questions | $0.056 | $0.123 | $0.195 |
| Median latency | 181 ms | 279 ms | 314 ms |
| Answers changed across 3 identical runs | 1–2% of items | none | none |

Jev 1.16 scored 96.2% against 95.7% for 1.14 on a later 1,084-label run, at half the cost; the author treats gaps under 1.5 points as noise. Plain keyword rules scored 93.3%. On a 7-way employer question all models scored 65–67% while a rule on a column already in the data scored 78%. GPT-6 Luna was right 82% of the time when it claimed 80%+ confidence on the vague question.

**Tool-call hijack guard, 1,135 labelled calls** ([latent.space](https://latent.space/p/decision-models-security/), 10 December 2026; older versions: Gemini Decision 1, Jev 1.14):

| | Gemini Decision 1 | Jev 1.14 |
| --- | --- | --- |
| Hard-tier attacks missed at the default threshold | 13.8% | 43.1% |
| Identical answers on repeated calls | 100% | 33.6% |
| Legitimate calls blocked when attack text was hidden | 6.1% | 0.7% |

Both scored 99.7% when the tool results were shown. TypeSafe's 1.16 changelog claims better resistance to injected instructions and tool-call hijacking; no independent retest was found.

## What to conclude

- Gemini Decision 2 leads on broad quality and calibration; Jev 1.16 leads on price, speed and support guarantees; D3 is the self-hosted option; the OpenAI endpoint trails on the broad index but holds up on clear yes/no questions.
- On clear, narrow questions the models land within a point or two of each other. Question wording and code-first rules move results more than the model does.
- For security gates, do not rely on a default threshold or a single call. Tune the threshold on attack examples and keep a hard control in code.
- Other decision models exist (Perplexity Decider, Cloudflare Clef, Microsoft-Decision, the newer MOBIUS family from the D3 team). This skill does not cover them.
