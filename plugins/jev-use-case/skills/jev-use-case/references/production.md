# Pin and review a Jev deployment

Pin an evaluated model in production. The `jev-latest` alias can move while your thresholds stay fixed. [TypeSafe’s December 16, 2026 announcement](https://typesafe.ai/blog/jev-1-16) identifies `jev-1.16.0` as the first LTSafe model, with a guaranteed 24-month lifespan and 12 months’ notice before deprecation. That support window does not establish better results for your task.

## Choose the processing region first

Set workspace spend and rate limits before testing with a provider. Select the base URL in trusted team configuration according to data policy. Keep the same `POST /v1/systemone` path.

- `https://api.typesafe.ai` routes automatically. It provides no regional lock.
- `https://api.us.typesafe.ai` is live for US-only processing at 1.1× the applicable model rate.

The announcement planned EU and APAC processing on the default endpoint no earlier than January 16, 2027. It announced no EU-only endpoint. Check [current regional endpoints](https://docs.typesafe.ai/api/regional-endpoints) before rollout. If no endpoint satisfies policy, keep the decision local. Never retry on a less restrictive endpoint.

For the [queue example](api.md), replace the mock model and URL at the request boundary. For an approved US-only configuration, construct the request as follows.

```python
base_url = "https://api.us.typesafe.ai"
body = {"model": "jev-1.16.0", "state": {"events": list(events)}, "questions": questions}
url = base_url + "/v1/systemone"
```

Keep the approval checks, allowlist and error handling. Pass `url` and `body` to the existing injected transport.

## Compare before switching

1. Record each version with its endpoint, question revision, thresholds, fallback and frozen case IDs. For example, queue v1 suggests a team at a winning share ≥ 0.90 only when takeover risk is below 0.10.
2. Compare the incumbent and candidate on the same frozen labelled cases with the same gates. Include an ambiguous 51/49/0 split and a timeout. Both must yield review. Offline doubles test the gates only. Measure accuracy, coverage and errors separately on authorized results.
3. If thresholds need tuning, use development data and a fresh holdout. Before switching, verify the prior approved model is still available and rehearse restoring its configuration and thresholds together. If rollback is unavailable, route to human review.
