
from pydantic import BaseModel, Field
from typing import Optional, Literal


class LeadQualification(BaseModel):

    need: Optional[str] = None

    budget_amount: Optional[float] = Field(
        default=None,
        ge=0
    )

    currency: Optional[Literal["INR", "USD", "EUR"]] = None

    timeline: Optional[str] = None

    decision_maker: Optional[bool] = None

    company: Optional[str] = None

    location: Optional[str] = None

    contact: Optional[str] = None
    evidence: list[str] = Field(
        default_factory=list
    )
