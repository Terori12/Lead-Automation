# Scoring rubric

## Purpose

The implementation uses a transparent, deterministic Python heuristic to prioritise an enquiry. It is not a trained ML model, a revenue prediction, or a probability of conversion.

| Signal | Points | Exact implementation rule |
|---|---:|---|
| Need | +25 | `data.need` is truthy |
| Budget | +25 | `budget_amount >= 100000` **and** `currency == "INR"` |
| Timeline | +20 | `data.timeline` is truthy |
| Decision-maker | +15 | `data.decision_maker is True` |
| Contact | +10 | `data.contact` is truthy |
| Company | +5 | `data.company` is truthy |
| **Maximum** | **100** | Sum of applicable points |

## Categories

| Category | Score range |
|---|---:|
| Hot | 75–100 |
| Warm | 40–74 |
| Cold | 0–39 |

## Example

A lead has a clear need (+25), INR budget of ₹200,000 (+25), timeline (+20), decision-maker confirmed (+15), but no contact or company (+0 +0).

Total = 85, so the category is **Hot**.

## Clarification and confidence

The five fields required by `clarification.py` are `need`, `budget_amount`, `timeline`, `decision_maker`, and `contact`. Up to two questions are returned in this priority order: need, budget, timeline, contact, decision-maker.

`calculate_confidence` counts how many of those five fields are not `None` and divides by five. It is a completeness ratio, not calibrated model confidence. Note that `False` counts as present for decision-maker.

## Safety precedence and limitations

- The safety checks in `main.py` run before Gemini and before scoring.
- Opt-out, previously stored opt-out, human requests and matched prompt-injection patterns exit the normal scoring path.
- The INR threshold is currency-specific. USD/EUR budgets do not receive the budget points; there is no FX conversion.
- The rubric is hand-designed. Weights and thresholds need validation against representative labelled cases and sales outcomes.
- The current code returns Hot/Warm/Cold as a status. It does not trigger actual meeting booking, message delivery or nurture campaigns.
