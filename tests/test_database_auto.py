
import uuid

from src.crm.database import (
    create_tables,
    insert_lead,
    claim_event,
    find_existing_lead
)


def test_create_tables():
    create_tables()
    create_tables()


def test_duplicate_lead():

    create_tables()

    key = f"AUTO-TEST-{uuid.uuid4().hex}"
    email = f"{key.lower()}@example.com"

    lead_id_1 = insert_lead(
        key, "Test Customer", email, "9999999999", "Website"
    )

    lead_id_2 = insert_lead(
        key, "Test Customer", email, "9999999999", "Website"
    )

    assert lead_id_1 == lead_id_2


def test_find_existing_lead():

    key = f"AUTO-TEST-{uuid.uuid4().hex}"
    email = f"{key.lower()}@example.com"

    insert_lead(
        key, "Test Customer", email, None, "Website"
    )

    result = find_existing_lead(email=email)

    assert result is not None


def test_duplicate_event_protection():

    event_id = f"AUTO-EVENT-{uuid.uuid4().hex}"

    first_attempt = claim_event(event_id)
    second_attempt = claim_event(event_id)

    assert first_attempt is True
    assert second_attempt is False
