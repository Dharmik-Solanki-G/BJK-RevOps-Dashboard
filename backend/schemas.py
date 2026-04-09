from pydantic import BaseModel
from typing import Optional
from datetime import date


class PaymentInput(BaseModel):
    email: str
    amount_collected: float
    deal_value: float = 0
    payment_plan: str = ""
    product: str = ""
    date: str  # YYYY-MM-DD


class LeadOut(BaseModel):
    id: int
    email: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    source: Optional[str] = None
    stage: Optional[str] = None
    webinar_number: Optional[int] = None
    call_type: Optional[str] = None
    call_outcome: Optional[str] = None
    deal_value: Optional[float] = None
    cash_collected: Optional[float] = None
    product: Optional[str] = None

    class Config:
        from_attributes = True


class WebhookResponse(BaseModel):
    status: str = "ok"
