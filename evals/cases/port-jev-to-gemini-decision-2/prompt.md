---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

We're switching this from Jev to Gemini Decision 2 next sprint. Can you port it and tell me anything that'll bite us?

```python
import os, requests

BODY = {
    "model": "jev-1.14.0",
    "state": {"review": {"text": REVIEW_TEXT, "stars": STARS}},
    "questions": {
        "topic": {
            "type": "choice",
            "instructions": "What is `review.text` mainly about?",
            "criteria": {"shipping": "Delivery speed or damage in transit",
                         "quality": "How well the product works or lasts",
                         "service": "Dealing with our support team",
                         "other": "None of the above"},
        },
        "wants_refund": {
            "type": "noul",
            "instructions": "Does `review.text` ask for a refund?",
            "criteria": {"true": "Explicitly asks for money back",
                         "false": "Complains without asking for money back"},
        },
    },
}
r = requests.post("https://api.typesafe.ai/v1/systemone", json=BODY,
                  headers={"Authorization": f"Bearer {os.environ['TYPESAFE_API_KEY']}"}, timeout=10).json()
topic = r["answers"]["topic"]
if topic["confidence"] >= 0.8 and topic["choice"] != "other":
    route(topic["choice"])
if r["answers"]["wants_refund"]["noul"] >= 0.7:
    flag_refund()
log_tokens(r["usage"]["input_tokens"])
```
