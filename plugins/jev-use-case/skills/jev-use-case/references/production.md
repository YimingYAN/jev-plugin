# Pin, deploy and upgrade

Checked against vendor docs on 25 December 2026. Recheck dates and prices before rollout.

## Pin an exact version

Thresholds are tuned against one model version. An alias can move under them.

| Provider | Pin | Do not ship |
| --- | --- | --- |
| Jev | `jev-1.16.0` | `jev-latest`, which still serves 1.14 and is the SDK default, or `jev-preview` |
| Gemini | `gemini-decision-2` | An unversioned alias, if one appears |
| D3 | A Hugging Face revision hash of `vllm-sr/<model>` | A bare repository name with `trust_remote_code` |
| OpenAI | `gpt-6-luna` is the only model; record the date | |

Log the `model` each response reports and alert when it changes. In the TypeSafe SDK pass `model="jev-1.16.0"` or set `TYPESAFE_DEFAULT_MODEL`.

`jev-1.16.0` is TypeSafe's first long-term-support ("LTSafe") model: served until at least 16 December 2028, with 12 months' notice before retirement ([announcement](https://typesafe.ai/blog/jev-1-16)). 1.14 and 1.13 still run, and TypeSafe expects to post their deprecation notices soon. A support window says nothing about results on your task.

## Choose the processing region first

Set workspace spend and rate limits before testing with a provider. Select the base URL in trusted team configuration according to data policy. The `POST /v1/systemone` path stays the same.

- `https://api.typesafe.ai` routes automatically by location and load. It provides no regional lock.
- `https://api.us.typesafe.ai` processes in the United States only, at 1.1× the model rate.

TypeSafe planned EU and APAC processing on the default endpoint no earlier than 16 January 2027 and announced no EU-only endpoint. Check [current regional endpoints](https://docs.typesafe.ai/api/regional-endpoints). If no endpoint satisfies policy, keep the decision local (D3 runs on your own hardware) or do not send the data. Never retry on a less restrictive endpoint.

For the [queue example](api.md), an approved US-only configuration changes one constant:

```python
URL = "https://api.us.typesafe.ai/v1/systemone"
```

Keep the approval checks, allowlist and error handling.

## Operate it

- **Failures are not answers.** Timeouts, 429, 529, safety blocks and refusals go to the declared fallback and are counted apart from model abstention. Retry 429 and 529 with backoff; never retry a non-idempotent effect on the strength of a retried judgment.
- **Record a trace per decision**: input reference, question-set version, model ID, probabilities, the rule that fired, the exit.
- **Watch drift**: share of items per exit, share sent to review, mean probability per question. A step change usually means the inputs or the model changed.
- **Sample for labels** every week from each exit, including the auto-handled ones, and add confident errors to the test set.
- **Privacy**: send only approved fields. TypeSafe states it does not train on customer data and offers zero retention to enterprises. Google's free tier uses data to improve products; its paid tier does not. Confirm the terms that apply to you.

## Compare before switching model or version

Treat a new version as a new model. TypeSafe states that answers and probabilities shift between versions.

1. Record each version with its endpoint, question revision, thresholds, fallback and frozen case IDs. For example, queue v1 suggests a team at a winning share ≥ 0.90 only when the fit Noul is ≥ 0.70 and takeover risk is below 0.10.
2. Run incumbent and candidate on the same frozen labelled cases with the same gates and the production question batch. Include an ambiguous 51/49 split, a no-fit input and a timeout. All three must yield review. Offline doubles test the gates only; measure accuracy, coverage and errors on authorized results.
3. Compare per exit: error among auto-handled items, share auto-handled, misses on the costly exits, p95 latency, cost. Look at abstention separately: an independent board shows Jev 1.16 declining to answer less often than 1.14.
4. Retune thresholds on development data and confirm on a fresh holdout. Do not copy thresholds across versions or providers.
5. Before switching, verify the prior model is still available and rehearse restoring its configuration and thresholds together. If rollback is unavailable, route to human review.

What changes in the two current upgrades:

- **Jev 1.14 → 1.16.** Same API and price ($0.021 promotional rate for 1.16 until 31 December 2026 UTC). TypeSafe's changelog claims better numeric checks, resistance to injected instructions and tool-call hijacking, long structured inputs, fewer keyword false positives and image fidelity. It publishes no benchmark with the release. Independent boards show a gain of about 7 points on a broad index; one field test found accuracy within noise on clear yes/no questions.
- **Gemini Decision 1 → 2.** Not drop-in. Yes/no probabilities now span the full 0–1 range, Score `confidence` changed meaning, and neighbouring questions can shift values. Remove client-side bounds checks and recalibrate with the production batch.

For a move between providers, follow the porting checklist in the `decision-model-selector` skill's `references/dialects.md`.
