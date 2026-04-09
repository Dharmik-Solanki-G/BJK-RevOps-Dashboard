"""
Webhook receivers for ClickFunnels, ManyChat, and Calendly.
All webhooks return 200 immediately.
Uses ORM-level upsert for cross-DB compatibility (SQLite local / PostgreSQL prod).
"""
import re
import logging
from datetime import datetime, timezone
from fastapi import APIRouter, Request, Depends
from sqlalchemy.orm import Session

from database import get_db
from models import Lead, PipelineEvent

router = APIRouter(prefix="/webhooks", tags=["webhooks"])
logger = logging.getLogger(__name__)

# Track last-seen timestamps for health monitoring
_last_seen = {
    "clickfunnels": None,
    "manychat": None,
    "calendly": None,
}


def get_last_seen():
    return _last_seen.copy()


def _parse_webinar_number(name: str) -> int:
    """Extract webinar number from name like 'AI Webinar 3 - 4/1/26 Registrant'."""
    if not name:
        return None
    match = re.search(r'AI Webinar (\d+)', name or '')
    if match:
        return int(match.group(1))
    return None


def _upsert_lead(db: Session, email: str, defaults: dict, updates: dict) -> Lead:
    """
    Cross-compatible upsert: find by email, update if exists, insert if not.
    `defaults` = fields to set on INSERT only.
    `updates` = fields to always update.
    """
    lead = db.query(Lead).filter_by(email=email).first()
    if lead:
        for key, val in updates.items():
            if val is not None:
                setattr(lead, key, val)
        lead.updated_at = datetime.now(timezone.utc)
    else:
        merged = {**defaults, **updates, "email": email}
        lead = Lead(**merged)
        db.add(lead)
    db.flush()
    return lead


# ─────────────────────────────────────────────
# POST /webhooks/clickfunnels
# ─────────────────────────────────────────────
@router.post("/clickfunnels")
async def clickfunnels_webhook(request: Request, db: Session = Depends(get_db)):
    """Receive ClickFunnels opt-in webhook."""
    try:
        payload = await request.json()
    except Exception:
        payload = dict(await request.form())

    _last_seen["clickfunnels"] = datetime.now(timezone.utc).isoformat()

    email = payload.get("contact[email]") or payload.get("email")
    if not email:
        return {"status": "ok", "message": "no email"}

    email = email.strip().lower()
    first_name = payload.get("contact[first_name]") or payload.get("first_name")
    last_name = payload.get("contact[last_name]") or payload.get("last_name")
    phone = payload.get("contact[phone]") or payload.get("phone")
    cf_contact_id = str(payload.get("contact[id]") or payload.get("id", ""))
    funnel_id = str(payload.get("funnel_id", ""))
    sms_optin = str(payload.get("sms_optin", "No")).lower() == "yes"
    utm_source = payload.get("utm_source")
    utm_campaign = payload.get("utm_campaign")
    utm_adset = payload.get("utm_adset") or payload.get("adset_name")
    utm_ad = payload.get("utm_ad") or payload.get("ad_name")

    source = "paid_fb" if funnel_id == "13646890" else "organic_ig"
    funnel_step_name = payload.get("funnel_step_name", "")
    webinar_number = _parse_webinar_number(funnel_step_name)

    lead = _upsert_lead(
        db, email,
        defaults={
            "first_name": first_name,
            "last_name": last_name,
            "phone": phone,
            "source": source,
            "stage": "opted_in",
            "webinar_number": webinar_number,
            "opted_in_at": datetime.now(timezone.utc),
        },
        updates={
            "cf_contact_id": cf_contact_id,
            "sms_optin": sms_optin,
            "utm_source": utm_source,
            "utm_campaign": utm_campaign,
            "utm_adset": utm_adset,
            "utm_ad": utm_ad,
        },
    )

    event = PipelineEvent(
        lead_id=lead.id,
        event_type="opt_in",
        source_system="clickfunnels",
        event_data={"funnel_id": funnel_id, "funnel_step_name": funnel_step_name},
    )
    db.add(event)
    db.commit()

    logger.info(f"CF webhook: {email} → {source}")
    return {"status": "ok"}


# ─────────────────────────────────────────────
# POST /webhooks/manychat
# ─────────────────────────────────────────────
@router.post("/manychat")
async def manychat_webhook(request: Request, db: Session = Depends(get_db)):
    """Receive ManyChat subscriber webhook."""
    try:
        payload = await request.json()
    except Exception:
        payload = dict(await request.form())

    _last_seen["manychat"] = datetime.now(timezone.utc).isoformat()

    subscriber = payload.get("subscriber", {})
    email = payload.get("email") or subscriber.get("email")
    first_name = payload.get("first_name") or subscriber.get("first_name")
    last_name = payload.get("last_name") or subscriber.get("last_name")
    manychat_id = str(payload.get("id") or subscriber.get("id", ""))
    phone = payload.get("phone") or subscriber.get("phone")

    if not email:
        email = f"manychat_{manychat_id}@placeholder.bjku"

    email = email.strip().lower()

    lead = _upsert_lead(
        db, email,
        defaults={
            "first_name": first_name,
            "last_name": last_name,
            "phone": phone,
            "source": "organic_ig",
            "stage": "opted_in",
            "opted_in_at": datetime.now(timezone.utc),
        },
        updates={
            "manychat_id": manychat_id,
        },
    )

    event = PipelineEvent(
        lead_id=lead.id,
        event_type="opt_in",
        source_system="manychat",
        event_data={"manychat_id": manychat_id},
    )
    db.add(event)
    db.commit()

    logger.info(f"ManyChat webhook: {email}")
    return {"status": "ok"}


# ─────────────────────────────────────────────
# POST /webhooks/calendly
# ─────────────────────────────────────────────
@router.post("/calendly")
async def calendly_webhook(request: Request, db: Session = Depends(get_db)):
    """Receive Calendly invitee.created / invitee.canceled webhook."""
    payload = await request.json()

    _last_seen["calendly"] = datetime.now(timezone.utc).isoformat()

    event_type = payload.get("event")
    invitee = payload.get("payload", {})
    email = invitee.get("email", "").strip().lower()
    name = invitee.get("name", "")
    scheduled_time = invitee.get("event", {}).get("start_time")
    call_type_name = invitee.get("event_type", {}).get("name", "")

    if not email:
        return {"status": "ok", "message": "no email"}

    call_type_map = {
        "Strategy Session": "strategy",
        "Amazon": "amazon",
        "Amazon re book": "rebook_amazon",
        "Ai organic": "ai_organic",
        "Ai ads": "ai_ads",
        "Ai rebook": "rebook_ai",
    }
    call_type = call_type_map.get(call_type_name, "strategy")

    name_parts = name.split(" ", 1) if name else ["", ""]
    first_name = name_parts[0]
    last_name = name_parts[1] if len(name_parts) > 1 else ""

    if event_type == "invitee.created":
        lead = _upsert_lead(
            db, email,
            defaults={
                "first_name": first_name,
                "last_name": last_name,
                "source": "organic_ig",
            },
            updates={
                "stage": "booked",
                "booked_at": datetime.now(timezone.utc),
                "call_scheduled_for": scheduled_time,
                "call_type": call_type,
            },
        )

        event = PipelineEvent(
            lead_id=lead.id,
            event_type="call_booked",
            source_system="calendly",
            event_data={"call_type": call_type, "scheduled_time": scheduled_time},
        )
        db.add(event)
        db.commit()
        logger.info(f"Calendly booked: {email} → {call_type}")

    elif event_type == "invitee.canceled":
        lead = db.query(Lead).filter_by(email=email).first()
        if lead:
            lead.stage = "opted_in"
            lead.call_scheduled_for = None
            lead.updated_at = datetime.now(timezone.utc)

            event = PipelineEvent(
                lead_id=lead.id,
                event_type="call_canceled",
                source_system="calendly",
                event_data={"original_time": scheduled_time},
            )
            db.add(event)
            db.commit()
        logger.info(f"Calendly canceled: {email}")

    return {"status": "ok"}
