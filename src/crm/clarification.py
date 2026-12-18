
from src.crm.schemas import LeadQualification


# Fields required for lead qualification
IMPORTANT_FIELDS = [
    "need",
    "budget_amount",
    "timeline",
    "decision_maker",
    "contact"
]


# Check which fields are missing
def find_missing_fields(qualification):

    missing_fields = []

    for field in IMPORTANT_FIELDS:

        value = getattr(qualification, field)

        if value is None or value == "":
            missing_fields.append(field)

    return missing_fields


# Questions for collecting missing information
QUESTION_TEMPLATES = {

    "need": "Could you explain what service or product you need?",

    "budget_amount": "Could you share your approximate project budget?",

    "timeline": "When would you like to start or complete the project?",

    "decision_maker": "Are you responsible for making the final project decision?",

    "contact": "Could you share your preferred email address or phone number?"
}


# Decide which questions should be asked first
FIELD_PRIORITY = [
    "need",
    "budget_amount",
    "timeline",
    "contact",
    "decision_maker"
]


# Generate a maximum of two clarification questions
def generate_questions(missing_fields):

    questions = []

    for field in FIELD_PRIORITY:

        if field in missing_fields:

            questions.append(QUESTION_TEMPLATES[field])

        if len(questions) == 2:
            break

    return questions
