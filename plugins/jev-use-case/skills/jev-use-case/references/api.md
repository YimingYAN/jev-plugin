# Jev API quick reference

See the [HTTP quick start](https://docs.typesafe.ai/introduction/quickstart), [SDKs](https://docs.typesafe.ai/sdk) and [Python SDK](https://docs.typesafe.ai/sdk/python). For Python install `typesafe-sdk` and use `TypeSafeClient.system_one`. Keep `TYPESAFE_API_KEY` in the host.

POST JSON to `https://api.typesafe.ai/v1/systemone` with bearer authentication. Supply `model`, `state` and `questions` keyed by local ID. Read `answers` by those IDs and record `usage.input_tokens` for cost estimates.

| Question | Criteria | Answer besides type |
|---|---|---|
| [Choice](https://docs.typesafe.ai/primitives/choice) | Named options with descriptions | choice, probabilities, confidence |
| [Score](https://docs.typesafe.ai/primitives/score) | Ordered level descriptions | score, probabilities, confidence |
| [Noul](https://docs.typesafe.ai/primitives/noul) | Optional true/false descriptions | noul, the probability of yes |

## Suggest a queue without taking action

The moving `jev-latest` alias and default URL below are for the offline mock. For production, [pin a tested version such as `jev-1.16.0` and configure an approved endpoint](production.md).

The host supplies approval from trusted policy and preclassified event codes. Never derive approval from a submitted document. Only the allowlisted codes leave the app. The injected `post(url, body)` handles auth, deadlines and HTTP failures and returns decoded JSON or raises. Keep actual routing in the caller.

Use the selected option's probability because the policy asks for at least 90% support for that queue. [Choice confidence](https://docs.typesafe.ai/confidence) rescales the top share relative to a uniform distribution. It is not independent evidence. Check its shape but never let it substitute for a strong winner. Reject ties, incomplete distributions and a winner below .90. The sum tolerance covers floating point noise. Tune both gates on labelled data before deployment.

```python
from math import isclose

def unit(x):
    return type(x) in (float, int) and 0 <= x <= 1

def winner(answer, options):
    key = answer["choice"]
    p = answer["probabilities"]
    if (answer["type"] == "choice" and unit(answer["confidence"])
            and p.keys() == options.keys() and key in options
            and all(map(unit, p.values()))
            and isclose(sum(p.values()), 1, abs_tol=1e-6)
            and p[key] >= .90 and p[key] == max(p.values())):
        return key
    return "review"

def suggest(record, post, *, approved=False):
    if approved is not True or not isinstance(record, dict):
        return "review"
    events = record.get("events")
    allowed = {"new_device", "login_failed", "card_declined", "double_charge"}
    if (not isinstance(events, list) or not 1 <= len(events) <= 4
            or any(type(e) is not str or e not in allowed for e in events)):
        return "review"
    teams = {"billing": "Payment problems", "access": "Sign-in issues",
             "other": "Neither team fits"}
    questions = {
        "team": {"type": "choice", "instructions": "Which team fits these events?",
                 "criteria": teams},
        "risk": {"type": "noul", "instructions": "Do these events suggest account takeover?"},
    }
    body = {"model": "jev-latest", "state": {"events": list(events)}, "questions": questions}
    try:
        result = post("https://api.typesafe.ai/v1/systemone", body)
    except Exception:  # Transport exceptions depend on the client.
        return "review"
    try:
        if result.get("error") is not None:
            return "review"
        answers = result["answers"]
        risk = answers["risk"]
        if risk["type"] != "noul" or not unit(risk["noul"]) or risk["noul"] >= .10:
            return "review"
        team = winner(answers["team"], teams)
        return "review" if team == "other" else team
    except (KeyError, TypeError, AttributeError):
        return "review"

# Offline smoke test. No credentials or network needed.
def mock_post(url, body):
    return {"answers": {
        "risk": {"type": "noul", "noul": .02},
        "team": {"type": "choice", "choice": "billing", "confidence": .85,
                 "probabilities": {"billing": .90, "access": .06, "other": .04}},
    }}

assert suggest({"events": ["double_charge"]}, mock_post, approved=True) == "billing"
```

A low risk estimate cannot clear a security hold. Run deterministic checks first. Pin the deployed model for evaluation and track provider failures separately from abstentions. Verify current limits and pricing before estimating cost.
