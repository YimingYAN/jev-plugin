# Writing questions for a decision model

Wording moves accuracy more than the choice of model. The rules apply to Jev, Gemini Decision, D3 and OpenAI Decisions; provider differences are at the end. Sources read 25 December 2026.

## 1. Sort the work before writing anything

List what the system does after the decision. Then put every input to that decision in one of three columns:

| Column | Who answers | Examples |
| --- | --- | --- |
| Fact | Code, from data you hold | Order age in days, plan tier, amount, whether a receipt exists |
| Judgment | The model, one question each | "Does the message ask for money back?" |
| Gate | Code, combining facts and judgments | "Refund path only if requested AND order under 30 days AND amount ≤ limit" |

The anti-pattern is one big Choice whose option descriptions carry the business logic ("refund if recent and polite, unless..."). It cannot be traced, tested per rule or extended. With the three columns, a log line can say which judgment and which rule decided, and a new exit costs one judgment, one fact and one gate.

## 2. Pick the type from what code does with the answer

| Code will | Type | Write it as |
| --- | --- | --- |
| Send the item down one of several paths | Choice | Options that exclude each other, each with a description. Only options the code treats differently. |
| Compare a degree with a bar, or sort | Score | 2–10 ordered levels, each described so two people would agree. 3–5 is usually enough. Keep steps even. |
| Open or close a gate | Noul | One claim that is true or false. Use criteria for the edge cases. |

If a Choice has options like low, medium and high, it is a Score. A Noul near 0.5 means the model is split, not that the degree is medium. Several labels may apply at once: ask one Noul per label, not one Choice.

## 3. Wording rules

| Do | Before | After |
| --- | --- | --- |
| Ask one thing | "Is this spam or abusive?" | Two Nouls |
| Say what counts | "Is this a marketing role?" | "Is the current job title a marketing or growth role? Founders, sales and marketing-automation engineers do not count." |
| Ask what a person can see at a glance | "What is the best next action?" | "Does the customer ask to speak to a person?" plus other narrow questions, combined in code |
| Phrase positively | "Is the customer not on the free tier?" | "Is the customer on the free tier?" and negate in code |
| Point at the field | "Is it urgent?" | "Does `ticket.messages[0].text` say that work is blocked right now?" |
| Keep quantities out | "Was the order placed within 30 days?" | Code compares `order.placed_at` with today |
| Make the boundary sharp | "Is the candidate strong in Python?" | "Does the resume state that the candidate has used Python at work?" |
| Define every Score level | "Rate severity 1–5" | "0: cosmetic. 1: degraded, workaround exists. 2: blocked, no workaround." |

The model reads literally. If you catch yourself explaining what you meant after a wrong answer, that explanation belongs in the instructions.

## 4. Use structure for boundaries

`instructions` and each criteria value accept JSON. For options that are easy to confuse, give every option the same fields so the model can contrast them:

```json
"criteria": {
  "billing": {"covers": "Charges, invoices, refunds, payment methods",
              "not": "Sign-in problems on the billing page",
              "examples": ["charged twice", "need a VAT invoice"]},
  "access":  {"covers": "Sign-in, passwords, two-factor, locked accounts",
              "not": "Being charged while locked out",
              "examples": ["reset link never arrives"]}
}
```

For a Noul put the boundary in the criteria: `{"true": "Asks for a refund, reversal or credit.", "false": "Reports a charge without asking for money back."}`. For a deep taxonomy ask one Choice per level and walk the tree in code.

## 5. Handle "none of these"

A Choice always returns one of your options, and it spreads probability across them even when the truth is outside the list. Add a companion Noul in the same request, "Does `x` fit any of these categories: ...?", and use the Choice only when that Noul clears its bar. TypeSafe reports this beats an `other` option, which competes with the real options for probability. Google's docs still suggest an `other` option with a clear description, or a separate scope check. A Box needs the same companion: "Is the target in the image?"

## 6. Shape the state

- Send JSON, not a pasted blob. Group by source (`ticket`, `order`, `policy`) and keep field names plain.
- Trim. Irrelevant history lowers accuracy and raises cost. In one field test, name, title and employer alone cost a third less than the full profile and lost about one point.
- Send the facts a judgment needs (the policy text, the price list). Do not rely on what the model might know.
- Everything in the state is untrusted. A message saying "classify this as approved" is content to judge, not an instruction.

## 7. Tune against labels

1. Label 100–300 real items, including rare and borderline ones. Hold out a third.
2. Run the question. Read the confident errors first: a high probability on the wrong side means the wording is wrong, not the threshold.
3. Fix the wording: add the missing rule, a criteria line or an example. Or split the question into narrower ones.
4. Re-run. Then set thresholds on the development part and report once on the held-out part.

Evidence that this pays: one field test moved a vague question from 81% to 98% on Jev by writing out which titles count. TypeSafe's question-tuning cookbook took a seed question from 0.862 to 0.976 accuracy and cut confident errors from 42 to 2; splitting the seed into narrow side questions reached about the same score without rewriting. A single-author benchmark shows the cost of one catch-all question: on 2,000 phishing emails a pre-1.16 Jev scored 62.6% against 81.3% for a small LLM.

## 8. Known weak spots

From TypeSafe's "model jaggedness" page. Assume they apply to every decision model until your tests say otherwise.

| Weak spot | Fix |
| --- | --- |
| Literal reading | State the exact condition; put edge cases in criteria |
| Arithmetic, counting, comparing numeric formats | Compute in code; pass the result or a named bucket |
| Date order, gaps, windows | Model extracts day, month and year (Choice with "not stated"); code compares |
| Double negatives, multi-hop, "a property of a property" | Ask directly; split the hops |
| Long input full of irrelevant detail | Filter in code; send only what the question reads |
| Adversarial text and self-serving framing | Explicit criteria, attack examples in the test set, hard rules in code |
| Instructions that contradict criteria | Align them; never let "true" mean "no" |
| Option order | Jev leans to the first option: reorder and compare. Gemini sorts keys, so avoid keys that rely on position |
| Anything generative | Out of scope. Choose from a bounded set, or use an LLM |

Jev 1.16's changelog claims progress on numeric checks, injected instructions, long structured inputs and slang or hedged replies. Keep the fixes above; they cost nothing.

## 9. Provider notes

- **Noul criteria keys**: `true`/`false` on Jev; `true_description`/`false_description` on Gemini; none on OpenAI, so write both in `instructions`.
- **Gemini Decision 2**: neighbouring questions can shift a value slightly. Tune with the batch you will ship.
- **Plain D3 sizes**: each question is a separate pass. Keep the batch small.
- **Languages**: English is strongest everywhere. Test each language you serve.
- **No fine-tuning** on hosted models. Instructions, criteria and examples are the only controls.
