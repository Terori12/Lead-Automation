
import os
import json

from dotenv import load_dotenv
from openai import OpenAI
from src.crm.schemas import LeadQualification

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = OpenAI(
    api_key=api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)


def qualify_lead(customer_message):

    system_prompt = """
    You are an AI lead qualification assistant.

    Extract customer information accurately.

    Rules:

    1. NEED:
       Extract the service or product required.

    2. BUDGET:
       Convert the budget into a numeric amount.
       Example: 2 lakh = 200000.

    3. CURRENCY:
       Extract currency separately.
       Example: INR, USD, EUR.

    4. TIMELINE:
       Extract the expected project timeline.

    5. DECISION MAKER:
       Return true if the customer explicitly confirms
       they are responsible for the final decision.
       Return false if they explicitly say they are not.
       Otherwise return null.

    6. COMPANY:
       Extract the actual company name if provided.
       Do not use "startup" as a company name.

    7. LOCATION:
       Extract the stated location.

    8. CONTACT:
       Extract email or phone number if provided.

    9. EVIDENCE:
       Return evidence as a LIST of strings.
       Each string should be an exact excerpt
       supporting an extracted field.

       Example:
       [
           "We need an e-commerce website.",
           "Our budget is 2 lakh INR."
       ]

       Never return evidence as a dictionary.

    IMPORTANT:
    - Never invent information.
    - Use null for missing values.
    - Return valid JSON only.

    Return these fields:
    need, budget_amount, currency, timeline,
    decision_maker, company, location, contact, evidence.
    """

    response = client.chat.completions.create(

        model="gemini-flash-latest",

        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": customer_message
            }
        ],

        response_format={"type": "json_object"},

        temperature=0
    )

    output = response.choices[0].message.content

    if not output:
        raise ValueError("Gemini returned an empty response")

    # Convert JSON into Python dictionary
    data = json.loads(output)

    # Validate evidence format
    if isinstance(data.get("evidence"), dict):
        data["evidence"] = list(data["evidence"].values())

    elif not isinstance(data.get("evidence"), list):
        data["evidence"] = []

    # Validate using Pydantic
    qualification = LeadQualification.model_validate(data)

    return qualification
