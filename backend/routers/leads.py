"""
Leads API — paginated leads list with filters.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db
from models import Lead

router = APIRouter(prefix="/api", tags=["leads"])


@router.get("/leads")
def get_leads(
    source: str = Query(None),
    stage: str = Query(None),
    webinar: int = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    """Paginated leads list with optional filters."""
    query = db.query(Lead)

    if source:
        query = query.filter(Lead.source == source)
    if stage:
        query = query.filter(Lead.stage == stage)
    if webinar:
        query = query.filter(Lead.webinar_number == webinar)

    total = query.count()
    leads = query.order_by(Lead.created_at.desc()).offset((page - 1) * limit).limit(limit).all()

    return {
        "total": total,
        "page": page,
        "limit": limit,
        "leads": [
            {
                "id": l.id,
                "email": l.email,
                "first_name": l.first_name,
                "last_name": l.last_name,
                "phone": l.phone,
                "source": l.source,
                "stage": l.stage,
                "webinar_number": l.webinar_number,
                "call_type": l.call_type,
                "call_outcome": l.call_outcome,
                "deal_value": float(l.deal_value) if l.deal_value else None,
                "cash_collected": float(l.cash_collected) if l.cash_collected else None,
                "product": l.product,
                "opted_in_at": l.opted_in_at.isoformat() if l.opted_in_at else None,
                "booked_at": l.booked_at.isoformat() if l.booked_at else None,
                "created_at": l.created_at.isoformat() if l.created_at else None,
            }
            for l in leads
        ],
    }


@router.get("/funnel")
def get_funnel(source: str = Query(None), db: Session = Depends(get_db)):
    """Funnel counts by source."""
    stages = ["opted_in", "qualified", "booked", "showed", "no_show", "closed_won", "closed_lost", "follow_up"]
    result = {}

    sources = [source] if source else ["paid_fb", "organic_ig", "organic_email", "manual"]

    for src in sources:
        counts = {}
        for stage in stages:
            if stage == "opted_in":
                # All leads start here
                count = db.query(func.count(Lead.id)).filter(Lead.source == src).scalar() or 0
            else:
                count = db.query(func.count(Lead.id)).filter(
                    Lead.source == src, Lead.stage == stage
                ).scalar() or 0
            counts[stage] = count
        result[src] = counts

    return result


@router.get("/webinar-stats")
def get_webinar_stats(db: Session = Depends(get_db)):
    """All webinar rows."""
    from models import WebinarStats
    rows = db.query(WebinarStats).order_by(WebinarStats.webinar_number).all()
    return [
        {
            "webinar_number": w.webinar_number,
            "webinar_date": w.webinar_date.isoformat() if w.webinar_date else None,
            "ad_spend": float(w.ad_spend) if w.ad_spend else 0,
            "paid_regs": w.paid_regs or 0,
            "organic_regs": w.organic_regs or 0,
            "total_regs": w.total_regs or 0,
            "live_attendees_5min": w.live_attendees_5min or 0,
            "peak_viewers": w.peak_viewers or 0,
            "booked_calls": w.booked_calls or 0,
            "sales": w.sales or 0,
            "cash_collected": float(w.cash_collected) if w.cash_collected else 0,
            "contract_value": float(w.contract_value) if w.contract_value else 0,
            "show_up_rate": float(w.show_up_rate) if w.show_up_rate else 0,
            "booking_rate": float(w.booking_rate) if w.booking_rate else 0,
            "roas_cash": float(w.roas_cash) if w.roas_cash else 0,
            "roas_contract": float(w.roas_contract) if w.roas_contract else 0,
        }
        for w in rows
    ]


@router.get("/sales")
def get_sales(db: Session = Depends(get_db)):
    """All sales detail rows."""
    from models import SalesDetail
    rows = db.query(SalesDetail).order_by(SalesDetail.sale_date.desc()).all()
    return [
        {
            "student_name": s.student_name,
            "email": s.email,
            "cash_collected": float(s.cash_collected) if s.cash_collected else 0,
            "contract_value": float(s.contract_value) if s.contract_value else 0,
            "outstanding": float(s.outstanding) if s.outstanding else 0,
            "payment_plan": s.payment_plan,
            "webinar_number": s.webinar_number,
            "source": s.source,
            "sale_date": s.sale_date.isoformat() if s.sale_date else None,
        }
        for s in rows
    ]
