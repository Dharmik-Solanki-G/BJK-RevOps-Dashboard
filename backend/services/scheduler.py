"""
APScheduler configuration — runs Close.io sync, daily audit, and Slack digest.
"""
import logging
from datetime import datetime, timezone, timedelta, date
from decimal import Decimal

from apscheduler.schedulers.asyncio import AsyncIOScheduler

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


@scheduler.scheduled_job('interval', minutes=60, id='close_sync')
async def run_close_sync():
    """Poll Close.io for opportunity updates every 60 minutes."""
    try:
        from services.close_sync import sync_close_io
        sync_close_io()
        logger.info("Close.io sync job completed")
    except Exception as e:
        logger.error(f"Close.io sync job failed: {e}")


@scheduler.scheduled_job('cron', hour=6, minute=0, timezone='America/New_York', id='daily_audit')
async def run_daily_audit():
    """Compute yesterday's numbers and insert into daily_audit."""
    try:
        from database import SessionLocal
        from models import Lead, DailyAudit, SalesDetail
        from sqlalchemy import func

        session = SessionLocal()
        yesterday = date.today() - timedelta(days=1)

        try:
            # Check if already computed
            existing = session.query(DailyAudit).filter_by(date=yesterday).first()
            if existing:
                logger.info(f"Daily audit for {yesterday} already exists — skipping")
                return

            # Compute counts
            opted_in = session.query(func.count(Lead.id)).filter(
                func.date(Lead.opted_in_at) == yesterday
            ).scalar() or 0

            booked = session.query(func.count(Lead.id)).filter(
                func.date(Lead.booked_at) == yesterday
            ).scalar() or 0

            showed = session.query(func.count(Lead.id)).filter(
                Lead.stage == "showed",
                func.date(Lead.showed_at) == yesterday,
            ).scalar() or 0

            closed = session.query(func.count(Lead.id)).filter(
                Lead.stage == "closed_won",
                func.date(Lead.closed_at) == yesterday,
            ).scalar() or 0

            no_show = session.query(func.count(Lead.id)).filter(
                Lead.stage == "no_show",
                func.date(Lead.call_scheduled_for) == yesterday,
            ).scalar() or 0

            cash = session.query(func.sum(SalesDetail.cash_collected)).filter(
                SalesDetail.sale_date == yesterday,
            ).scalar() or 0

            # Source breakdown
            by_source = {}
            for source in ["paid_fb", "organic_ig"]:
                src_opted = session.query(func.count(Lead.id)).filter(
                    Lead.source == source,
                    func.date(Lead.opted_in_at) == yesterday,
                ).scalar() or 0
                src_booked = session.query(func.count(Lead.id)).filter(
                    Lead.source == source,
                    func.date(Lead.booked_at) == yesterday,
                ).scalar() or 0
                by_source[source] = {
                    "opted_in": src_opted,
                    "booked": src_booked,
                }

            audit = DailyAudit(
                date=yesterday,
                total_opted_in=opted_in,
                total_booked=booked,
                total_showed=showed,
                total_closed=closed,
                total_no_show=no_show,
                cash_collected=Decimal(str(cash)),
                by_source=by_source,
            )
            session.add(audit)
            session.commit()
            logger.info(f"Daily audit computed for {yesterday}")

        except Exception as e:
            session.rollback()
            logger.error(f"Daily audit failed: {e}")
        finally:
            session.close()

    except Exception as e:
        logger.error(f"Daily audit job failed: {e}")


@scheduler.scheduled_job('cron', hour=7, minute=0, timezone='America/New_York', id='slack_digest')
async def run_slack_digest():
    """Post morning report to Slack."""
    try:
        from services.slack_digest import post_morning_report
        await post_morning_report()
    except Exception as e:
        logger.error(f"Slack digest job failed: {e}")
