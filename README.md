# AI-Powered Lead Automation System

A Python prototype for AI-assisted lead intake: Gemini extracts customer details, Pydantic validates the structure, Python rules identify missing information and score the lead, safety rules route selected cases, and SQLite stores records.


## Verified prototype scope

- `main.py` orchestrates `process_lead(customer_message, lead_key, event_id)`.
- Gemini API integration through an OpenAI-compatible SDK endpoint.
- Pydantic lead schema; fields include need, budget, currency, timeline, decision-maker, company, location, contact and evidence.
- Missing-field detection and up to two clarification questions.
- Deterministic rule-based Hot/Warm/Cold scoring.
- Regex/pattern-based checks for selected opt-out, human-handover and prompt-injection patterns.
- SQLite tables for leads, activities, processed events, contact preferences, handover queue and safety events.
- Previously reported test run: **32 passed**. Integration tests mock Gemini; this does not prove live API reliability.

## Not verified as implemented (future work)

- Live Instagram/website webhook adapters.
- Reliable cross-channel person-level deduplication (the current `lead_key` is a temporary customer key).
- Actual email/WhatsApp follow-up delivery.
- Teams/Google Meet calendar booking.
- Production CRM dashboard, observability or staffed human-agent console.
- Assignment-required model/prompt comparison and measured evaluation metrics.

## Stack

Python, Gemini API, OpenAI-compatible Python SDK, Pydantic, SQLite, regex/rule-based logic and pytest.

## Repository layout

```text
README.md
.env.example
.gitignore
data/synthetic_leads_summary.csv
docs/{workflow.md,scoring_rubric.md,evaluation_report.md,mini_prd.md,reflection.md}
prompts/{README.md,qualification_v1.md}
schemas/lead_qualification.schema.json
evaluation/{README.md,evaluate_results.py}
demo/demo_runbook.md
```

Add the actual project files before public release, matching your real tree, for example `main.py`, `src/crm/{__init__.py,schemas.py,qualifier.py,clarification.py,scoring.py,database.py,safety.py}`, `tests/`, and `requirements.txt`.

## Setup

1. Use Python 3.11+ (the project was previously run on Python 3.13.2).
2. Create a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   macOS/Linux: `python3 -m venv .venv && source .venv/bin/activate`
3. Install the actual application dependencies: `python -m pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` and add your own `GEMINI_API_KEY`. Never commit `.env`.
5. Verify the model and endpoint configured in your current `src/crm/qualifier.py` before publishing.

## Run

From the repository root, with the application source installed:

```powershell
python -m main
python -m pytest -v
python -m pytest tests/test_scoring.py -v
```

`python -m tests.test_scoring` can exit silently when a test module only defines pytest test functions. Pytest discovers and runs those functions; use `python -m pytest ... -v`.

## Architecture

See [docs/workflow.md](docs/workflow.md). In short: source message → event claim → safety checks → Gemini extraction → Pydantic validation → clarification → deterministic score → SQLite persistence → routing/handover.

This is best described as a **modular AI-assisted workflow**, not a fully autonomous multi-agent platform. Gemini handles language understanding; deterministic Python code controls scoring, safety decisions and persistence.

## Assumptions

- Included dataset is synthetic.
- Source payloads can be simulated for a demo; do not claim live Instagram integration without evidence.
- Scoring is a transparent heuristic, not trained ML.
- Confidence is a completeness indicator based on five key fields, not a calibrated probability.
- Regex safety checks only detect known patterns and are not comprehensive security protection.
- `lead_key` is not robust person-level identity resolution.
- Follow-up delivery and calendar booking must not be claimed unless implemented and demonstrated.
- Dataset labels are provided, but model predictions and metrics must be generated before reporting accuracy.

## Evaluation and demo

See [docs/evaluation_report.md](docs/evaluation_report.md), [evaluation/README.md](evaluation/README.md), and [demo/demo_runbook.md](demo/demo_runbook.md). The CSV has 37 labelled scenario summaries but no full raw-message column. Do not claim a completed benchmark until actual predictions are generated. Do not invent accuracy, precision, recall, latency or cost values.

## Privacy and security

Use synthetic data publicly; keep secrets in environment variables; mask contact details in logs; enforce opt-out before outbound messaging; never commit `.env`, real customer messages or private databases; treat all customer text and model output as untrusted.

## AI-assistance disclosure

AI coding assistants were used as development support for explanation, debugging and documentation. Review every generated change against the source and update this statement to accurately describe your actual use. Be prepared to explain every design decision.

## Roadmap

Implement verified source adapters, robust cross-channel deduplication, approved outbound templates with opt-out/message caps, human handover acceptance tracking, bounded retry/error queue behaviour, measured evaluation, and observability.

Choose and add a license before making the repository public.
