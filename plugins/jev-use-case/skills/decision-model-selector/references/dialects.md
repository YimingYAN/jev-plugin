# Provider dialects and porting

The three question types exist everywhere. Field names, limits and the meaning of `confidence` do not match. Checked against each vendor's docs on 25 December 2026.

## Request and answer shapes

| | Jev | Gemini Decision 2 | D3 (self-hosted) | OpenAI Decisions |
| --- | --- | --- | --- | --- |
| Endpoint | `POST https://api.typesafe.ai/v1/systemone` | `POST https://generativelanguage.googleapis.com/v1beta/decisions` | `POST <your host>/v1/systemone` | `POST https://api.openai.com/v1/decisions` |
| Auth | `Authorization: Bearer $TYPESAFE_API_KEY` | `x-goog-api-key: $GEMINI_API_KEY` | Yours | `Authorization: Bearer $OPENAI_API_KEY` |
| SDK call | `TypeSafeClient().system_one(state=, questions=)` | `genai.Client(http_options={"api_version": "v1beta"}).decisions.create(model=, input=, questions=)` | `model.system_one(state=, questions=)` | `OpenAI().decisions.create(model=, input=, questions=)` |
| Evidence field | `state` (string or JSON) | `input` (string or parts; send JSON as text) | `state`, plus `images` and `videos` arrays | `input` (string or messages; JSON as an `input_json` part) |
| Questions | Map keyed by your ID | Map keyed by your ID (`[A-Za-z0-9_-]`, 64 chars) | Map keyed by your ID | **Array**, each with a `name` |
| Yes/no type | `noul` | `noul` | `noul` | `predicate` |
| Yes/no criteria | `criteria: {"true": ..., "false": ...}` | `criteria: {"true_description": ..., "false_description": ...}` | Check the model card | None. Put both definitions in `instructions` |
| Choice options | `criteria` map: option → description | Same | Same | `choices`: `[{"value", "description"}]` |
| Score levels | `criteria` array, low to high | Same | Same | `levels`: `[{"label", "description"}]` |
| Yes/no answer | `noul` | `noul`, `confidence` | `noul`, `probabilities.yes/no`, `confidence` | `probability` |
| Choice answer | `choice`, `probabilities` map, `confidence` | Same fields | Same fields | `choice`, `probabilities` array of `{value, probability}`, `confidence` |
| Score answer | `score`, `legend`, `probabilities` by level index, `confidence` | Same fields | Same fields | `score`, probabilities, `confidence` |
| Tokens used | `usage.input_tokens` | `usage.total_input_tokens` | Not billed | `usage.input_tokens` (includes cached) |
| Failure shapes | 400, 401, 413, 415, 422, 429, 529 | 400 with `error.code` such as `safety` or `content_blocked` | A top-level `instructions` field returns 400 | Any single answer may be `type: "refusal"` |

A minimal Jev request. The same body works on D3. For Gemini rename `state` to `input` and the Noul criteria keys:

```json
{
  "model": "jev-1.16.0",
  "state": {"ticket": {"text": "I was charged twice for order A-104."}},
  "questions": {
    "refund_requested": {
      "type": "noul",
      "instructions": "Does `ticket.text` ask for money back?",
      "criteria": {"true": "Asks for a refund, reversal or credit.",
                   "false": "Reports a charge without asking for money back, or anything else."}
    }
  }
}
```

## What `confidence` means

| | Yes/no | Choice | Score |
| --- | --- | --- | --- |
| Jev | No field. Use `noul`. | Top probability rescaled against a uniform guess: `(p_max − 1/n) / (1 − 1/n)` | Spread-aware: 1 at a single peak, lower as probability spreads across distant levels |
| Gemini Decision 2 | `max(noul, 1 − noul)` | The winning option's probability, not rescaled | Spread-aware (Decision 1 used the top level's probability) |
| D3 | The chosen side's probability | The chosen option's probability | Check the model card |
| OpenAI | No field. Use `probability`. | Formula not given in the guide read | Formula not given in the guide read |

So `confidence: 0.80` on a four-way Choice means a winning probability of 0.85 on Jev and 0.80 on Gemini. Threshold on probabilities instead, which mean the same thing everywhere:

- **Yes/no**: the probability itself. Starting bands 0.7 and above yes, 0.3 and below no, the middle to its own outcome.
- **Choice**: `probabilities[choice]`, per action, set by how costly a wrong pick is. Below 0.67 the pick is wrong at least one time in three if the model is well calibrated.
- **Score**: sum the level probabilities on the side of the boundary you care about (for example levels 3 and 4 of 0–4). Use `confidence` only as a first check on how spread the answer is. Do not read exact quantities off `score`.

## Behaviour that differs

| Topic | Jev | Gemini Decision 2 | D3 | OpenAI |
| --- | --- | --- | --- | --- |
| Choice option order | Leans to the first option. Reorder and compare | Keys are sorted by UTF-8 byte order before evaluation, so JSON order changes nothing. Avoid keys whose meaning depends on position | Test it | Test it |
| No option fits | Companion Noul in the same request, not an `other` option | An `other` option with a clear description, or a separate yes/no scope check | Companion Noul | The guide shows an `other` option |
| Many questions at once | One read; extra questions are nearly free | One read; neighbouring questions can move a number slightly, so calibrate with the production batch | Plain sizes: one pass per question. `d3-turbo` and `d3-ultra`: one read | One read; shared input can be cached |
| Same input twice | Probabilities can differ slightly | Stable in field tests | Deterministic on your own server | Stable in field tests |
| Negated questions | Avoid double negatives | Google advises positive phrasing: ask "Is the tier Gold?" and compute `1 − p` | Follow the same rule | Follow the same rule |

## One adapter

Keep provider details in one module. Application code should see the same structure whichever model answers:

```python
# answers[id] -> {"type", "value", "p", "probabilities", "model"}
#   noul:   value = bool at 0.5, p = probability of yes
#   choice: value = option,     p = probabilities[option]
#   score:  value = score,      p = None, probabilities by level index
```

Map outages, safety blocks and refusals to a distinct `unavailable` result. Never let them look like a "no".

## Porting checklist

1. Translate field names and criteria keys from the table. Move OpenAI yes/no definitions into `instructions`.
2. Replace any threshold on `confidence` with a threshold on probabilities.
3. Re-run the frozen labelled set on the new model with the production question batch. Recalibrate every threshold. Do not copy numbers across.
4. Check no-fit handling, option order, and the largest request against the new context and question limits.
5. Shadow before switching and keep the old model's configuration and thresholds together for rollback.

## Version upgrades

- **Jev 1.14 → 1.16**: same API. `jev-latest` and the SDK default still resolve to 1.14, so set `jev-1.16.0` explicitly (or `TYPESAFE_DEFAULT_MODEL`). TypeSafe says answers and probabilities shift between versions. Its changelog claims gains in numeric checks, instruction hierarchy, long structured inputs, nuance and images, with no vendor benchmark; an independent board shows weaker abstention. Re-run step 3.
- **Gemini Decision 1 → 2**: not drop-in. `noul` now spans the full 0–1 range (Decision 1 stayed within 0.01–0.99), so remove client-side bounds checks. Score `confidence` changed meaning. Neighbouring questions can shift values. Re-run step 3.
- **Through a gateway**: LiteLLM exposes both `/v1/systemone` and `/v1/decisions`; OpenRouter lists several decision models behind one endpoint. Neither was tested for this skill. A gateway unifies the request, not the probabilities.
