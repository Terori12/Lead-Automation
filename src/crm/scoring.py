
# STEP 1: Lead scoring

def score_lead(data):

    score = 0

    signals = []

    if data.need:

        score += 25

        signals.append(
            "Clear service requirement"
        )

    if (
        data.budget_amount is not None
        and data.budget_amount >= 100000
        and data.currency == "INR"
    ):

        score += 25

        signals.append(
            "Budget meets assumed threshold"
        )

    if data.timeline:

        score += 20

        signals.append(
            "Timeline provided"
        )

    if data.decision_maker is True:

        score += 15

        signals.append(
            "Decision maker identified"
        )

    if data.contact:

        score += 10

        signals.append(
            "Contact information available"
        )

    if data.company:

        score += 5

        signals.append(
            "Company information available"
        )

    if score >= 75:

        category = "Hot"

    elif score >= 40:

        category = "Warm"

    else:

        category = "Cold"

    return {
        "score": score,
        "category": category,
        "signals": signals
    }


# STEP 2: Confidence calculation

def calculate_confidence(data):

    fields = [

        data.need,
        data.budget_amount,
        data.timeline,
        data.decision_maker,
        data.contact

    ]

    available = sum(

        value is not None

        for value in fields

    )

    return round(
        available / len(fields),
        2
    )
