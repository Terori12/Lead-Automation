
from src.crm.schemas import LeadQualification
from src.crm.scoring import score_lead, calculate_confidence


def test_hot_lead_scoring():
    data = LeadQualification(
        need="E-commerce website",
        budget_amount=200000,
        currency="INR",
        timeline="Next month",
        decision_maker=True,
        company="ABC Technologies",
        contact="rahul@example.com"
    )

    result = score_lead(data)

    assert result["score"] == 100
    assert result["category"] == "Hot"


def test_cold_lead_scoring():
    data = LeadQualification()

    result = score_lead(data)

    assert result["score"] == 0
    assert result["category"] == "Cold"


def test_confidence_calculation():
    data = LeadQualification(
        need="E-commerce website",
        budget_amount=200000,
        currency="INR",
        timeline="Next month",
        decision_maker=True
    )

    confidence = calculate_confidence(data)

    assert confidence == 0.8
