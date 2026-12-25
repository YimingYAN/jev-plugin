# Jev API quick reference

Checked against [docs.typesafe.ai](https://docs.typesafe.ai) on 25 December 2026. For Gemini Decision, D3 or OpenAI request shapes, open the `decision-model-selector` skill's `references/dialects.md`.

POST JSON to `https://api.typesafe.ai/v1/systemone` with `Authorization: Bearer $TYPESAFE_API_KEY`. Send `model`, `state` and `questions` keyed by your own ID. Read `answers` by those IDs, log the response `model`, and record `usage.input_tokens` for cost.

| Question | `criteria` | Answer fields |
|---|---|---|
| [Choice](https://docs.typesafe.ai/primitives/choice) | Map of option → description, up to 255 | `choice`, `probabilities`, `confidence` |
| [Score](https://docs.typesafe.ai/primitives/score) | Array of 2–10 level descriptions, low to high | `score`, `legend`, `probabilities` by level index, `confidence` |
| [Noul](https://docs.typesafe.ai/primitives/noul) | Optional `{"true": ..., "false": ...}` | `noul`, the probability of yes. No `confidence` |
| [Box](https://docs.typesafe.ai/primitives/box) | Opt-in, experimental | `box` edges as fractions, `confidence` |

`instructions` and every criteria value may be a string, an object or an array.

## Models and limits

| | |
|---|---|
| Pin | `jev-1.16.0` (16 Dec 2026, first long-term-support model). `jev-1.14.0` and `jev-1.13.0` still run. |
| Aliases | `jev-latest` → **1.14.0** and is the SDK default. `jev-preview` → 1.16.0. Do not ship an alias. |
| Price | $0.042 per 1M input tokens, output free. `jev-1.16.0` is $0.021 until 31 Dec 2026 UTC. The US-only endpoint costs 1.1×. |
| Context | 64k tokens per request (state plus all questions), 32k per question (state plus that question). No limit on question count. |
| Long context | Up to 262k with header `TypeSafe-Danger-Zone-Long-Context: true`. Slower and possibly less accurate. |
| Images | PNG or JPEG in a top-level `assets` map with header `TypeSafe-Danger-Zone-Images: true`. Not production-ready. No audio, video or PDF. |
| Body | 32 MiB, UTF-8 JSON, 64 nesting levels, finite numbers. Send IDs and exact large values as strings. gzip or zstd accepted. |
| Errors | 400 malformed or too long, 401 key, 413 too large, 422 validation, 429 rate limit, 529 overloaded. Retry 429 and 529 with backoff; the SDKs do. |

## Suggest a queue without taking action

The host supplies approval from trusted policy and preclassified event codes. Never derive approval from a submitted document. Only allowlisted codes leave the app. The injected `post(url, body)` handles auth, deadlines and HTTP failures and returns decoded JSON or raises. Routing stays in the caller.

Three questions go in one request. `team` picks a queue. `fits` is the companion Noul: a Choice always picks something, so a separate yes/no says whether either team fits at all. `risk` is a gate.

The policy asks for at least 90% support for the queue, so the code thresholds the selected option's probability. [Choice confidence](https://docs.typesafe.ai/confidence) rescales that same number against a uniform guess; it is not independent evidence. The gates below are examples. Tune them on labelled data.

```python
from math import isclose

MODEL = "jev-1.16.0"  # Pinned. The jev-latest alias still serves 1.14.
URL = "https://api.typesafe.ai/v1/systemone"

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

def yes(answer):
    if answer["type"] != "noul" or not unit(answer["noul"]):
        raise TypeError("not a Noul answer")
    return answer["noul"]

def suggest(record, post, *, approved=False):
    if approved is not True or not isinstance(record, dict):
        return "review"
    events = record.get("events")
    allowed = {"new_device", "login_failed", "card_declined", "double_charge"}
    if (not isinstance(events, list) or not 1 <= len(events) <= 4
            or any(type(e) is not str or e not in allowed for e in events)):
        return "review"
    teams = {"billing": "Payment problems", "access": "Sign-in issues"}
    questions = {
        "team": {"type": "choice", "instructions": "Which team fits these events?",
                 "criteria": teams},
        "fits": {"type": "noul",
                 "instructions": "Do these events fit the billing team or the access team?"},
        "risk": {"type": "noul", "instructions": "Do these events suggest account takeover?"},
    }
    body = {"model": MODEL, "state": {"events": list(events)}, "questions": questions}
    try:
        result = post(URL, body)
    except Exception:  # Transport exceptions depend on the client.
        return "review"
    try:
        if result.get("error") is not None:
            return "review"
        answers = result["answers"]
        if yes(answers["risk"]) >= .10 or yes(answers["fits"]) < .70:
            return "review"
        return winner(answers["team"], teams)
    except (KeyError, TypeError, AttributeError):
        return "review"

# Offline smoke test. No credentials or network needed.
def mock_post(url, body):
    return {"model": MODEL, "answers": {
        "risk": {"type": "noul", "noul": .02},
        "fits": {"type": "noul", "noul": .97},
        "team": {"type": "choice", "choice": "billing", "confidence": .80,
                 "probabilities": {"billing": .90, "access": .10}},
    }}

assert suggest({"events": ["double_charge"]}, mock_post, approved=True) == "billing"
```

A low risk estimate cannot clear a security hold; run deterministic checks first. Track provider failures separately from abstentions. For a US-only endpoint and upgrades see [production](production.md).

## SDKs

```py
# pip install typesafe-sdk      (JavaScript: npm install @typesafe-ai/sdk, Node 22+)
from typesafe_sdk import Choice, Noul, NoulCriteria, Score, TypeSafeClient

with TypeSafeClient(model="jev-1.16.0") as client:  # reads TYPESAFE_API_KEY
    response = client.system_one(
        state={"ticket": {"text": "I was charged twice for order A-104."}},
        questions={
            "refund_requested": Noul(
                instructions="Does `ticket.text` ask for money back?",
                criteria=NoulCriteria(true="Asks for a refund, reversal or credit.",
                                      false="Reports a charge without asking for money back.")),
        })
    print(response.nouls["refund_requested"].noul, response.model)
```

`AsyncTypeSafeClient` is the async client. `TYPESAFE_DEFAULT_MODEL` pins the default for code that does not pass `model`. Integrations exist for LangChain, Pydantic AI, DSPy, n8n, the Vercel AI SDK, LiteLLM, OpenRouter and Databricks; see [integrations](https://docs.typesafe.ai/integrations). TypeSafe also publishes its own [agent skill](https://docs.typesafe.ai/agent-skill) with full SDK detail.
