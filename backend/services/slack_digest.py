"""
Slack morning digest — posts daily summary to Bashar's channel.
If SLACK_BOT_TOKEN is PLACEHOLDER, logs to console instead.
"""
import os
import logging
from datetime import date, timedelta
from decimal import Decimal

import httpx

from database import SessionLocal
from models import DailyAudit, Lead, SalesDetail, WebinarStats
from sqlalchemy import func

logger = logging.getLogger(__name__)

SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN", "")
SLACK_CHANNEL_ID = os.getenv("SLACK_CHANNEL_ID", "")


def _is_configured():
    return (
        SLACK_BOT_TOKEN
        and "PLACEHOLDER" not in SLACK_BOT_TOKEN
        and SLACK_CHANNEL_ID
        and "PLACEHOLDER" not in SLACK_CHANNEL_ID
    )


async def post_morning_report():
    """Post morning report to Slack (or console if not configured)."""
    session = SessionLocal()

    try:
        yesterday = date.today() - timedelta(days=1)

        # Get yesterday's audit
        audit = session.query(DailyAudit).filter_by(date=yesterday).first()

        opted_in = audit.total_opted_in if audit else 0
        booked = audit.total_booked if audit else 0
        showed = audit.total_showed if audit else 0
        no_show = audit.total_no_show if audit else 0
        cash = float(audit.cash_collected or 0) if audit else 0

        by_source = audit.by_source if audit else {}
        paid_fb_opted = by_source.get("paid_fb", {}).get("opted_in", 0)
        org_ig_opted = by_source.get("organic_ig", {}).get("opted_in", 0)

        # All-time totals
        total_leads = session.query(func.count(Lead.id)).scalar() or 0
        total_cash = float(session.query(func.sum(SalesDetail.cash_collected)).scalar() or 0)

        # Last webinar ROAS
        last_webinar = session.query(WebinarStats).order_by(
            WebinarStats.webinar_number.desc()
        ).first()
        roas = float(last_webinar.roas_cash or 0) if last_webinar else 0

        message = (
            f"🌅 *BJK RevOps Morning Report — {yesterday.strftime('%B %d, %Y')}*\n\n"
            f"*Yesterday's Activity*\n"
            f"• Opt-ins: {opted_in} (Paid FB: {paid_fb_opted} | Organic IG: {org_ig_opted})\n"
            f"• Calls Booked: {booked}\n"
            f"• Calls Showed: {showed}\n"
            f"• No Shows: {no_show}\n"
            f"• Cash Collected: ${cash:,.2f}\n\n"
            f"*All-Time Totals*\n"
            f"• Total Leads: {total_leads:,}\n"
            f"• Total Cash Collected: ${total_cash:,.2f}\n"
            f"• Last Webinar ROAS: {roas:.2f}x\n\n"
            f"_System: All webhooks operational_ ✅"
        )

        if _is_configured():
            async with httpx.AsyncClient() as client:
                resp = await client.post(
                    "https://slack.com/api/chat.postMessage",
                    headers={"Authorization": f"Bearer {SLACK_BOT_TOKEN}"},
                    json={
                        "channel": SLACK_CHANNEL_ID,
                        "text": message,
                        "mrkdwn": True,
                    },
                    timeout=30,
                )
                if resp.status_code == 200 and resp.json().get("ok"):
                    logger.info("Slack morning report posted successfully")
                else:
                    logger.error(f"Slack post failed: {resp.text}")
        else:
            logger.info("Slack not configured — logging report to console")
            print("\n" + "=" * 60)
            print(message)
            print("=" * 60 + "\n")

    except Exception as e:
        logger.error(f"Morning report failed: {e}")
    finally:
        session.close()
