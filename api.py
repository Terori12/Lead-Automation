from fastapi import FastAPI
from pydantic import BaseModel
from src.crm.qualifier import qualify_lead

app = FastAPI(title="Lead Automation API")

class LeadRequest(BaseModel):
    lead_data: str

@app.get("/")
def home():
    return {
        "status": "Live",
        "message": "Lead Automation API is running. Visit /docs to test it."
    }

@app.post("/qualify")
def qualify_endpoint(request: LeadRequest):
    result = qualify_lead(request.lead_data)
    return result
