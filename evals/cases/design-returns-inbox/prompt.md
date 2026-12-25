---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Design the decision-model part of our returns inbox. Shopify store, around 6k emails a day. Each email should end up in one of: start a return label, exchange, damaged-item claim (needs a human), or a "where is my order" auto-reply. Plenty of emails are none of those (spam, wholesale enquiries, angry rants about something else). Policy: returns only within 30 days of delivery, and anything over $200 needs a manager. We're on Jev. Give me the questions (actual request JSON), how the code decides, the thresholds, and how to test it before it goes live.
