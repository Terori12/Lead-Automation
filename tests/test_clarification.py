
from src.crm.schemas import LeadQualification
from src.crm.clarification import (
    find_missing_fields,
    generate_questions
)


def test_find_missing_fields():
    qualification = LeadQualification(
        need="E-commerce website",
        budget_amount=200000,
        currency="INR",
        timeline="within four weeks",
        decision_maker=True,
        contact=None
    )

    missing = find_missing_fields(qualification)

    assert missing == ["contact"]


def test_generate_clarification_questions():
    missing_fields = ["contact", "budget_amount"]

    questions = generate_questions(missing_fields)

    assert len(questions) == 2
    assert "budget" in questions[0].lower()
    assert "email" in questions[1].lower()


def test_no_missing_fields():
    qualification = LeadQualification(
        need="E-commerce website",
        budget_amount=200000,
        currency="INR",
        timeline="within four weeks",
        decision_maker=True,
        contact="rahul@example.com"
    )

    missing = find_missing_fields(qualification)

    assert missing == []
