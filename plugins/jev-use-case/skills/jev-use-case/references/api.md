# Jev API quick reference

As summarised by jevhub.io from TypeSafe's docs (October–November 2026). Check TypeSafe's current API reference before shipping; field names and limits can change between versions.

## Ways to call
- **Playground** (no code): paste an input, define questions, see probabilities. Best for testing question wording.
- **HTTP:** `POST https://api.typesafe.ai/v1/systemone`, `Authorization: Bearer $TYPESAFE_API_KEY`.
- **Python SDK:** `pip install typesafe-sdk` (Python 3.11+, SDK 0.7.6 as of December 2026). Reads `TYPESAFE_API_KEY`; calls `jev-latest` by default.
- **Also available via:** Vercel AI Gateway, OpenRouter, LiteLLM, TanStack AI (`@tanstack/ai-typesafe`, `decide()`).
- **Coding agents:** `npx skills add typesafe-ai/skills --skill typesafe-ai`; Claude Code plugin `claude plugin marketplace add typesafe-ai/skills` then `claude plugin install typesafe@typesafe-ai`.

## Request
```json
{
  "model": "jev-latest",
  "state": "<the input text>",
  "questions": {
    "category": {
      "type": "choice",
      "instructions": "What kind of email is this?",
      "criteria": {
        "needs_reply": "A person expecting a response from us",
        "updates": "Notifications, receipts, product updates",
        "spam": "Unwanted or suspicious mail",
        "other": "Anything that fits none of the above"
      }
    },
    "urgency": {
      "type": "score",
      "instructions": "How time-sensitive is this email for us?",
      "criteria": ["Whenever", "This week", "Today", "Within the hour"]
    },
    "needs_human": {
      "type": "noul",
      "instructions": "Does this email involve money, legal risk or an upset customer?",
      "criteria": {"true": "...", "false": "..."}
    }
  }
}
```
Noul `criteria` is optional.

## Response (shape)
```json
{
  "model": "jev-1.13.0",
  "answers": {
    "category": {"type": "choice", "choice": "needs_reply", "confidence": 0.84,
                 "probabilities": {"needs_reply": 0.91, "updates": 0.05, "spam": 0.03, "other": 0.01}},
    "urgency":  {"type": "score", "score": 2.31, "confidence": 0.61,
                 "probabilities": {"0": 0.02, "1": 0.09, "2": 0.45, "3": 0.44}},
    "needs_human": {"type": "noul", "noul": 0.88}
  },
  "usage": {"input_tokens": 412, "output_tokens": 20}
}
```
- `confidence` (Choice, Score): 0 = spread evenly, 1 = all on one option. For Choice it depends only on the top share (60/30/10 and 60/20/20 both give 0.4). Score confidence penalises being torn between neighbouring levels less than between extremes.
- Alternatives you can compute from `probabilities`: top share alone, or margin between top and runner-up.
- `noul`: probability the statement is true; no confidence field.
- Billing is `usage.input_tokens`.

## Python SDK
```python
from typesafe_sdk import Choice, Noul, TypeSafeClient

client = TypeSafeClient()  # reads TYPESAFE_API_KEY
response = client.system_one(
    state=email_text,
    questions={
        "category": Choice(
            instructions="What kind of email is this?",
            criteria={
                "needs_reply": "A person expecting a response from us",
                "updates": "Notifications, receipts, product updates",
                "spam": "Unwanted or suspicious mail",
                "other": "Anything that fits none of the above",
            },
        ),
        "needs_human": Noul(instructions="Does this email involve money, legal risk or an upset customer?"),
    },
)
category = response.answers.get("category")
needs_human = getattr(response.answers.get("needs_human"), "noul", None)
# Illustrative thresholds: tune on development data, freeze before evaluation.
# Label only when the risk answer is present and confidently low.
if needs_human is None or not 0.0 <= needs_human < 0.2:
    route_to_human(email_text)
elif category is None or not 0.5 <= category.confidence <= 1.0:
    route_to_human(email_text)
elif category.choice == "spam":
    suggest_spam_review(email_text)
else:
    label(email_text, category.choice)
```
A `Score` class follows the same pattern (criteria = ordered list of level descriptions); confirm the exact name in the SDK.

## Price and limits
| | |
|---|---|
| Input price | $0.042 per 1M tokens |
| Output | Free |
| Latency | 70–500 ms per request |
| Per request | 64,000 tokens (state + all questions) |
| State + longest question | 32,000 tokens |
| Choice options | up to 255 |
| Score levels | 2–10 |
| Long context (opt-in) | header `TypeSafe-Danger-Zone-Long-Context: true` → 262,000 tokens; slower and less accurate |
| Images (opt-in, experimental) | header `TypeSafe-Danger-Zone-Images: true`; PNG/JPEG ≤ 16 MiB, sides 280–1,568 px; not for production |

Jev 1.14 also added an experimental "Box" question type; check the docs before using it.

## Data
TypeSafe says it does not train on customer requests or responses, and there is no fine-tuning.
