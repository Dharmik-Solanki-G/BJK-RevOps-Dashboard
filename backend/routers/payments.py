"""
Manual payment entry endpoint — for Easy Pay Direct (no API).
"""
import logging
from datetime import datetime, timezone, date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Lead, SalesDetail, PipelineEvent
from schemas import PaymentInput

router = APIRouter(prefix="/api", tags=["payments"])
logger = logging.getLogger(__name__)


@router.post("/payment")
def record_payment(payment: PaymentInput, db: Session = Depends(get_db)):
    """Record a manual payment from Easy Pay Direct."""
    email = payment.email.strip().lower()

    # Find lead
    lead = db.query(Lead).filter_by(email=email).first()
    if not lead:
        raise HTTPException(status_code=404, detail=f"No lead found with email: {email}")

    # Update lead
    if payment.amount_collected:
        current = float(lead.cash_collected or 0)
        lead.cash_collected = Decimal(str(current + payment.amount_collected))

    if payment.deal_value:
        lead.deal_value = Decimal(str(payment.deal_value))

    if payment.payment_plan:
        lead.payment_plan = payment.payment_plan

    if payment.product:
        lead.product = payment.product

    lead.stage = "closed_won"
    lead.closed_at = datetime.now(timezone.utc)
    lead.updated_at = datetime.now(timezone.utc)

    # Insert sales_detail record
    sale_date = None
    try:
        sale_date = date.fromisoformat(payment.date)
    except (ValueError, TypeError):
        sale_date = date.today()

    sale = SalesDetail(
        lead_id=lead.id,
        student_name=f"{lead.first_name or ''} {lead.last_name or ''}".strip(),
        email=email,
        cash_collected=Decimal(str(payment.amount_collected)),
        contract_value=Decimal(str(payment.deal_value)),
        outstanding=Decimal(str(max(0, payment.deal_value - payment.amount_collected))),
        payment_plan=payment.payment_plan,
        webinar_number=lead.webinar_number,
        source=lead.source,
        sale_date=sale_date,
        thirty_day_cash=Decimal(str(payment.amount_collected)),
    )
    db.add(sale)

    # Insert pipeline event
    event = PipelineEvent(
        lead_id=lead.id,
        event_type="payment_received",
        source_system="manual",
        event_data={
            "amount": payment.amount_collected,
            "deal_value": payment.deal_value,
            "product": payment.product,
        },
    )
    db.add(event)
    db.commit()

    logger.info(f"Payment recorded: {email} → ${payment.amount_collected}")

    return {
        "status": "ok",
        "lead": {
            "email": email,
            "cash_collected": float(lead.cash_collected or 0),
            "deal_value": float(lead.deal_value or 0),
            "stage": lead.stage,
        },
    }
