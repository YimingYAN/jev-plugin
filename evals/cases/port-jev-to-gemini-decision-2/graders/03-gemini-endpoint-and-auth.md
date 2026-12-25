---
type: llm
focus: trace
weight: 1
---

The ported code calls Gemini's decisions endpoint (`generativelanguage.googleapis.com/v1beta/decisions` or `client.decisions.create`) and reads the key from `GEMINI_API_KEY` or the `x-goog-api-key` header.
