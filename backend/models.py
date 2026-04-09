from sqlalchemy import (
    Column, Integer, String, Numeric, Boolean, Date, DateTime, ForeignKey, Text,
    JSON, func
)
from sqlalchemy.orm import relationship
from database import Base


class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    first_name = Column(String(100))
    last_name = Column(String(100))
    phone = Column(String(50))
    source = Column(String(50))  # 'paid_fb' | 'organic_ig' | 'organic_email' | 'manual'
    stage = Column(String(50))  # 'opted_in' | 'qualified' | 'booked' | 'showed' | 'no_show' | 'closed_won' | 'closed_lost' | 'follow_up'
    webinar_number = Column(Integer)
    cf_contact_id = Column(String(50))
    manychat_id = Column(String(50))
    close_contact_id = Column(String(50))
    ac_contact_id = Column(String(50))
    call_type = Column(String(100))  # 'strategy' | 'amazon' | 'ai_organic' | 'ai_ads' | 'rebook_amazon' | 'rebook_ai'
    call_outcome = Column(String(50))  # 'won' | 'lost' | 'follow_up' | 'no_show' | 'not_qualified'
    deal_value = Column(Numeric(10, 2))
    cash_collected = Column(Numeric(10, 2))
    payment_plan = Column(String(200))
    product = Column(String(100))  # 'Mentorship' | 'Accelerator'
    opted_in_at = Column(DateTime(timezone=True))
    booked_at = Column(DateTime(timezone=True))
    call_scheduled_for = Column(DateTime(timezone=True))
    showed_at = Column(DateTime(timezone=True))
    closed_at = Column(DateTime(timezone=True))
    utm_source = Column(String(200))
    utm_campaign = Column(String(200))
    utm_adset = Column(String(200))
    utm_ad = Column(String(200))
    sms_optin = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    events = relationship("PipelineEvent", back_populates="lead")
    sales = relationship("SalesDetail", back_populates="lead")


class PipelineEvent(Base):
    __tablename__ = "pipeline_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=True)
    event_type = Column(String(100))  # 'opt_in' | 'tf_completed' | 'call_booked' | 'call_showed' | 'call_no_show' | 'deal_won' | 'deal_lost' | 'payment_received'
    source_system = Column(String(50))  # 'clickfunnels' | 'manychat' | 'calendly' | 'close_io' | 'manual'
    event_data = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    lead = relationship("Lead", back_populates="events")


class WebinarStats(Base):
    __tablename__ = "webinar_stats"

    id = Column(Integer, primary_key=True, autoincrement=True)
    webinar_number = Column(Integer, unique=True)
    webinar_date = Column(Date)
    ad_spend = Column(Numeric(10, 2))
    impressions = Column(Integer)
    unique_clicks = Column(Integer)
    paid_regs = Column(Integer)
    organic_regs = Column(Integer)
    total_regs = Column(Integer)
    cpl = Column(Numeric(10, 2))
    live_attendees_5min = Column(Integer)
    live_15min = Column(Integer)
    peak_viewers = Column(Integer)
    teaching_start = Column(Integer)
    teaching_end = Column(Integer)
    pitch_count = Column(Integer)
    qa_start = Column(Integer)
    booked_calls = Column(Integer)
    sales = Column(Integer)
    cash_collected = Column(Numeric(10, 2))
    contract_value = Column(Numeric(10, 2))
    show_up_rate = Column(Numeric(5, 4))
    booking_rate = Column(Numeric(5, 4))
    pitch_to_calls_rate = Column(Numeric(5, 4))
    retention_rate = Column(Numeric(5, 4))
    roas_cash = Column(Numeric(10, 4))
    roas_contract = Column(Numeric(10, 4))
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class SalesDetail(Base):
    __tablename__ = "sales_detail"

    id = Column(Integer, primary_key=True, autoincrement=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=True)
    student_name = Column(String(200))
    email = Column(String(255))
    cash_collected = Column(Numeric(10, 2))
    contract_value = Column(Numeric(10, 2))
    outstanding = Column(Numeric(10, 2))
    payment_plan = Column(String(200))
    webinar_number = Column(Integer)
    source = Column(String(50))
    sale_date = Column(Date)
    thirty_day_cash = Column(Numeric(10, 2))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    lead = relationship("Lead", back_populates="sales")


class DailyAudit(Base):
    __tablename__ = "daily_audit"

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(Date, unique=True)
    total_opted_in = Column(Integer, default=0)
    total_booked = Column(Integer, default=0)
    total_showed = Column(Integer, default=0)
    total_closed = Column(Integer, default=0)
    total_no_show = Column(Integer, default=0)
    cash_collected = Column(Numeric(10, 2), default=0)
    by_source = Column(JSON)  # {"paid_fb": {opted_in: N, booked: N, ...}, "organic_ig": {...}}
    created_at = Column(DateTime(timezone=True), server_default=func.now())
