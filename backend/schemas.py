"""Pydantic request/response schemas for the KrishiMitra AI FastAPI backend."""

from __future__ import annotations

from typing import Any
from pydantic import BaseModel, Field


class FarmProfilePayload(BaseModel):
    """Input payload for creating or updating the farmer's My Farm profile."""

    farmer_name: str = ""
    village: str = ""
    district: str = ""
    state: str = ""
    preferred_language: str = "en"
    land_area: float = Field(default=0.0, ge=0.0)
    land_unit: str = "bigha"
    soil_type: str = "Unknown / Not Tested"
    irrigation_availability: str = "Unknown"
    budget_inr: float = Field(default=0.0, ge=0.0)
    previous_crop: str = ""
    current_season: str = "Kharif (Monsoon)"


class PredictionInputPayload(BaseModel):
    """Seven soil & climate features plus optional language for personalized advice."""

    N: float
    P: float
    K: float
    temperature: float
    humidity: float
    ph: float
    rainfall: float
    lang: str = "en"


class ReportRequestPayload(BaseModel):
    """Payload to generate a downloadable PDF or CSV crop prediction report."""

    entered_params: dict[str, float]
    top_predictions: list[dict[str, Any]]
    warnings: list[str] = Field(default_factory=list)
    generated_at: str | None = None
    lang: str = "en"


class CropJourneyCreatePayload(BaseModel):
    """Payload for starting a new Amar Fasal crop record."""

    crop_name: str
    sowing_date: str
    land_area: float = Field(default=0.0, ge=0.0)
    land_unit: str = "bigha"
    seed_info: str = ""
    harvest_date: str = ""
    status: str = "Active"
    notes: str = ""
    language: str = "en"


class CropJourneyUpdatePayload(BaseModel):
    """Payload for updating crop journey status, harvest date, or notes."""

    status: str
    harvest_date: str = ""
    notes: str = ""


class TimelineEventPayload(BaseModel):
    """Payload for adding an event to a crop journey timeline."""

    event_date: str
    event_type: str
    title: str
    details: str = ""
    language: str = "en"


class ExpenseCreatePayload(BaseModel):
    """Payload for logging an actual farm expenditure entry."""

    expense_date: str
    category: str
    amount_inr: float = Field(gt=0.0)
    description: str = ""
    journey_id: int | None = None


class AskAssistantPayload(BaseModel):
    """Payload for Ask KrishiMitra conversational query."""

    question: str = ""
    lang: str = "en"


class VoiceCommandPayload(BaseModel):
    """Payload for deterministic safe voice command intent routing."""

    transcript: str = ""
    lang: str = "bn"


class LeafCheckPayload(BaseModel):
    """Payload for safe Leaf & Pest observation guidance (no fake CV diagnosis)."""

    crop_name: str = ""
    symptoms: str = ""
    image: str = ""
    has_image: bool = False
    lang: str = "bn"


class SpeechPayload(BaseModel):
    text: str = Field(min_length=1, max_length=1200)
