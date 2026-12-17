"""Personalized Crop Advisor combining ML pattern output with localized farm-context checks.

Explicitly separates what the 7-feature Random Forest model knows (N, P, K, temperature,
humidity, pH, rainfall) from rule-based farm-context checks (irrigation, budget, land area,
previous crop rotation, and season) without claiming yield or profit predictions.
"""

from __future__ import annotations

from typing import Any, Mapping

import pandas as pd

from src.config import EXPECTED_FEATURES
from src.crop_information import get_crop_info
from src.localization import (
    get_farm_option_label,
    get_feature_label,
    get_message,
    normalize_lang,
)
from src.predictor import predict_crop

HIGH_WATER_BENCHMARK_CROPS: set[str] = {
    "rice",
    "jute",
    "coconut",
    "papaya",
    "banana",
}


def build_personalized_advice(
    inputs: Mapping[str, Any],
    pipeline: Any,
    metadata: Mapping[str, Any],
    dataset_df: pd.DataFrame,
    farm_profile: Mapping[str, Any] | None = None,
    top_k: int = 3,
    lang: str = "en",
) -> dict[str, Any]:
    """Run the trained ML pipeline and layer localized farm-context suitability checks."""
    safe_lang = normalize_lang(lang)
    ml_result = predict_crop(inputs, pipeline, metadata, top_k=top_k, lang=safe_lang)
    top_crop = ml_result["predicted_crop"]
    top_info = get_crop_info(top_crop, lang=safe_lang)
    crop_name = top_info["display_name"]
    cleaned = ml_result["cleaned_features"]

    crop_subset = dataset_df[dataset_df["label"] == top_crop]
    why_suggested: list[str] = []
    supporting_conditions: list[str] = []
    unsuitable_or_risks: list[str] = []
    missing_information: list[str] = []
    verify_before_sowing: list[str] = [
        get_message("VERIFY_KVK_SEED", safe_lang),
        get_message("VERIFY_LAB_UNITS", safe_lang),
        get_message("VERIFY_MANDI", safe_lang),
    ]

    top_prob = ml_result["top_predictions"][0].get("probability")
    if top_prob is not None:
        why_suggested.append(
            get_message(
                "WHY_PROB",
                safe_lang,
                model_name=ml_result["selected_model"],
                crop_name=crop_name,
                prob_pct=top_prob * 100.0,
            )
        )
    else:
        why_suggested.append(
            get_message(
                "WHY_NOPROB",
                safe_lang,
                model_name=ml_result["selected_model"],
                crop_name=crop_name,
            )
        )

    # Compare entered 7 features against the predicted crop's observed dataset IQR
    if not crop_subset.empty:
        in_iqr: list[str] = []
        outside_crop_range: list[str] = []
        for feat in EXPECTED_FEATURES:
            val = cleaned[feat]
            q25 = float(crop_subset[feat].quantile(0.25))
            q75 = float(crop_subset[feat].quantile(0.75))
            c_min = float(crop_subset[feat].min())
            c_max = float(crop_subset[feat].max())
            fname = get_feature_label(feat, safe_lang)
            if q25 <= val <= q75:
                in_iqr.append(f"{fname} ({val:.1f})")
            elif val < c_min or val > c_max:
                outside_crop_range.append(
                    get_message(
                        "OUTSIDE_CROP_RANGE_ITEM",
                        safe_lang,
                        feature=fname,
                        entered=val,
                        crop_name=crop_name,
                        c_min=c_min,
                        c_max=c_max,
                    )
                )
        if in_iqr:
            supporting_conditions.append(
                get_message("IN_IQR", safe_lang, crop_name=crop_name, items=", ".join(in_iqr))
            )
        if outside_crop_range:
            unsuitable_or_risks.append(
                get_message("OUTSIDE_CROP_RANGE", safe_lang, details="; ".join(outside_crop_range))
            )

    if ml_result["warnings"]:
        unsuitable_or_risks.extend(ml_result["warnings"])

    # Separate rule-based checks on farmer's recorded context (NOT from the ML model!)
    if not farm_profile:
        missing_information.append(get_message("NO_FARM_PROFILE", safe_lang))
    else:
        irrigation = str(farm_profile.get("irrigation_availability", "Unknown"))
        irrigation_loc = get_farm_option_label("irrigation", irrigation, safe_lang)
        budget = float(farm_profile.get("budget_inr", 0.0) or 0.0)
        land_area = float(farm_profile.get("land_area", 0.0) or 0.0)
        land_unit = str(farm_profile.get("land_unit", "bigha"))
        land_unit_loc = get_farm_option_label("land_unit", land_unit, safe_lang)
        soil_type = str(farm_profile.get("soil_type", "Unknown / Not Tested"))
        soil_type_loc = get_farm_option_label("soil_type", soil_type, safe_lang)
        prev_crop_raw = str(farm_profile.get("previous_crop", "") or "").strip()
        prev_crop = prev_crop_raw.lower()
        season = str(farm_profile.get("current_season", "Not Sure"))
        season_loc = get_farm_option_label("season", season, safe_lang)

        # Water check
        median_rain = float(crop_subset["rainfall"].median()) if not crop_subset.empty else 0.0
        high_water_crop = top_crop in HIGH_WATER_BENCHMARK_CROPS or median_rain >= 150.0
        if irrigation == "Unknown":
            missing_information.append(get_message("IRRIGATION_UNKNOWN", safe_lang))
        elif high_water_crop and irrigation in {"Rainfed Only", "Limited / Seasonal"}:
            unsuitable_or_risks.append(
                get_message(
                    "WATER_RISK",
                    safe_lang,
                    crop_name=crop_name,
                    median_rain=median_rain,
                    irrigation=irrigation_loc,
                )
            )
        elif irrigation in {"Canal / Pond Available", "Borewell / Pump Available", "Drip / Sprinkler Available"}:
            supporting_conditions.append(
                get_message("IRRIGATION_OK", safe_lang, irrigation=irrigation_loc)
            )

        # Previous crop / rotation check
        if not prev_crop:
            missing_information.append(get_message("PREV_CROP_MISSING", safe_lang))
        elif prev_crop == top_crop or top_crop in prev_crop or prev_crop in top_crop:
            unsuitable_or_risks.append(
                get_message("ROTATION_REPEAT", safe_lang, prev_crop=prev_crop_raw)
            )
        else:
            supporting_conditions.append(
                get_message(
                    "ROTATION_DIVERSE",
                    safe_lang,
                    prev_crop=prev_crop_raw,
                    crop_name=crop_name,
                )
            )

        # Soil type check
        if soil_type == "Unknown / Not Tested":
            missing_information.append(get_message("SOIL_UNKNOWN", safe_lang))
        else:
            supporting_conditions.append(
                get_message("SOIL_RECORDED", safe_lang, soil_type=soil_type_loc)
            )

        # Budget & land area check
        if land_area <= 0:
            missing_information.append(get_message("LAND_MISSING", safe_lang))
        else:
            supporting_conditions.append(
                get_message(
                    "LAND_RECORDED",
                    safe_lang,
                    land_area=land_area,
                    land_unit=land_unit_loc,
                )
            )

        if budget <= 0:
            missing_information.append(get_message("BUDGET_MISSING", safe_lang))
        else:
            supporting_conditions.append(
                get_message("BUDGET_RECORDED", safe_lang, budget=budget)
            )

        # Season check
        if season == "Not Sure":
            missing_information.append(get_message("SEASON_NOT_SURE", safe_lang))
        else:
            verify_before_sowing.insert(
                0,
                get_message("VERIFY_SEASON", safe_lang, crop_name=crop_name, season=season_loc),
            )

    return {
        "lang": safe_lang,
        "ml_result": ml_result,
        "ml_model_scope_note": get_message("SCOPE_NOTE", safe_lang),
        "why_suggested": why_suggested,
        "supporting_conditions": supporting_conditions,
        "unsuitable_or_risks": unsuitable_or_risks,
        "missing_information": missing_information,
        "verify_before_sowing": verify_before_sowing,
    }
