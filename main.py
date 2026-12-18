
from src.crm.qualifier import qualify_lead
from src.crm.safety import detect_safety_intent

from src.crm.clarification import (
    find_missing_fields,
    generate_questions
)

from src.crm.scoring import (
    score_lead,
    calculate_confidence
)

from src.crm.database import (
    create_tables,
    insert_lead,
    add_activity,
    update_lead_qualification,
    claim_event,
    finish_event,
    set_contact_opt_out,
    is_contact_opted_out,
    create_handover_request,
    record_safety_event
)


def process_lead(customer_message, lead_key, event_id):

    create_tables()

    # 1. Check event idempotency
    if not claim_event(event_id):
        return {
            "status": "Duplicate event ignored",
            "event_id": event_id
        }

    lead_id = None

    # Use lead_key as the customer identifier for now
    customer_key = lead_key

    try:

        # 2. Detect safety-related requests BEFORE Gemini
        safety_result = detect_safety_intent(customer_message)

        # 3. Handle a new opt-out request
        if safety_result["intent"] == "opt_out":

            set_contact_opt_out(
                customer_key,
                "Customer requested no further communication"
            )

            record_safety_event(
                event_id,
                customer_key,
                safety_result["intent"],
                safety_result["route"],
                "Customer requested to opt out"
            )

            finish_event(event_id, None, "opt_out")

            return {
                "status": "Do Not Contact",
                "safety_result": safety_result
            }

        # 4. Check previously stored opt-out preference
        if is_contact_opted_out(customer_key):

            record_safety_event(
                event_id,
                customer_key,
                "previous_opt_out",
                "Do Not Contact",
                "Customer has a previously stored opt-out preference"
            )

            finish_event(event_id, None, "opt_out")

            return {
                "status": "Do Not Contact",
                "reason": "Customer previously opted out"
            }

        # 5. Handle human handover and prompt injection
        if safety_result["requires_human"]:

            intent = safety_result["intent"]
            route = safety_result["route"]

            # Record the safety event
            record_safety_event(
                event_id,
                customer_key,
                intent,
                route,
                "Message requires safety review or human attention"
            )

            # Add request to human review queue
            create_handover_request(
                event_id,
                customer_key,
                route,
                customer_message
            )

            finish_event(
                event_id,
                None,
                "security_review" if intent == "prompt_injection"
                else "human_handover"
            )

            if intent == "prompt_injection":
                status = "Security Review Required"
            else:
                status = "Human Handover Required"

            return {
                "status": status,
                "safety_result": safety_result
            }

        # 6. Normal AI qualification
        qualification = qualify_lead(customer_message)

        # 7. Find missing information
        missing_fields = find_missing_fields(qualification)

        # 8. Generate clarification questions
        questions = generate_questions(missing_fields)

        # 9. Calculate lead score
        score_result = score_lead(qualification)

        # 10. Calculate information completeness
        confidence = calculate_confidence(qualification)

        # 11. Decide lead status
        if missing_fields:
            status = "Needs clarification"
        else:
            status = score_result["category"]

        # 12. Insert basic lead record
        lead_id = insert_lead(
            lead_key=lead_key,
            name=None,
            email=None,
            phone=None,
            source="manual_test"
        )

        # 13. Update lead qualification
        update_lead_qualification(
            lead_id,
            qualification,
            score_result,
            confidence,
            status
        )

        # 14. Record activity
        add_activity(
            lead_id,
            "Lead qualified",
            f"Score: {score_result['score']}, "
            f"Category: {score_result['category']}, "
            f"Status: {status}"
        )

        # 15. Mark event completed
        finish_event(event_id, lead_id, "completed")

        return {
            "lead_id": lead_id,
            "qualification": qualification.model_dump(),
            "missing_fields": missing_fields,
            "clarification_questions": questions,
            "score": score_result,
            "confidence": confidence,
            "status": status
        }

    except Exception:
        finish_event(event_id, lead_id, "failed")
        raise


if __name__ == "__main__":

    message = """
    Mujhe ek ecommerce website chahiye.
    Budget 2 lakh INR hai.
    Project ek month ke andar complete hona chahiye.
    """

    result = process_lead(
        customer_message=message,
        lead_key="DEMO-LEAD-HINGLISH-001",
        event_id="HINGLISH-TEST-001"
)

    print("\nCOMPLETE LEAD AUTOMATION RESULT")

    for key, value in result.items():
        print(f"\n{key}:")
        print(value)