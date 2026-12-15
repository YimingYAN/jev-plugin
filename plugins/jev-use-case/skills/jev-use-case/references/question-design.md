# Writing Jev questions, and Jev's weak spots

## Rules

1. **The action picks the type.** Send somewhere → Choice. Sort/rank/threshold → Score. Gate → Noul.
2. **The question ID is not sent to the model.** Put the whole question in `instructions`. Name IDs by what they decide (`queue`, `urgency`, `blocked`); they come back as response keys.
3. **Choice**
   - Options mutually exclusive; a careful person could tell them apart.
   - Describe each option in a few words. Both the key and the description are sent (and billed).
   - Add `other` / `none`. For "does anything fit?", a separate Noul often works better than relying on `other`.
   - Only list options the code handles differently (77 options cost ~2.6× 8 options).
   - Jev leans toward the **first** option. Test that answers hold when you reorder.
4. **Score**
   - 2–10 ordered levels; 4–5 is usually enough. Level number = position from 0.
   - Describe every level in words so two people agree.
   - The score is probability-weighted (e.g. 2.31 = mostly level 2, some level 3). Use it for thresholds, not to reconstruct an exact number.
5. **Noul**
   - One claim per question. "Is this spam or abusive?" is two questions.
   - Use `criteria: {"true": "...", "false": "..."}` for edge cases.
   - Instructions and criteria must agree; never let "true" mean "no".
   - Not for spectrums: 0.5 means "split", not "medium". Use a Score for degree.
   - No confidence value; the probability itself is the signal.
6. **Write literally and directly.** Jev answers the question as written. Avoid double negatives, "a property of a property", and multi-hop reasoning. Point to the relevant part of the input by name. If you find yourself explaining what you meant after a wrong answer, that explanation belongs in the instructions.
7. **Split interpretive questions** into narrow literal ones and combine them in code, so weights live in code rather than in a prompt.
8. **Batch independent questions about one input when most are needed.** Stage questions when later judgments require new evidence, a shortlist or an earlier result.
9. **Keep the state small and clean.** Send only the fields the decisions need. Filter in code first, or use a cheap Noul relevance check to filter.

## Known weak spots (TypeSafe's "model jaggedness" page) and fixes

| Weak spot | Fix |
|---|---|
| Literal reading | State the exact condition; put boundary cases in criteria; split into literal questions |
| Counting, maths, comparing hex/RGB values | Compute in code; pass a number or a named bucket |
| Date ordering, gaps, windows | Jev extracts date parts (Choice with "not stated"); code builds and compares |
| Indirection (double negatives, multi-hop) | Write instructions directly |
| Long input full of irrelevant detail ("context rot") | Filter in code; send only what's needed |
| Adversarial text (injected instructions, self-serving framing) | Explicit criteria; test edge cases; hard rules outside Jev for real actions |
| Contradictory instruction vs criteria | Align them in plain language |
| Choice option order bias (first option) | Reorder and check consistency |
| Text generation | Not supported; use Choice over a bounded set, or an LLM |

## Design limits (not bugs)
- No text, explanations or step-by-step reasoning.
- Text input; images experimental (opt-in header, not for production); no audio/video.
- English best; other languages handled "not equally well". Test non-English data.
- No fine-tuning; everyone shares the same weights. Customise through instructions and criteria.

## Accuracy expectations from public tests (Jev 1.13/1.14)
- Strong on narrow, clear questions with short clean input: claim checks 0.975 (tied with top models), HateCheck 98.2%, prompt-injection 87% (level with a GPT model), many public classification datasets 95–99%.
- Weaker on broad knowledge and fine distinctions: legal questions last of 12; 77-way intent routing 78.8% vs 84%; 8-way 83.8% vs ~90%.
- One broad question vs several narrow ones: 62.6% vs 95% on phishing emails.
- Scores swing by tens of points with task and wording. Always test on the user's data.
