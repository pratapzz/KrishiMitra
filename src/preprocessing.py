"""Input validation and feature preparation utilities for KrishiMitra AI."""

from __future__ import annotations

from dataclasses import dataclass, field
import math
from typing import Any, Mapping

import pandas as pd

from src.config import EXPECTED_FEATURES, TARGET_COLUMN
from src.localization import get_feature_label, get_message, normalize_lang


@dataclass
class InputValidationResult:
    """Result of validating user-provided soil and weather parameters."""

    is_valid: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    warning_details: list[dict[str, Any]] = field(default_factory=list)
    cleaned_features: dict[str, float] = field(default_factory=dict)


HARD_DOMAIN_BOUNDS: dict[str, tuple[float | None, float | None]] = {
    "N": (0.0, None),
    "P": (0.0, None),
    "K": (0.0, None),
    "temperature": (-50.0, 70.0),
    "humidity": (0.0, 100.0),
    "ph": (0.0, 14.0),
    "rainfall": (0.0, None),
}


def validate_user_inputs(
    inputs: Mapping[str, Any],
    training_feature_ranges: Mapping[str, Mapping[str, float]] | None = None,
    lang: str = "en",
) -> InputValidationResult:
    """Validate user inputs against physical bounds and training-data ranges.

    Out-of-distribution values are never silently clipped; instead, explicit
    warnings (with structured codes and localized text) are returned.
    """
    safe_lang = normalize_lang(lang)
    errors: list[str] = []
    warnings: list[str] = []
    warning_details: list[dict[str, Any]] = []
    cleaned: dict[str, float] = {}

    for feat in EXPECTED_FEATURES:
        display_name = get_feature_label(feat, safe_lang)
        if feat not in inputs or inputs[feat] is None:
            errors.append(get_message("MISSING_INPUT", safe_lang, feature=display_name, key=feat))
            continue

        raw_val = inputs[feat]
        if isinstance(raw_val, bool):
            errors.append(get_message("INVALID_BOOLEAN", safe_lang, feature=display_name, key=feat))
            continue

        try:
            val = float(raw_val)
        except (TypeError, ValueError):
            errors.append(get_message("INVALID_NUMBER", safe_lang, feature=display_name, key=feat))
            continue

        if not math.isfinite(val):
            errors.append(get_message("NON_FINITE", safe_lang, feature=display_name, key=feat))
            continue

        lower_bound, upper_bound = HARD_DOMAIN_BOUNDS[feat]
        if lower_bound is not None and val < lower_bound:
            errors.append(
                get_message("BELOW_BOUND", safe_lang, feature=display_name, key=feat, bound=lower_bound, value=val)
            )
            continue
        if upper_bound is not None and val > upper_bound:
            errors.append(
                get_message("ABOVE_BOUND", safe_lang, feature=display_name, key=feat, bound=upper_bound, value=val)
            )
            continue

        cleaned[feat] = val

        if training_feature_ranges and feat in training_feature_ranges:
            feat_range = training_feature_ranges[feat]
            train_min = float(feat_range["min"])
            train_max = float(feat_range["max"])
            if val < train_min or val > train_max:
                warning_details.append({
                    "code": "OUT_OF_DISTRIBUTION",
                    "feature": feat,
                    "entered": val,
                    "train_min": train_min,
                    "train_max": train_max,
                })
                warnings.append(
                    get_message(
                        "OUT_OF_DISTRIBUTION",
                        safe_lang,
                        feature=display_name,
                        entered=val,
                        train_min=train_min,
                        train_max=train_max,
                    )
                )

    return InputValidationResult(
        is_valid=len(errors) == 0,
        errors=errors,
        warnings=warnings,
        warning_details=warning_details,
        cleaned_features=cleaned,
    )


def build_feature_dataframe(cleaned_features: Mapping[str, float]) -> pd.DataFrame:
    """Create a single-row DataFrame ordered strictly by EXPECTED_FEATURES."""
    missing = [feat for feat in EXPECTED_FEATURES if feat not in cleaned_features]
    if missing:
        raise ValueError(f"Missing features for DataFrame construction: {missing}")
    row = {feat: [float(cleaned_features[feat])] for feat in EXPECTED_FEATURES}
    return pd.DataFrame(row, columns=EXPECTED_FEATURES)


def split_features_target(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Split a validated DataFrame into feature matrix X and target series y."""
    X = df[EXPECTED_FEATURES].copy()
    y = df[TARGET_COLUMN].astype(str).str.strip().copy()
    return X, y
