"""
Dashboard API — main data endpoint and payment entry.
"""
import logging
from datetime import datetime, timezone, timedelta, date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, case, and_, or_

from database import get_db
from models import Lead, WebinarStats, SalesDetail, DailyAudit, PipelineEvent
from schemas import PaymentInput
from routers.webhooks import get_last_seen

router = APIRouter(prefix="/api", tags=["dashboard"])
logger = logging.getLogger(__name__)


def _get_week_bounds():
    """Return Monday 00:00 and Sunday 23:59:59 EST for the current week."""
    # Work in UTC-5 (EST) approximation
    now = datetime.now(timezone.utc)
    est_offset = timezone(timedelta(hours=-5))
    now_est = now.astimezone(est_offset)

    # Monday of this week
    monday = now_est - timedelta(days=now_est.weekday())
    monday = monday.replace(hour=0, minute=0, second=0, microsecond=0)

    # Sunday end
    sunday = monday + timedelta(days=6, hours=23, minutes=59, seconds=59)

    return monday, sunday


def _safe_float(val):
    """Convert Decimal/None to float for JSON serialization."""
    if val is None:
        return 0.0
    return float(val)


def _safe_int(val):
    if val is None:
        return 0
    return int(val)


@router.get("/dashboard")
def get_dashboard(db: Session = Depends(get_db)):
    """Main dashboard payload — all KPIs computed from live data."""
    monday, sunday = _get_week_bounds()
    today = date.today()

    # ── KPIs ──
    opted_in_today = db.query(func.count(Lead.id)).filter(
        func.date(Lead.opted_in_at) == today
    ).scalar() or 0

    booked_this_week = db.query(func.count(Lead.id)).filter(
        Lead.booked_at >= monday,
        Lead.booked_at <= sunday,
    ).scalar() or 0

    # Show-up rate this week
    showed_count = db.query(func.count(Lead.id)).filter(
        Lead.stage == "showed",
        Lead.call_scheduled_for >= monday,
        Lead.call_scheduled_for <= sunday,
    ).scalar() or 0

    no_show_count = db.query(func.count(Lead.id)).filter(
        Lead.stage == "no_show",
        Lead.call_scheduled_for >= monday,
        Lead.call_scheduled_for <= sunday,
    ).scalar() or 0

    show_denominator = showed_count + no_show_count
    show_up_rate = (showed_count / show_denominator * 100) if show_denominator > 0 else 0.0

    cash_this_week = db.query(func.sum(SalesDetail.cash_collected)).filter(
        SalesDetail.sale_date >= monday.date(),
        SalesDetail.sale_date <= sunday.date(),
    ).scalar() or 0

    kpis = {
        "opted_in_today": _safe_int(opted_in_today),
        "booked_this_week": _safe_int(booked_this_week),
        "show_up_rate_this_week": round(_safe_float(show_up_rate), 1),
        "cash_collected_this_week": _safe_float(cash_this_week),
    }

    # ── Funnel by source ──
    funnel = {}
    for source in ["paid_fb", "organic_ig"]:
        stages = {}
        for stage in ["opted_in", "qualified", "booked", "showed", "closed_won"]:
            if stage == "opted_in":
                # Count all leads from this source (all start as opted_in)
                count = db.query(func.count(Lead.id)).filter(
                    Lead.source == source,
                ).scalar() or 0
            else:
                count = db.query(func.count(Lead.id)).filter(
                    Lead.source == source,
                    Lead.stage == stage,
                ).scalar() or 0
            stages[stage] = _safe_int(count)
        funnel[source] = stages

    # ── Webinar stats ──
    webinar_rows = db.query(WebinarStats).order_by(WebinarStats.webinar_number).all()
    webinar_stats = []
    for w in webinar_rows:
        webinar_stats.append({
            "webinar_number": w.webinar_number,
            "webinar_date": w.webinar_date.isoformat() if w.webinar_date else None,
            "ad_spend": _safe_float(w.ad_spend),
            "paid_regs": _safe_int(w.paid_regs),
            "organic_regs": _safe_int(w.organic_regs),
            "total_regs": _safe_int(w.total_regs),
            "live_attendees_5min": _safe_int(w.live_attendees_5min),
            "peak_viewers": _safe_int(w.peak_viewers),
            "pitch_count": _safe_int(w.pitch_count),
            "booked_calls": _safe_int(w.booked_calls),
            "sales": _safe_int(w.sales),
            "cash_collected": _safe_float(w.cash_collected),
            "contract_value": _safe_float(w.contract_value),
            "show_up_rate": _safe_float(w.show_up_rate),
            "booking_rate": _safe_float(w.booking_rate),
            "pitch_to_calls_rate": _safe_float(w.pitch_to_calls_rate),
            "retention_rate": _safe_float(w.retention_rate),
            "roas_cash": _safe_float(w.roas_cash),
            "roas_contract": _safe_float(w.roas_contract),
        })

    # ── Sales detail ──
    sales_rows = db.query(SalesDetail).order_by(SalesDetail.sale_date.desc()).all()
    sales_detail = []
    for s in sales_rows:
        sales_detail.append({
            "student_name": s.student_name,
            "email": s.email,
            "cash_collected": _safe_float(s.cash_collected),
            "contract_value": _safe_float(s.contract_value),
            "outstanding": _safe_float(s.outstanding),
            "payment_plan": s.payment_plan,
            "webinar_number": s.webinar_number,
            "source": s.source,
            "sale_date": s.sale_date.isoformat() if s.sale_date else None,
        })

    # ── System health ──
    last_seen = get_last_seen()

    alerts = []
    # Check for stale webhooks (no CF webhook in >2 hours during business hours)
    now_utc = datetime.now(timezone.utc)
    if last_seen["clickfunnels"]:
        cf_time = datetime.fromisoformat(last_seen["clickfunnels"])
        if (now_utc - cf_time).total_seconds() > 7200:  # 2 hours
            alerts.append("ClickFunnels webhook not received in >2 hours")

    # Check for stuck leads
    stuck = db.query(func.count(Lead.id)).filter(
        Lead.stage == "booked",
        Lead.call_scheduled_for < now_utc - timedelta(hours=2),
        Lead.call_outcome.is_(None),
    ).scalar() or 0
    if stuck > 0:
        alerts.append(f"{stuck} lead(s) stuck in 'booked' with overdue calls")

    # Check for leads missing source
    no_source = db.query(func.count(Lead.id)).filter(
        Lead.source.is_(None),
    ).scalar() or 0
    if no_source > 0:
        alerts.append(f"{no_source} lead(s) missing source tag")

    system_health = {
        "cf_webhook_last_seen": last_seen.get("clickfunnels"),
        "manychat_webhook_last_seen": last_seen.get("manychat"),
        "calendly_webhook_last_seen": last_seen.get("calendly"),
        "alerts": alerts,
    }

    # ── Totals ──
    total_leads = db.query(func.count(Lead.id)).scalar() or 0
    total_paid_fb = db.query(func.count(Lead.id)).filter(Lead.source == "paid_fb").scalar() or 0
    total_organic_ig = db.query(func.count(Lead.id)).filter(Lead.source == "organic_ig").scalar() or 0
    total_cash = db.query(func.sum(SalesDetail.cash_collected)).scalar() or 0
    total_contract = db.query(func.sum(SalesDetail.contract_value)).scalar() or 0

    totals = {
        "total_leads": _safe_int(total_leads),
        "total_paid_fb": _safe_int(total_paid_fb),
        "total_organic_ig": _safe_int(total_organic_ig),
        "total_cash_collected": _safe_float(total_cash),
        "total_contract_value": _safe_float(total_contract),
    }

    return {
        "kpis": kpis,
        "funnel": funnel,
        "webinar_stats": webinar_stats,
        "sales_detail": sales_detail,
        "system_health": system_health,
        "totals": totals,
    }


@router.get("/health")
def health_check():
    """Simple health check."""
    return {"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()}
