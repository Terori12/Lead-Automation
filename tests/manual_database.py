
from src.crm.database import (
    create_tables,
    insert_lead,
    find_existing_lead,
    add_activity,
    claim_event,
    set_contact_opt_out,
    is_contact_opted_out,
    create_handover_request,
    record_safety_event
)


# 1. Create database tables
create_tables()
print("\nDatabase tables created successfully")


# 2. Insert a lead
lead_id = insert_lead(
    "LEAD001",
    "Rahul",
    "rahul@example.com",
    "9876543210",
    "Instagram"
)

print("\nLead ID:", lead_id)


# 3. Check duplicate lead
existing = find_existing_lead(
    "rahul@example.com"
)

print("Existing lead:", existing)


# 4. Add lead activity
add_activity(
    lead_id,
    "QUALIFICATION",
    "Lead information extracted successfully"
)

print("Activity recorded")


# 5. Test contact opt-out
set_contact_opt_out(
    "test@example.com",
    "Customer requested no further emails"
)

opted_out = is_contact_opted_out(
    "test@example.com"
)

print("\nOpted out:", opted_out)


# 6. Register a new event
event_id = "TEST-HANDOVER-002"

event_claimed = claim_event(event_id)

print("\nEvent claimed:", event_claimed)


# 7. Test human handover queue
if event_claimed:

    create_handover_request(
        event_id,
        "test@example.com",
        "Customer requested human assistance",
        "I want to speak to a human."
    )

    print("Human handover request recorded")


    # 8. Test safety event logging
    record_safety_event(
        event_id,
        "test@example.com",
        "human_handover",
        "Human Handover",
        "Customer requested human assistance"
    )

    print("Safety event recorded")

else:
    print("Event already processed. Skipping duplicate test.")


print("\nDATABASE TESTING COMPLETED")
