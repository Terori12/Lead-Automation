# Mini PRD – AI Lead Automation

**Version:** 1.1 | **Status:** Prototype description and next-step requirements

## 1. Problem and objective

A technology-services business may receive enquiries through a website or social channels. Manually reading messages, identifying project requirements, deciding what information is missing and entering details into a tracker can be repetitive.

This prototype demonstrates a local workflow that uses Gemini to extract facts from a text enquiry, validates the result, drafts clarification questions, applies a fixed scoring rubric, checks selected safety intents and stores records in SQLite.

## 2. Users

- **Sales representative:** reviews the extracted enquiry and decides on the next sales action.
- **Sales manager/owner:** reviews priority categories and adjusts scoring policy.
- **Human support/operations:** handles opt-outs, complaints, legal or data deletion requests, explicit human requests and security-review cases.
- **Developer/administrator:** maintains API credentials, prompt, schema, database and evaluation process.

## 3. Current user journey

1. A caller passes a plain text message, `lead_key` and `event_id` to `process_lead`.
2. The event ID is claimed in SQLite to avoid reprocessing the same event.
3. Regex rules check selected opt-out, human-handover and prompt-injection phrases before the LLM call.
4. Gemini extracts the qualification fields.
5. Pydantic validates the returned fields.
6. Missing required information is identified and up to two clarification questions are prepared.
7. Python calculates a rule-based score and a five-field completeness ratio.
8. A lead and activity record are written to SQLite; the event is marked completed.
9. If an exception occurs, the event is marked failed and the exception is raised.

## 4. Automated versus human-owned

| Automated in current code | Human-owned / not implemented |
|---|---|
| Extract qualification facts with Gemini | Confirm extraction correctness for important deals |
| Validate fields with Pydantic | Resolve ambiguous or disputed information |
| Detect missing fields and draft questions | Send questions and continue the conversation |
| Calculate Hot/Warm/Cold score | Decide commercial priority and negotiate |
| Match selected safety phrases | Handle complex complaints, legal matters and edge cases |
| Save opt-out, handover and safety records | Staff and manage the human queue |
| Store leads, activities and event states in SQLite | Connect to a production CRM and manage ownership |
| Return a status and clarification questions | Send follow-ups or book calendar meetings |

## 5. Success metrics for a future pilot

These are proposed measures, not current results:

| Metric | Definition |
|---|---|
| Speed-to-lead | Median and p95 from inbound event receipt to first valid action |
| Hot-lead recall | Expected Hot cases correctly classified Hot / all expected Hot cases |
| Hot precision | Correct Hot predictions / all Hot predictions |
| Extraction accuracy | Correctly extracted fields / evaluated fields |
| Routing correctness | Cases assigned the expected route / evaluated cases |
| Handover acceptance rate | Human handovers accepted / handovers submitted |
| Clarification completion | Clarification cases where the customer later supplies required fields |
| Duplicate suppression correctness | Duplicate events safely ignored / duplicate events tested |
| Opt-out compliance | Messages sent after opt-out; target is zero once outbound delivery exists |
| Reliability | Successful runs / valid processing attempts, split by API and database failures |

Collect a baseline before claiming improvement. Handover acceptance and speed-to-lead require integrations and operational timestamps that the current prototype does not provide.

## 6. Risks and mitigations

- **Incorrect extraction:** retain evidence, use null for unknown values, validate schema and review important leads.
- **Prompt injection:** treat customer text as untrusted; keep scoring and routing in Python; expand adversarial tests. Regex checks are not comprehensive.
- **False Hot/Cold classifications:** measure class precision/recall and review false negatives; do not treat heuristic scores as predictions of revenue.
- **Currency mismatch:** current budget points apply only to INR; define conversion policy before supporting cross-currency comparisons.
- **Duplicate identity:** event idempotency is not cross-channel person matching; define verified identity keys before merging people.
- **Privacy:** use synthetic examples, minimise stored personal data, protect API credentials and define retention/access controls.
- **Provider failure/rate limits:** add timeout, bounded retry/backoff and operational fallback; current exceptions mark the event failed and propagate.
- **Unsafe automated promises:** keep actual sending and booking under approved business rules and human review until integrations are tested.

## 7. Out of scope for current prototype

Live Instagram/web form ingestion, CRM SaaS sync, outbound email/DM, calendar availability and booking, dashboard, staffed handover assignment, message caps and production monitoring.
