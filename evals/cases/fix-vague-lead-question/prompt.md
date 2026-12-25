---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

My lead scoring on Jev is garbage. I ask one Noul, "Is this a good lead?", with the whole CRM record plus the last 20 emails as the state, and auto-send to sales if noul > 0.5. About 40% of what goes to sales is junk and the results change when I re-run the same lead. What do I change? Here's the request:

```json
{"model": "jev-latest",
 "state": {"crm": {"company": "...", "employees": 12, "industry": "...", "plan": "free", "is_customer": false, "country": "DE", "notes": "..."},
           "emails": ["... 20 full email bodies ..."]},
 "questions": {"good_lead": {"type": "noul", "instructions": "Is this a good lead?"}}}
```
