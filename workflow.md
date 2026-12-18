# Workflow architecture

```mermaid
flowchart TD
    A[Inbound enquiry text] --> B[main.py: process_lead]
    B --> C[Create SQLite tables]
    C --> D[Claim event_id]
    D -->|Already processed| DUP[Return Duplicate event ignored]
    D -->|New or retryable failed event| E[safety.py: regex checks]
    E -->|Opt-out| O[Save opt-out preference]
    O --> SE1[Record safety event]
    SE1 --> F1[Mark event opt_out / return Do Not Contact]
    E -->|Previously opted out| SE2[Record previous opt-out]
    SE2 --> F2[Mark event opt_out / return Do Not Contact]
    E -->|Human request| H[Record handover request]
    E -->|Prompt injection pattern| SR[Record security review in handover queue]
    H --> SE3[Record safety event]
    SR --> SE4[Record safety event]
    SE3 --> F3[Mark event human_handover]
    SE4 --> F4[Mark event security_review]
    E -->|Normal| G[qualifier.py: Gemini extraction]
    G --> I[Parse JSON]
    I --> J[Pydantic validation: schemas.py]
    G -->|API / parse / validation exception| ERR[Mark event failed; re-raise]
    J -->|Validation exception| ERR
    J --> K[clarification.py: find missing fields]
    K --> Q[Draft up to 2 clarification questions]
    K --> L[scoring.py: deterministic score]
    Q --> L
    L --> M[Calculate completeness ratio]
    M --> N{Any required fields missing?}
    N -->|Yes| NC[Status: Needs clarification]
    N -->|No| CAT[Status: Hot / Warm / Cold]
    NC --> DB[SQLite: insert/update lead]
    CAT --> DB
    DB --> ACT[Insert lead activity]
    ACT --> DONE[Mark event completed]
    DONE --> OUT[Return structured result]
```

## Implemented boundaries

- **Input/source:** `process_lead` accepts a plain text message plus `lead_key` and `event_id`. The repository contains synthetic website/Instagram payload examples, but there are no live channel adapters in the current code.
- **Safety:** opt-out, human-handover and selected prompt-injection patterns are checked before the LLM call.
- **AI extraction:** Gemini extracts facts; Python parses and validates the JSON.
- **Clarification:** up to two questions are generated for missing required fields. The current code returns the questions; it does not send them to the customer.
- **Scoring:** Python assigns points and a category. It does not use a trained classifier.
- **CRM:** SQLite stores lead qualification fields, activity, processed event status, preferences, handover requests and safety events.
- **Routing:** safety cases are persisted to the relevant tables. Hot/Warm/Cold are status labels returned by the function, not external workflows.
- **Failure:** exceptions mark the event `failed` and are re-raised. The code does not implement exponential backoff or a managed dead-letter queue.

## External systems shown as future work

Live Instagram/website webhooks, CRM SaaS sync, outbound email/DM, calendar booking, dashboards and staffed handover assignment are not implemented in this repository.
