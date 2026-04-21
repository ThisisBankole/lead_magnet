from __future__ import annotations

import json
import logging
import os
from datetime import datetime
from enum import Enum
from typing import Any

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from database import Lead, async_session, init_db
from models import FrictionRequest, FrictionResponse, LeadCreate, LeadResponse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Email Friction Scorecard")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

RESULT_SEGMENTS = [
    (0, 24, "LOW"),
    (25, 49, "MODERATE"),
    (50, 74, "HIGH"),
    (75, 100, "CRITICAL"),
]

REQUEST_METHOD_WEIGHTS = {
    "Portal": 0,
    "Shared folder": 8,
    "Phone call then email": 12,
    "Email with a list": 15,
    "Other": 10,
}

MISSING_VISIBILITY_WEIGHTS = {
    "They can see it in one place": 0,
    "We email them manually": 12,
    "We track it internally only": 15,
    "They reply and ask": 18,
    "Other": 10,
}

CONFIRMATION_WEIGHTS = {"Yes": 0, "No": 12}
THREADS_WEIGHTS = {"1": 0, "2-3": 8, "4-5": 14, "6+": 20}
INCORRECT_FILES_WEIGHTS = {"Rarely": 2, "Sometimes": 8, "Often": 14, "Very often": 20}
STATUS_UPDATE_WEIGHTS = {"Rarely": 2, "Sometimes": 6, "Often": 12, "Very often": 18}
SINGLE_PLACE_WEIGHTS = {"Yes": 0, "No": 15}

MULTIPLIER_RULES = [
    ("No confirmation", "confirmation_when_received", "No", 0.15),
    ("No single visibility", "single_place_visibility", "No", 0.20),
    ("2-3 threads", "email_threads_per_client", "2-3", 0.10),
    ("4-5 threads", "email_threads_per_client", "4-5", 0.20),
    ("6+ threads", "email_threads_per_client", "6+", 0.30),
    ("Incorrect files Sometimes", "incorrect_files_frequency", "Sometimes", 0.10),
    ("Incorrect files Often", "incorrect_files_frequency", "Often", 0.20),
    ("Incorrect files Very often", "incorrect_files_frequency", "Very often", 0.30),
    ("Status update requests Sometimes", "status_update_requests", "Sometimes", 0.05),
    ("Status update requests Often", "status_update_requests", "Often", 0.10),
    ("Status update requests Very often", "status_update_requests", "Very often", 0.15),
]

CONVERTKIT_API_KEY = os.getenv("CONVERTKIT_API_KEY", "")
CONVERTKIT_FORM_ID = os.getenv("CONVERTKIT_FORM_ID", "")


async def get_db_session() -> AsyncSession:
    async with async_session() as session:
        yield session


@app.on_event("startup")
async def on_startup() -> None:
    await init_db()


def calculate_result(request: FrictionRequest) -> FrictionResponse:
    weights_mapping = {
        "request_method": REQUEST_METHOD_WEIGHTS,
        "missing_doc_visibility": MISSING_VISIBILITY_WEIGHTS,
        "confirmation_when_received": CONFIRMATION_WEIGHTS,
        "email_threads_per_client": THREADS_WEIGHTS,
        "incorrect_files_frequency": INCORRECT_FILES_WEIGHTS,
        "status_update_requests": STATUS_UPDATE_WEIGHTS,
        "single_place_visibility": SINGLE_PLACE_WEIGHTS,
    }

    raw_points = sum(
        weights_mapping[field][getattr(request, field)] for field in weights_mapping
    )
    raw_points = min(max(raw_points, 0), 100)
    result_score = float(round(raw_points))
    result_segment = next(
        (label for low, high, label in RESULT_SEGMENTS if low <= raw_points <= high),
        "CRITICAL",
    )

    baseline_burden = request.active_clients * request.followup_emails_per_client
    multipliers = {}
    total_multiplier = 0.0
    for label, attr, value, amount in MULTIPLIER_RULES:
        if getattr(request, attr) == value:
            multipliers[label] = amount
            total_multiplier += amount
    monthly_burden = int(round(baseline_burden * (1 + total_multiplier)))
    highlights = [
        f"Request method: {request.request_method} ({REQUEST_METHOD_WEIGHTS.get(request.request_method, 0)} pts)",
        f"Visibility: {request.missing_doc_visibility} ({MISSING_VISIBILITY_WEIGHTS.get(request.missing_doc_visibility, 0)} pts)",
        f"Confirmation: {request.confirmation_when_received} ({CONFIRMATION_WEIGHTS.get(request.confirmation_when_received, 0)} pts)",
    ]

    breakdown = {
        "request_method": REQUEST_METHOD_WEIGHTS.get(request.request_method, 0),
        "missing_doc_visibility": MISSING_VISIBILITY_WEIGHTS.get(request.missing_doc_visibility, 0),
        "confirmation_when_received": CONFIRMATION_WEIGHTS.get(request.confirmation_when_received, 0),
        "email_threads_per_client": THREADS_WEIGHTS.get(request.email_threads_per_client, 0),
        "incorrect_files_frequency": INCORRECT_FILES_WEIGHTS.get(request.incorrect_files_frequency, 0),
        "status_update_requests": STATUS_UPDATE_WEIGHTS.get(request.status_update_requests, 0),
        "single_place_visibility": SINGLE_PLACE_WEIGHTS.get(request.single_place_visibility, 0),
    }

    return FrictionResponse(
        result_segment=result_segment,
        result_score=result_score,
        raw_points=raw_points,
        monthly_burden=monthly_burden,
        baseline_burden=baseline_burden,
        multipliers=multipliers,
        highlights=highlights,
        friction_breakdown=breakdown,
    )


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Return application health status."""

    return {"status": "ok"}


@app.post("/calculate", response_model=FrictionResponse)
async def calculate(request: FrictionRequest) -> FrictionResponse:
    """Calculate the friction score from user inputs."""

    return calculate_result(request)


async def post_to_convertkit(lead: Lead) -> None:
    if not CONVERTKIT_API_KEY or not CONVERTKIT_FORM_ID:
        return

    payload = {
        "api_key": CONVERTKIT_API_KEY,
        "email": lead.email,
        "first_name": lead.first_name,
        "fields": {
            "result_segment": lead.result_segment,
            "result_score": str(lead.result_score or ""),
        },
    }

    url = f"https://api.convertkit.com/v3/forms/{CONVERTKIT_FORM_ID}/subscribe"

    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.post(url, json=payload)
        if response.status_code == 200:
            await _ensure_lead_status(lead.email, "subscribed")
        else:
            raise httpx.HTTPStatusError("ConvertKit error", request=response.request, response=response)


async def _ensure_lead_status(email: str, status: str) -> None:
    async with async_session() as session:
        await session.execute(
            update(Lead)
            .where(Lead.email == email)
            .values(convertkit_status=status)
        )
        await session.commit()


@app.post("/leads", response_model=LeadResponse)
async def create_or_update_lead(lead: LeadCreate) -> LeadResponse:
    """Capture lead data, persist to SQLite, and sync with ConvertKit."""

    async with async_session() as session:
        stmt = select(Lead).where(Lead.email == lead.email)
        result = await session.execute(stmt)
        existing_lead = result.scalar_one_or_none()
        payload_text = json.dumps(lead.result_payload or {})

        if existing_lead:
            existing_lead.first_name = lead.first_name
            existing_lead.result_segment = lead.result_segment
            existing_lead.result_score = lead.result_score
            existing_lead.result_payload = payload_text
            existing_lead.convertkit_status = "pending"
            existing_lead.created_at = datetime.utcnow()
            session.add(existing_lead)
        else:
            new_lead = Lead(
                email=lead.email,
                first_name=lead.first_name,
                result_segment=lead.result_segment,
                result_score=lead.result_score,
                result_payload=payload_text,
                convertkit_status="pending",
            )
            session.add(new_lead)

        await session.commit()

    async with async_session() as session:
        stmt = select(Lead).where(Lead.email == lead.email)
        result = await session.execute(stmt)
        persisted_lead = result.scalar_one()

    convertkit_error: str | None = None
    try:
        await post_to_convertkit(persisted_lead)
    except Exception as exc:  # pragma: no cover - external API
        convertkit_error = str(exc)
        logger.error("ConvertKit sync failed: %s", exc)
        async with async_session() as session:
            await session.execute(
                update(Lead)
                .where(Lead.email == lead.email)
                .values(convertkit_status="failed")
            )
            await session.commit()

    return LeadResponse(success=True, error=convertkit_error)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
