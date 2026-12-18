
from src.crm.qualifier import qualify_lead


message = """
I am the founder of a startup in Hyderabad.

We need an e-commerce website.

Our budget is 2 lakh INR.

We want to launch within four weeks.

I am the final decision-maker.
"""


result = qualify_lead(message)

print("\nAI QUALIFICATION RESULT")

print(result.model_dump())
