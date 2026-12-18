"""FastAPI backend wrapping KrishiMitra AI's ML pipeline, SQLite companion data, and voice router."""

from __future__ import annotations

from datetime import datetime, timezone
from functools import lru_cache
import json
import os
import re
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, HTMLResponse
from fastapi.staticfiles import StaticFiles
import httpx

from backend.schemas import (
    AskAssistantPayload,
    SpeechPayload,
    CropJourneyCreatePayload,
    CropJourneyUpdatePayload,
    ExpenseCreatePayload,
    FarmProfilePayload,
    LeafCheckPayload,
    PredictionInputPayload,
    ReportRequestPayload,
    TimelineEventPayload,
    VoiceCommandPayload,
)
# Optional local credentials. Host configuration always wins.
_local = Path(__file__).resolve().parents[1] / ".env.krishimitra"
if _local.is_file():
    for _k,_v in json.loads(_local.read_text()).items():
        if _k in {"GOOGLE_CLIENT_ID","GEMINI_API_KEY","KRISHIMITRA_DATABASE_URL","DATA_GOV_API_KEY"}:
            os.environ.setdefault(_k,_v)

from backend import local_ai, phone, farm_guide, passkeys
from backend import mandi, google_login, shared_ai
from backend.voice_router import route_voice_command
from src.assistant import FAQ_TOPICS, answer_farmer_question, get_quick_questions
from src.budget_tracker import add_expense, delete_expense, list_expenses, summarize_budget
from src.config import EXPECTED_FEATURES, PROJECT_ROOT, RAW_DATA_PATH
from src.crop_information import get_crop_info, list_all_crops
from src.crop_journey import (
    add_timeline_event,
    create_crop_journey,
    delete_crop_journey,
    get_crop_timeline,
    list_crop_journeys,
    update_crop_journey,
)
from src.data_loader import load_and_validate_dataset
from src.database import profile_key
from src.farm_profile import get_active_farm_profile, save_farm_profile
from src.localization import (
    get_farm_option_label,
    get_leaf_check_guidance,
    get_message,
    normalize_lang,
)
from src.personalized_advisor import build_personalized_advice
from src.predictor import load_model_artifacts
from src.report_generator import generate_csv_report, generate_pdf_report
from src.weather_service import (
    fetch_live_weather,
    is_google_weather_configured,
    search_weather_locations,
)

FRONTEND_DIST_DIR: Path = PROJECT_ROOT / "frontend" / "dist"


@lru_cache(maxsize=1)
def _cached_dataset():
    return load_and_validate_dataset(RAW_DATA_PATH)


@lru_cache(maxsize=1)
def _cached_model():
    return load_model_artifacts()


def _is_ai_provider_configured() -> bool:
    return local_ai.apple_available() or local_ai.index() is not None


app = FastAPI(
    title="KrishiMitra AI Companion API",
    version="2.0.0",
    description="FastAPI backend serving the trained Random Forest crop model and SQLite farm companion.",
)

app.include_router(phone.router)
app.include_router(passkeys.router)
app.include_router(mandi.router)
app.include_router(google_login.router)
app.include_router(shared_ai.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def isolate_demo_profiles(request, call_next):
    # A browser-local demo namespace only. It provides no identity verification.
    key = request.headers.get("X-Demo-Profile", "")
    sample = phone.preview() and key.startswith("preview-")
    if key and not sample and not re.fullmatch("(?:passkey-|g-)?[a-f0-9]{64}", key):
        return Response(status_code=400)
    if request.url.path.startswith("/api/") and not request.url.path.startswith("/api/auth/") and request.url.path != "/api/health" and request.method != "OPTIONS":
        if sample or key.startswith(("passkey-", "g-")) or (any(phone.credentials()) and not (key and google_login.client_id())):
            key = phone.identity(key)
            if not key:
                return Response(status_code=401)
    token = profile_key.set(key)
    try:
        return await call_next(request)
    finally:
        profile_key.reset(token)


@app.get("/api/health")
def health_check() -> dict[str, Any]:
    """Return service health, model metadata, and AI provider status."""
    _, ds_summary = _cached_dataset()
    _, metadata = _cached_model()
    return {
        "status": "ok",
        "model": metadata.get("selected_model"),
        "model_version": metadata.get("model_version"),
        "dataset_rows": ds_summary["row_count"],
        "crop_classes": ds_summary["class_count"],
        "ai_provider_configured": _is_ai_provider_configured(),
        "weather_api_configured": is_google_weather_configured(),
    }


@app.get("/api/farm")
def api_get_farm() -> dict[str, Any]:
    """Return the active farmer profile from SQLite, or null if not onboarded."""
    return {"profile": get_active_farm_profile()}


@app.put("/api/farm")
def api_save_farm(payload: FarmProfilePayload) -> dict[str, Any]:
    """Create or update the active farmer profile in SQLite."""
    existing = get_active_farm_profile()
    try:
        saved = save_farm_profile(
            payload.model_dump(),
            profile_id=existing["id"] if existing else None,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"profile": saved}


@app.get("/api/home-summary")
def api_home_summary(lang: str = Query(default="en")) -> dict[str, Any]:
    """Return aggregated farmer-first dashboard state from SQLite."""
    safe_lang = normalize_lang(lang)
    df, ds_summary = _cached_dataset()
    _, metadata = _cached_model()
    profile = get_active_farm_profile()

    journeys = list_crop_journeys(profile["id"]) if profile else []
    budget_summary = (
        summarize_budget(profile["id"], float(profile.get("budget_inr", 0.0)), lang=safe_lang)
        if profile
        else None
    )

    reminder_keys: list[str] = []
    if profile is None:
        reminder_keys.append("setup_farm")
    else:
        if profile.get("soil_type", "Unknown / Not Tested") == "Unknown / Not Tested":
            reminder_keys.append("soil_test")
        if profile.get("irrigation_availability", "Unknown") == "Unknown":
            reminder_keys.append("irrigation_update")
        if float(profile.get("budget_inr", 0.0) or 0.0) <= 0:
            reminder_keys.append("set_budget")
        if not journeys:
            reminder_keys.append("start_journey")
        elif any(j["status"] == "Active" for j in journeys):
            reminder_keys.append("log_observation")
        if budget_summary and budget_summary.get("is_over_budget"):
            reminder_keys.append("over_budget")

    return {
        "profile": profile,
        "journeys_count": len(journeys),
        "active_journeys": [j for j in journeys if j["status"] == "Active"][:3],
        "latest_journey": journeys[0] if journeys else None,
        "budget_summary": budget_summary,
        "reminder_keys": reminder_keys,
        "weather_configured": is_google_weather_configured(),
        "dataset_medians": {feat: round(float(df[feat].median()), 2) for feat in EXPECTED_FEATURES},
        "model_info": {
            "selected_model": metadata.get("selected_model"),
            "model_version": metadata.get("model_version"),
            "test_accuracy": metadata.get("test_metrics", {}).get("accuracy"),
            "dataset_rows": ds_summary["row_count"],
            "crop_classes": ds_summary["class_count"],
        },
    }


@app.get("/api/weather/live")
def api_live_weather(
    lat: float = Query(..., ge=-90.0, le=90.0),
    lon: float = Query(..., ge=-180.0, le=180.0),
    lang: str = Query(default="en"),
) -> dict[str, Any]:
    """Fetch live weather for live GPS coordinates (Google Weather API or Open-Meteo fallback)."""
    try:
        return fetch_live_weather(lat, lon, lang=lang)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Unable to reach live weather provider: {exc.__class__.__name__}",
        ) from exc


@app.get("/api/weather/search-location")
def api_search_weather_location(
    q: str = Query(..., min_length=2),
    lang: str = Query(default="en"),
) -> dict[str, Any]:
    """Search matching localities for manual weather location selection."""
    try:
        return {"locations": search_weather_locations(q, lang=lang)}
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Unable to search locations: {exc.__class__.__name__}",
        ) from exc


@app.get("/api/advisor/example")
def api_advisor_example(cursor: int = Query(default=0, ge=0)) -> dict[str, Any]:
    """Return a real verified row from Crop_recommendation.csv plus training feature bounds."""
    df, _ = _cached_dataset()
    _, metadata = _cached_model()
    row_idx = (cursor * 100 + 7) % len(df)
    row = df.iloc[row_idx]
    return {
        "row_index": int(row_idx),
        "dataset_label": str(row["label"]),
        "inputs": {feat: round(float(row[feat]), 2) for feat in EXPECTED_FEATURES},
        "train_feature_ranges": metadata.get("train_feature_ranges", {}),
    }


@lru_cache(maxsize=1)
def district_history():
    return json.loads((RAW_DATA_PATH.parent / "india_history.json").read_text())


def nearest_matches(df, readings):
    # Scale each reading by its observed range so rainfall cannot dominate pH.
    # Average the five nearest samples per crop to reduce single-row outliers.
    values = df[list(EXPECTED_FEATURES)]
    scale = (values.max() - values.min()).replace(0, 1)
    distances = (((values - readings) / scale) ** 2).mean(axis=1) ** 0.5
    nearest = distances.groupby(df["label"]).nsmallest(5)
    # Mean normalized RMS distance is in [0, 1] for in-range data.
    # Rank before rounding. Each similarity is independent of the other crops.
    best = nearest.groupby(level=0).mean().nsmallest(3)
    return [{"crop": crop, "similarity": round(100 * max(0, 1 - distance), 1)}
            for crop, distance in best.items()]


@app.post("/api/advisor/predict")
def api_advisor_predict(payload: PredictionInputPayload) -> dict[str, Any]:
    """Run the trained Random Forest model and layer localized My Farm checks."""
    safe_lang = normalize_lang(payload.lang)
    df, _ = _cached_dataset()
    pipeline, metadata = _cached_model()
    profile = get_active_farm_profile()

    input_dict = {feat: getattr(payload, feat) for feat in EXPECTED_FEATURES}
    try:
        advice = build_personalized_advice(
            input_dict,
            pipeline,
            metadata,
            df,
            farm_profile=profile,
            top_k=3,
            lang=safe_lang,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    advice["ml_result"]["generated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    top1_crop = advice["ml_result"]["predicted_crop"]
    # A weak match is not a planting recommendation. Do not infer unsuitability
    # from missing historical records or assume laboratory units for nutrients.
    samples = df[df.label == top1_crop]
    outside = [f for f in EXPECTED_FEATURES if not
               round(float(samples[f].min()), 2) <= input_dict[f] <= round(float(samples[f].max()), 2)]
    score = advice["ml_result"]["top_predictions"][0].get("probability")
    advice["check_readings"] = len(outside) >= 3 or (score is not None and score < 0.5) or any(
        not round(float(df[f].min()), 2) <= input_dict[f] <= round(float(df[f].max()), 2)
        for f in EXPECTED_FEATURES)
    matches = nearest_matches(df, input_dict)
    advice["nearest_matches"] = matches
    advice["nearest_crops"] = [match["crop"] for match in matches]
    # Avoid presenting conflicting planting guidance when the two rankings differ.
    if top1_crop != matches[0]["crop"]:
        advice["check_readings"] = True
    advice["outside_fields"] = outside
    if profile:
        district = "|".join(str(profile.get(k) or "").strip().lower() for k in ("state","district"))
        records = district_history().get(district)
        if records:
            advice["district_years"] = records.get(top1_crop, 0)
    advice["top_crop_info"] = get_crop_info(top1_crop, lang=safe_lang)
    advice["farm_profile_used"] = profile is not None
    return advice


@app.post("/api/reports/csv")
def api_download_csv_report(payload: ReportRequestPayload) -> Response:
    """Generate a UTF-8 CSV report for download."""
    _, metadata = _cached_model()
    model_info = {
        "selected_model": metadata.get("selected_model"),
        "model_version": metadata.get("model_version"),
        "test_accuracy": metadata.get("test_metrics", {}).get("accuracy"),
        "test_macro_f1": metadata.get("test_metrics", {}).get("macro_f1"),
    }
    csv_bytes = generate_csv_report(
        entered_params=payload.entered_params,
        top_predictions=payload.top_predictions,
        model_info=model_info,
        warnings=payload.warnings,
        generated_at=payload.generated_at,
        lang=payload.lang,
    )
    return Response(
        content=csv_bytes,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="krishimitra_report.csv"'},
    )


@app.post("/api/reports/pdf")
def api_download_pdf_report(payload: ReportRequestPayload) -> Response:
    """Generate a PDF report for download."""
    _, metadata = _cached_model()
    model_info = {
        "selected_model": metadata.get("selected_model"),
        "model_version": metadata.get("model_version"),
        "training_date": metadata.get("training_date"),
        "test_accuracy": metadata.get("test_metrics", {}).get("accuracy"),
        "test_macro_f1": metadata.get("test_metrics", {}).get("macro_f1"),
    }
    pdf_bytes = generate_pdf_report(
        entered_params=payload.entered_params,
        top_predictions=payload.top_predictions,
        model_info=model_info,
        warnings=payload.warnings,
        generated_at=payload.generated_at,
        lang=payload.lang,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="krishimitra_report.pdf"'},
    )


def _require_farm_profile(lang: str = "en") -> dict[str, Any]:
    profile = get_active_farm_profile()
    if profile is None:
        raise HTTPException(
            status_code=400,
            detail=get_message("API_FARM_REQUIRED", normalize_lang(lang)),
        )
    return profile


@app.get("/api/journeys")
def api_list_journeys() -> dict[str, Any]:
    """List crop journeys for the active farm profile."""
    profile = get_active_farm_profile()
    if profile is None:
        return {"profile_exists": False, "journeys": []}
    journeys = list_crop_journeys(profile["id"])
    for item in journeys:
        item["timeline"] = get_crop_timeline(item["id"])
    return {"profile_exists": True, "journeys": journeys}


@app.post("/api/journeys")
def api_create_journey(payload: CropJourneyCreatePayload) -> dict[str, Any]:
    """Create a new crop journey record in SQLite."""
    profile = _require_farm_profile()
    try:
        journey = create_crop_journey(
            farm_id=profile["id"],
            crop_name=payload.crop_name,
            sowing_date=payload.sowing_date,
            land_area=payload.land_area,
            land_unit=payload.land_unit,
            seed_info=payload.seed_info,
            harvest_date=payload.harvest_date,
            status=payload.status,
            notes=payload.notes,
            language=payload.language,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    journey["timeline"] = get_crop_timeline(journey["id"])
    return {"journey": journey}


@app.patch("/api/journeys/{journey_id}")
def api_update_journey(journey_id: int, payload: CropJourneyUpdatePayload) -> dict[str, Any]:
    """Update status, harvest date, or notes for an existing crop journey."""
    try:
        updated = update_crop_journey(
            journey_id=journey_id,
            status=payload.status,
            harvest_date=payload.harvest_date,
            notes=payload.notes,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    updated["timeline"] = get_crop_timeline(journey_id)
    return {"journey": updated}


@app.delete("/api/journeys/{journey_id}")
def api_delete_journey(journey_id: int) -> dict[str, str]:
    """Delete a crop journey record."""
    delete_crop_journey(journey_id)
    return {"status": "deleted"}


@app.post("/api/journeys/{journey_id}/timeline")
def api_add_timeline_event(journey_id: int, payload: TimelineEventPayload) -> dict[str, Any]:
    """Append a dated observation/activity event to a crop journey."""
    try:
        event = add_timeline_event(
            journey_id=journey_id,
            event_date=payload.event_date,
            event_type=payload.event_type,
            title=payload.title,
            details=payload.details,
            language=payload.language,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"event": event, "timeline": get_crop_timeline(journey_id)}


@app.get("/api/budget")
def api_get_budget(lang: str = Query(default="en")) -> dict[str, Any]:
    """Return actual entered expenses and remaining budget summary."""
    safe_lang = normalize_lang(lang)
    profile = get_active_farm_profile()
    if profile is None:
        return {"profile_exists": False, "summary": None, "expenses": []}
    summary = summarize_budget(profile["id"], float(profile.get("budget_inr", 0.0)), lang=safe_lang)
    expenses = list_expenses(profile["id"])
    return {"profile_exists": True, "summary": summary, "expenses": expenses}


@app.post("/api/budget/expenses")
def api_add_expense(payload: ExpenseCreatePayload) -> dict[str, Any]:
    """Add an actual farm expense entry."""
    profile = _require_farm_profile()
    try:
        expense = add_expense(
            farm_id=profile["id"],
            expense_date=payload.expense_date,
            category=payload.category,
            amount_inr=payload.amount_inr,
            description=payload.description,
            journey_id=payload.journey_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {
        "expense": expense,
        "summary": summarize_budget(profile["id"], float(profile.get("budget_inr", 0.0))),
    }


@app.delete("/api/budget/expenses/{expense_id}")
def api_delete_expense(expense_id: int) -> dict[str, Any]:
    """Delete an expense entry by ID."""
    profile = _require_farm_profile()
    delete_expense(expense_id)
    return {
        "status": "deleted",
        "summary": summarize_budget(profile["id"], float(profile.get("budget_inr", 0.0))),
    }


@app.get("/api/crops")
def api_list_crops(lang: str = Query(default="en")) -> dict[str, Any]:
    """Return all 22 verified crops in the requested language paired with dataset medians."""
    safe_lang = normalize_lang(lang)
    df, _ = _cached_dataset()
    items = []
    for crop in list_all_crops(lang=safe_lang):
        subset = df[df["label"] == crop["label"]]
        medians = (
            {feat: round(float(subset[feat].median()), 2) for feat in EXPECTED_FEATURES}
            if not subset.empty
            else {}
        )
        items.append({**crop, "sample_count": int(len(subset)), "dataset_medians": medians})
    return {"crops": items}


@app.get("/api/insights")
def api_model_insights() -> dict[str, Any]:
    """Return real calculated CV comparisons, test metrics, feature importances, and dataset audit."""
    _, ds_summary = _cached_dataset()
    _, metadata = _cached_model()
    return {
        "selected_model": metadata.get("selected_model"),
        "model_version": metadata.get("model_version"),
        "training_date": metadata.get("training_date"),
        "train_row_count": metadata.get("train_row_count"),
        "test_row_count": metadata.get("test_row_count"),
        "cv_comparison": metadata.get("cv_comparison", []),
        "test_metrics": metadata.get("test_metrics", {}),
        "feature_importances": metadata.get("feature_importances", {}),
        "permutation_importances": metadata.get("permutation_importances", {}),
        "dataset_summary": {
            "row_count": ds_summary["row_count"],
            "class_count": ds_summary["class_count"],
            "duplicate_rows": ds_summary["duplicate_rows"],
            "missing_values": ds_summary["missing_values"],
            "feature_stats": ds_summary["feature_stats"],
        },
    }


@app.get("/api/assistant/quick-questions")
def api_quick_questions(lang: str = Query(default="en")) -> dict[str, Any]:
    """Return localized quick-question chips for Ask Mitra."""
    return {
        "ai_provider_configured": _is_ai_provider_configured(),
        "questions": get_quick_questions(lang),
    }


def _build_farm_context_answer(q_lower: str, lang: str, profile: dict[str, Any] | None) -> str | None:
    """Answer questions specifically about the farmer's own saved farm/crops/budget."""
    asks_about_own_farm = any(
        k in q_lower
        for k in ("my farm", "my land", "my crop", "my budget", "my expense", "আমার জমি", "আমার ফসল", "আমার বাজেট", "আমার খরচ", "मेरा खेत", "मेरी फसल", "मेरा बजट", "मेरा खर्च")
    )
    if not asks_about_own_farm:
        return None

    safe_lang = normalize_lang(lang)
    if profile is None:
        msgs = {
            "en": "You have not saved your My Farm profile yet. Open the My Farm tab to save your land size, irrigation, budget, and season.",
            "bn": "আপনার 'আমার জমি' প্রোফাইল এখনো সংরক্ষিত হয়নি। আমার জমি ট্যাবে গিয়ে জমির পরিমাণ, সেচ ও বাজেট লিখুন।",
            "hi": "आपका 'मेरा खेत' प्रोफ़ाइल अभी सहेजा नहीं गया है। मेरा खेत टैब में जाकर अपनी ज़मीन, सिंचाई और बजट दर्ज करें।",
        }
        return msgs[safe_lang]

    journeys = list_crop_journeys(profile["id"])
    budget = summarize_budget(profile["id"], float(profile.get("budget_inr", 0.0)), lang=safe_lang)
    active_list = [j["crop_name"] for j in journeys if j["status"] == "Active"]
    unit_loc = get_farm_option_label("land_unit", profile["land_unit"], safe_lang)
    irr_loc = get_farm_option_label("irrigation", profile["irrigation_availability"], safe_lang)
    season_loc = get_farm_option_label("season", profile["current_season"], safe_lang)

    if safe_lang == "bn":
        active_crops = ", ".join(active_list) if active_list else "কোনো সক্রিয় ফসল নেই"
        return (
            f"আপনার জমি: {profile['land_area']:g} {unit_loc}, সেচ: {irr_loc}, মৌসুম: {season_loc}। "
            f"সক্রিয় ফসল: {active_crops}। মোট বাজেট: {budget['budget_inr']:,.0f} টাকা, "
            f"খরচ হয়েছে: {budget['total_spent_inr']:,.0f} টাকা, বাকি: {budget['remaining_inr']:,.0f} টাকা।"
        )
    if safe_lang == "hi":
        active_crops = ", ".join(active_list) if active_list else "कोई सक्रिय फसल नहीं"
        return (
            f"आपका खेत: {profile['land_area']:g} {unit_loc}, सिंचाई: {irr_loc}, मौसम: {season_loc}। "
            f"सक्रिय फसलें: {active_crops}। कुल बजट: रु. {budget['budget_inr']:,.0f}, "
            f"खर्च: रु. {budget['total_spent_inr']:,.0f}, शेष: रु. {budget['remaining_inr']:,.0f}।"
        )
    active_crops = ", ".join(active_list) if active_list else "None"
    return (
        f"Your farm has {profile['land_area']:g} {unit_loc} with irrigation {irr_loc} "
        f"in season {season_loc}. Active crops: {active_crops}. "
        f"Recorded budget: Rs. {budget['budget_inr']:,.0f}, spent: Rs. {budget['total_spent_inr']:,.0f}, "
        f"remaining: Rs. {budget['remaining_inr']:,.0f}."
    )


@app.post("/api/assistant/speech")
def bengali_speech(payload: SpeechPayload) -> Response:
    from backend.bengali_speech import synthesize
    if (local_ai.MODEL / "indic-bn/onnx/vocoder.onnx").is_file():
        from backend.bengali_speech import male_speech as synthesize
    elif not (local_ai.MODEL / "bn.onnx").is_file() or not (local_ai.MODEL / "bn.json").is_file():
        raise HTTPException(503, "Bengali voice is not installed")
    try:
        audio = synthesize(payload.text)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return Response(audio, media_type="audio/wav", headers={"Cache-Control": "no-store"})


@app.post("/api/assistant/ask")
def api_ask_assistant(payload: AskAssistantPayload) -> dict[str, Any]:
    """Answer farmer questions using saved farm context + offline verified FAQ/safety rules."""
    lang = normalize_lang(payload.lang)
    result = answer_farmer_question(payload.question, lang=lang)
    q = farm_guide.normalize(payload.question)
    quick = next((t for t in FAQ_TOPICS if farm_guide.normalize(t["title"][lang]) == q), None)
    friendly = farm_guide.small_talk(payload.question,lang)
    if friendly and not result["is_high_risk"]:
        result.update(answer=friendly, matched_topic="small_talk", recommend_kvk=False)
    elif quick and not result["is_high_risk"]:
        result.update(answer=quick["answer"][lang], matched_topic=quick["id"], recommend_kvk=False)
    elif not result["is_high_risk"] and re.search(
        r"পাতা.*(হলুদ|দাগ|কুঁক)|पत्त.*(पीले|पीली|दाग)|yellow(ing)? (leaf|leaves)|leaves.*yellow", q
    ):
        result.update(matched_topic="leaf_check",recommend_kvk=True,answer={
            "en":"Yellowing can have several causes. Check soil moisture and the underside of the leaf. Use Leaf & Pest Check for a close-up photo and show it to a local crop expert.",
            "bn":"পাতার এই লক্ষণের একাধিক কারণ থাকতে পারে। মাটির আর্দ্রতা ও পাতার নিচে পোকা আছে কি না দেখুন। পাতা পরীক্ষায় কাছ থেকে তোলা ছবি দিন এবং কৃষি বিশেষজ্ঞকে দেখান।",
            "hi":"पत्ते पीले होने के कई कारण हो सकते हैं। मिट्टी की नमी और पत्ते के नीचे कीड़े देखें। पत्ती की जाँच में पास से ली गई तस्वीर डालें और कृषि विशेषज्ञ से पूछें।"
        }[lang])
    elif not result["is_high_risk"]:
        farm = None
        if not re.search(r"সেচ|সার|পাতা|চাষ|বীজ|জল|পানি|irrigat|fertili|water|grow|seed|पानी|सिंचाई|खाद", q):
            farm = _build_farm_context_answer(q, lang, get_active_farm_profile())
        if farm:
            result.update(answer=farm, matched_topic="farm_context", mode="Farm", recommend_kvk=False)
        else:
            result = farm_guide.answer(payload.question, lang, result, local_ai.index())
    return {
        "ai_provider_configured": _is_ai_provider_configured(),
        "fallback_mode": result.get("mode") not in ("Apple Intelligence", "E5"),
        **result,
    }


@app.post("/api/diagnosis/check")
def api_leaf_check(payload: LeafCheckPayload) -> dict[str, Any]:
    """Return honest, localized safe guidance for leaf & pest observations."""
    result = get_leaf_check_guidance(
        crop_name=payload.crop_name,
        symptoms=payload.symptoms,
        has_image=payload.has_image,
        lang=payload.lang,
    )
    if payload.image:
        from backend.leaf import analyze
        return analyze(payload.image, result)
    return result


@app.post("/api/voice/route")
def api_voice_route(payload: VoiceCommandPayload) -> dict[str, Any]:
    """Parse spoken transcripts into safe navigation or Ask Mitra intents."""
    return route_voice_command(payload.transcript, lang=payload.lang)


if FRONTEND_DIST_DIR.exists():
    if os.getenv("KRISHIMITRA_DEMO") == "1":
        @app.get("/", response_class=HTMLResponse, include_in_schema=False)
        def demo_home():
            html = (FRONTEND_DIST_DIR / "index.html").read_text(encoding="utf-8")
            return html.replace("<head>", '<head><meta name="demo" content="true">')

    app.mount("/", StaticFiles(directory=str(FRONTEND_DIST_DIR), html=True), name="frontend")
