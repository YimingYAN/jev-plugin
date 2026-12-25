---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

we're a US fintech, about 2M support tickets a month (plain text, usually under 300 words each). legal says ticket text can only be processed in the US. we want to tag each ticket with 8 yes/no flags plus a queue. our platform lead is torn between Jev, Gemini's decision model and OpenAI's decisions endpoint, and he also heard there's an open source one. which one should we go with and what exactly do we put in the config? he also wants to know if we can just use `jev-latest` so we always get the improvements.
