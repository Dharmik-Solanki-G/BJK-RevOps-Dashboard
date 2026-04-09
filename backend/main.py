"""
BJK RevOps API — Main FastAPI application.
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import engine, Base
from services.scheduler import scheduler
import models  # noqa: F401 — ensures models are registered with Base

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app):
    """Startup: create tables + start scheduler. Shutdown: stop scheduler."""
    logger.info("Starting BJK RevOps API...")
    Base.metadata.create_all(bind=engine)
    scheduler.start()
    logger.info("Scheduler started")
    yield
    scheduler.shutdown()
    logger.info("Scheduler stopped")


app = FastAPI(
    title="BJK RevOps API",
    description="Revenue Operations Dashboard for BJK University",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import and register routers
from routers import webhooks, dashboard, leads, payments  # noqa: E402

app.include_router(webhooks.router)
app.include_router(dashboard.router)
app.include_router(leads.router)
app.include_router(payments.router)


@app.get("/")
def root():
    return {
        "app": "BJK RevOps API",
        "version": "1.0.0",
        "docs": "/docs",
    }
