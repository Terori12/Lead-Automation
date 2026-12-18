# Assumptions and implementation notes

- The application entry point accepts text, `lead_key` and `event_id`; channel payload parsing is outside the current implementation.
- The `lead_key` is temporarily reused as `customer_key` for opt-out preferences. It must be a stable, verified identifier before production use.
- The qualification model schema allows only INR, USD or EUR as currency values and stores one `contact` string.
- The scoring budget bonus is INR-only at 100,000 or above. No currency conversion is performed.
- The source file `promts/qualification_prompt.text` is preserved in `prompts/qualification_prompt_original.text`, but `qualifier.py` uses its own inline system prompt.
- The `requirements.txt` in this clean package lists the packages needed for the visible runtime and tests. The uploaded archive had a non-standard `requirements.text/requirements` path.
- The uploaded archive also contained `.env`, `.git`, a SQLite database and Python cache artifacts. They are intentionally excluded from this public-ready package.
