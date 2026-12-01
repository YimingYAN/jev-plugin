#!/usr/bin/env python3
"""Estimate Jev cost from volume, input size and question set.

Jev bills input tokens only: the state (read once per request) plus the text of
every question and option. Output is free.

Example:
  python3 estimate_cost.py --items-per-month 100000 --words-per-item 250 \
      --questions 4 --options-per-question 5

Token overheads per question/option are rough estimates calibrated against
jevhub.io's published per-1,000 figures; measure `usage.input_tokens` on a few
real requests and pass --tokens-per-item to replace the estimate.
"""
import argparse

PRICE_PER_M_TOKENS = 0.042  # USD, TypeSafe list price (Oct 2026)
TOKENS_PER_WORD = 1.33
TOKENS_PER_QUESTION = 20  # instructions text
TOKENS_PER_OPTION = 12    # option key + short description


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--items-per-month", type=float, required=True)
    p.add_argument("--words-per-item", type=float, default=200, help="words of state sent per item")
    p.add_argument("--questions", type=int, default=3, help="questions per request")
    p.add_argument("--options-per-question", type=float, default=4,
                   help="average Choice options or Score levels (use 2 for Noul)")
    p.add_argument("--requests-per-item", type=int, default=1,
                   help="1 if all questions are batched (recommended)")
    p.add_argument("--tokens-per-item", type=float, default=None,
                   help="measured input tokens per request; overrides the estimate")
    p.add_argument("--price", type=float, default=PRICE_PER_M_TOKENS, help="USD per 1M input tokens")
    a = p.parse_args()

    if a.tokens_per_item is not None:
        tokens = a.tokens_per_item
        detail = "measured"
    else:
        state = a.words_per_item * TOKENS_PER_WORD
        qs = a.questions * (TOKENS_PER_QUESTION + a.options_per_question * TOKENS_PER_OPTION)
        tokens = state + qs
        detail = f"state ≈ {state:,.0f} + questions ≈ {qs:,.0f}"

    tokens_per_item = tokens * a.requests_per_item
    cost_per_item = tokens_per_item * a.price / 1_000_000
    per_1000 = cost_per_item * 1000
    monthly = cost_per_item * a.items_per_month

    print(f"Input tokens per item:  {tokens_per_item:,.0f}  ({detail}"
          f"{'' if a.requests_per_item == 1 else f', x{a.requests_per_item} requests'})")
    print(f"Cost per 1,000 items:   {per_1000 * 100:.2f}¢  (${per_1000:.4f})")
    print(f"Monthly ({a.items_per_month:,.0f} items): ${monthly:,.2f}")
    print(f"Yearly:                 ${monthly * 12:,.2f}")
    if a.requests_per_item > 1:
        single = monthly / a.requests_per_item
        print(f"Batched into 1 request: ~${single:,.2f}/month (the state is read once)")
    print("List price only; check TypeSafe's current pricing.")


if __name__ == "__main__":
    main()
