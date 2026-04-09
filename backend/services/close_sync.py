"""
Close.io sync service — polls opportunities every 60 minutes.
Gracefully skips if API key is PLACEHOLDER.
"""
import os
import logging
from datetime import datetime, timezone

import httpx
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Lead, PipelineEvent

logger = logging.getLogger(__name__)

CLOSE_API_KEY = os.getenv("CLOSE_API_KEY", "")
BASE_URL = "https://api.close.com/api/v1"


def _is_configured():
    return CLOSE_API_KEY and "PLACEHOLDER" not in CLOSE_API_KEY


def sync_close_io():
    """Poll Close.io for opportunity updates and sync to our DB."""
    if not _is_configured():
        logger.warning("Close.io API key not configured — skipping sync")
        return

    session = SessionLocal()
    try:
        pipeline_ids = [
            os.getenv("CLOSE_PIPELINE_AI"),
            os.getenv("CLOSE_PIPELINE_AMAZON"),
        ]

        for pipeline_id in pipeline_ids:
            if not pipeline_id or "PLACEHOLDER" in pipeline_id:
                continue

            try:
                resp = httpx.get(
                    f"{BASE_URL}/opportunity/",
                    auth=(CLOSE_API_KEY, ""),
                    params={"pipeline_id": pipeline_id, "_limit": 100},
                    timeout=30,
                )
                resp.raise_for_status()
            except Exception as e:
                logger.error(f"Close.io API error for pipeline {pipeline_id}: {e}")
                continue

            for opp in resp.json().get("data", []):
                try:
                    _process_opportunity(session, opp)
                except Exception as e:
                    logger.error(f"Error processing opportunity {opp.get('id')}: {e}")
                    session.rollback()

        session.commit()
        logger.info("Close.io sync completed")

    except Exception as e:
        logger.error(f"Close.io sync failed: {e}")
        session.rollback()
    finally:
        session.close()


def _process_opportunity(session: Session, opp: dict):
    """Process a single Close.io opportunity."""
    lead_id_close = opp.get("lead_id")
    if not lead_id_close:
        return

    # Get the lead's contact email
    try:
        contact_resp = httpx.get(
            f"{BASE_URL}/lead/{lead_id_close}/",
            auth=(CLOSE_API_KEY, ""),
            timeout=30,
        )
        contact_resp.raise_for_status()
    except Exception as e:
        logger.error(f"Failed to fetch Close lead {lead_id_close}: {e}")
        return

    contacts = contact_resp.json().get("contacts", [])
    if not contacts:
        return

    emails = contacts[0].get("emails", [])
    if not emails:
        return

    email = emails[0].get("email", "").strip().lower()
    if not email:
        return

    # Map Close.io status to our stage
    status_label = opp.get("status_label", "").lower()
    stage_map = {
        "won": "closed_won",
        "lost": "closed_lost",
        "active": "booked",
    }
    our_stage = stage_map.get(status_label)
    if not our_stage:
        return

    # Parse deal value
    deal_value = None
    raw_value = opp.get("value")
    if raw_value is not None:
        try:
            deal_value = float(raw_value) / 100  # Close stores in cents
        except (ValueError, TypeError):
            deal_value = None

    # Update lead in our DB
    lead = session.query(Lead).filter_by(email=email).first()
    if not lead:
        return

    lead.stage = our_stage
    lead.close_contact_id = lead_id_close
    if deal_value:
        lead.deal_value = deal_value
    if our_stage == "closed_won":
        lead.closed_at = datetime.now(timezone.utc)
        lead.call_outcome = "won"
    elif our_stage == "closed_lost":
        lead.closed_at = datetime.now(timezone.utc)
        lead.call_outcome = "lost"

    lead.updated_at = datetime.now(timezone.utc)

    # Insert pipeline event
    event_type = "deal_won" if our_stage == "closed_won" else "deal_lost" if our_stage == "closed_lost" else "call_booked"
    event = PipelineEvent(
        lead_id=lead.id,
        event_type=event_type,
        source_system="close_io",
        event_data={
            "opportunity_id": opp.get("id"),
            "status": status_label,
            "value": deal_value,
        },
    )
    session.add(event)
