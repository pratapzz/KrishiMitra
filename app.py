"""KrishiMitra AI - Personal Farming Companion & ML Decision-Support Application."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import pandas as pd
import streamlit as st

from src.config import (
    DATASET_SOURCES,
    EXPECTED_FEATURES,
    FEATURE_DESCRIPTIONS,
    MODEL_PATH,
    RAW_DATA_PATH,
)
from src.crop_information import get_crop_info, list_all_crops
from src.data_loader import get_missing_dataset_message, load_and_validate_dataset
from src.farm_profile import get_active_farm_profile
from src.i18n import SUPPORTED_LANGUAGES, get_text
from src.personalized_advisor import build_personalized_advice
from src.predictor import ModelArtifactsMissingError, load_model_artifacts
from src.preprocessing import validate_user_inputs
from src.report_generator import (
    EXPERIMENTAL_DISCLAIMER,
    generate_csv_report,
    generate_pdf_report,
)
from src.ui_components import get_crop_category_svg
from src.ui_pages_companion import (
    render_ask_krishimitra_page,
    render_budget_page,
    render_crop_journey_page,
    render_farmer_home_page,
    render_my_farm_page,
)
from src.ui_styles import inject_pastel_theme_css
from src.visualizations import (
    plot_confusion_matrix,
    plot_feature_distribution_overlay,
    plot_feature_importance,
    plot_feature_percentile_profile,
    plot_model_comparison,
    plot_npk_comparison,
    plot_top_probabilities,
)

st.set_page_config(
    page_title="KrishiMitra – Your Farm, Your Mitra",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="collapsed",
)

PRIMARY_NAV: list[tuple[str, str, str]] = [
    ("home", "🏠", "nav_home"),
    ("farm", "🌾", "nav_farm"),
    ("predict", "🌱", "nav_predict"),
    ("journey", "📅", "nav_journey"),
    ("budget", "💰", "nav_budget"),
]

SECONDARY_NAV: list[tuple[str, str, str]] = [
    ("assistant", "💬", "nav_assistant"),
    ("soil", "🧪", "nav_soil"),
    ("crops", "📚", "nav_crops"),
    ("insights", "📊", "nav_insights"),
    ("about", "ℹ️", "nav_about"),
]


@st.cache_data(show_spinner=False)
def get_cached_dataset() -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load and validate the raw benchmark dataset once per session."""
    return load_and_validate_dataset(RAW_DATA_PATH)


@st.cache_resource(show_spinner=False)
def get_cached_model() -> tuple[Any, dict[str, Any]]:
    """Load the saved Joblib pipeline and evaluation metadata."""
    return load_model_artifacts()


def navigate_to(page_key: str) -> None:
    """Switch active page and trigger rerun."""
    st.session_state["active_page"] = page_key
    st.rerun()


def _sync_prediction_inputs(values: dict[str, float]) -> None:
    """Update both form_inputs dict and widget session keys."""
    st.session_state["form_inputs"] = {k: float(v) for k, v in values.items()}
    for feat_key, feat_val in values.items():
        st.session_state[f"input_{feat_key}"] = float(feat_val)


def render_top_header_and_nav(
    dataset_summary: dict[str, Any],
    metadata: dict[str, Any],
    farm_profile: dict[str, Any] | None,
) -> tuple[str, str]:
    """Render top brand bar, multilingual selector, and two-row accessible navigation."""
    if "active_page" not in st.session_state:
        st.session_state["active_page"] = "home"

    if "ui_language" not in st.session_state:
        st.session_state["ui_language"] = (
            str(farm_profile["preferred_language"])
            if farm_profile and farm_profile.get("preferred_language") in SUPPORTED_LANGUAGES
            else "en"
        )

    top_left, top_right = st.columns([3.2, 1.3])
    with top_right:
        lang_codes = list(SUPPORTED_LANGUAGES.keys())
        cur_lang = st.session_state["ui_language"]
        lang_idx = lang_codes.index(cur_lang) if cur_lang in lang_codes else 0
        chosen_lang = st.selectbox(
            "Language / ভাষা / भाषा",
            options=lang_codes,
            index=lang_idx,
            format_func=lambda code: SUPPORTED_LANGUAGES[code],
            key="top_lang_select",
        )
        st.session_state["ui_language"] = chosen_lang

    with top_left:
        active_lang = st.session_state["ui_language"]
        farm_badge = (
            f"{farm_profile['land_area']:g} {farm_profile['land_unit']} • {farm_profile['current_season']}"
            if farm_profile
            else f"{dataset_summary['class_count']} Crops • Local SQLite Ready"
        )
        st.markdown(
            f"""
            <div class="km-topbar">
                <div class="km-brand-wrap">
                    <div class="km-brand-logo">🌱</div>
                    <div>
                        <div class="km-brand-title">{get_text("app_title", active_lang)}</div>
                        <div class="km-brand-sub">{get_text("app_tagline", active_lang)}</div>
                    </div>
                </div>
                <div class="km-status-pill">{farm_badge}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    active_lang = st.session_state["ui_language"]
    active_key = st.session_state["active_page"]

    for nav_row in (PRIMARY_NAV, SECONDARY_NAV):
        cols = st.columns(len(nav_row))
        for col, (page_key, icon, text_key) in zip(cols, nav_row):
            label = f"{icon} {get_text(text_key, active_lang)}"
            btn_type = "primary" if active_key == page_key else "secondary"
            with col:
                if st.button(label, key=f"nav_btn_{page_key}", type=btn_type, width="stretch"):
                    navigate_to(page_key)

    return st.session_state["active_page"], active_lang


def render_prediction_page(
    df: pd.DataFrame,
    metadata: dict[str, Any],
    farm_profile: dict[str, Any] | None,
    lang: str,
) -> None:
    """Render Personalized Crop Advisor combining ML predictions with farm-context checks."""
    st.header(f"🌱 {get_text('nav_predict', lang)}")
    st.markdown(
        f'<div class="km-disclaimer"><strong>{get_text("app_title", lang)}:</strong> '
        f'{get_text("disclaimer_banner", lang)}</div>',
        unsafe_allow_html=True,
    )

    if farm_profile:
        st.markdown(
            f'<div class="km-card-mint"><strong>Using My Farm Context:</strong> '
            f'{farm_profile["land_area"]:g} {farm_profile["land_unit"]} • '
            f'Irrigation: <strong>{farm_profile["irrigation_availability"]}</strong> • '
            f'Season: <strong>{farm_profile["current_season"]}</strong> • '
            f'Previous Crop: <strong>{farm_profile["previous_crop"] or "Not set"}</strong> • '
            f'Budget: <strong>Rs. {float(farm_profile.get("budget_inr", 0.0)):,.0f}</strong></div>',
            unsafe_allow_html=True,
        )
    else:
        st.info(
            "Tip: Save your **My Farm (Amar Jomi)** profile to see water, budget, season, and crop rotation suitability checks alongside ML suggestions."
        )

    train_ranges = metadata.get("train_feature_ranges", {})
    defaults = {
        feat: float(train_ranges.get(feat, {}).get("median", df[feat].median()))
        for feat in EXPECTED_FEATURES
    }

    if "form_inputs" not in st.session_state:
        st.session_state["form_inputs"] = defaults.copy()
    for feat, val in st.session_state["form_inputs"].items():
        if f"input_{feat}" not in st.session_state:
            st.session_state[f"input_{feat}"] = float(val)

    act1, act2, act3 = st.columns([1.4, 1.0, 1.6])
    with act1:
        if st.button(f"📥 {get_text('load_example_btn', lang)}", key="btn_load_example", width="stretch"):
            idx = int(st.session_state.get("example_row_cursor", 0))
            step_idx = (idx * 100 + 7) % len(df)
            row = df.iloc[step_idx]
            sample_vals = {feat: float(row[feat]) for feat in EXPECTED_FEATURES}
            _sync_prediction_inputs(sample_vals)
            st.session_state["example_row_cursor"] = idx + 1
            st.session_state["loaded_example_note"] = (
                f"Loaded real benchmark row #{step_idx} from CSV (dataset label: `{row['label']}`). "
                f"Click **{get_text('predict_button', lang)}** to run the model."
            )
    with act2:
        if st.button(f"🔄 {get_text('reset_btn', lang)}", key="btn_reset_form", width="stretch"):
            _sync_prediction_inputs(defaults)
            st.session_state.pop("last_advice", None)
            st.session_state.pop("last_prediction", None)
            st.session_state.pop("loaded_example_note", None)
    with act3:
        st.caption("Out-of-range soil/climate readings show explicit warnings without clipping.")

    if st.session_state.get("loaded_example_note"):
        st.info(st.session_state["loaded_example_note"])

    with st.form("prediction_form"):
        st.subheader("Soil Nutrients & Climate Readings (7 ML Inputs)")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            n_val = st.number_input(
                "Nitrogen (N)",
                min_value=0.0,
                max_value=1000.0,
                step=1.0,
                key="input_N",
                help=f"{FEATURE_DESCRIPTIONS['N']['unit_note']}. Training range: [{train_ranges['N']['min']}, {train_ranges['N']['max']}]",
            )
            st.caption(FEATURE_DESCRIPTIONS["N"]["unit_note"])
            temp_val = st.number_input(
                "Temperature (°C)",
                min_value=-50.0,
                max_value=70.0,
                step=0.5,
                key="input_temperature",
                help=f"{FEATURE_DESCRIPTIONS['temperature']['unit_note']}. Training range: [{train_ranges['temperature']['min']}, {train_ranges['temperature']['max']}] °C",
            )
            st.caption(FEATURE_DESCRIPTIONS["temperature"]["unit_note"])
        with c2:
            p_val = st.number_input(
                "Phosphorus (P)",
                min_value=0.0,
                max_value=1000.0,
                step=1.0,
                key="input_P",
                help=f"{FEATURE_DESCRIPTIONS['P']['unit_note']}. Training range: [{train_ranges['P']['min']}, {train_ranges['P']['max']}]",
            )
            st.caption(FEATURE_DESCRIPTIONS["P"]["unit_note"])
            hum_val = st.number_input(
                "Relative Humidity (%)",
                min_value=0.0,
                max_value=100.0,
                step=0.5,
                key="input_humidity",
                help=f"{FEATURE_DESCRIPTIONS['humidity']['unit_note']}. Training range: [{train_ranges['humidity']['min']}, {train_ranges['humidity']['max']}] %",
            )
            st.caption(FEATURE_DESCRIPTIONS["humidity"]["unit_note"])
        with c3:
            k_val = st.number_input(
                "Potassium (K)",
                min_value=0.0,
                max_value=1000.0,
                step=1.0,
                key="input_K",
                help=f"{FEATURE_DESCRIPTIONS['K']['unit_note']}. Training range: [{train_ranges['K']['min']}, {train_ranges['K']['max']}]",
            )
            st.caption(FEATURE_DESCRIPTIONS["K"]["unit_note"])
            ph_val = st.number_input(
                "Soil pH",
                min_value=0.0,
                max_value=14.0,
                step=0.1,
                key="input_ph",
                help=f"{FEATURE_DESCRIPTIONS['ph']['unit_note']}. Training range: [{train_ranges['ph']['min']}, {train_ranges['ph']['max']}]",
            )
            st.caption(FEATURE_DESCRIPTIONS["ph"]["unit_note"])
        with c4:
            rain_val = st.number_input(
                "Rainfall (mm)",
                min_value=0.0,
                max_value=5000.0,
                step=1.0,
                key="input_rainfall",
                help=f"{FEATURE_DESCRIPTIONS['rainfall']['unit_note']}. Training range: [{train_ranges['rainfall']['min']}, {train_ranges['rainfall']['max']}] mm",
            )
            st.caption(FEATURE_DESCRIPTIONS["rainfall"]["unit_note"])

        submitted = st.form_submit_button(
            get_text("predict_button", lang),
            type="primary",
            width="stretch",
        )

    if submitted:
        entered = {
            "N": n_val,
            "P": p_val,
            "K": k_val,
            "temperature": temp_val,
            "humidity": hum_val,
            "ph": ph_val,
            "rainfall": rain_val,
        }
        st.session_state["form_inputs"] = entered
        try:
            pipeline, loaded_meta = get_cached_model()
            advice = build_personalized_advice(
                entered,
                pipeline,
                loaded_meta,
                df,
                farm_profile=farm_profile,
                top_k=3,
            )
            advice["ml_result"]["generated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
            st.session_state["last_advice"] = advice
            st.session_state["last_prediction"] = advice["ml_result"]
        except ValueError as err:
            st.error(f"Input validation error: {err}")
            return
        except ModelArtifactsMissingError as err:
            st.error(str(err))
            return

    advice = st.session_state.get("last_advice")
    if advice:
        result = advice["ml_result"]
        st.divider()
        if result["warnings"]:
            for warn in result["warnings"]:
                st.warning(warn)

        top1_info = get_crop_info(result["predicted_crop"])
        top1_prob = result["top_predictions"][0].get("probability")
        prob_badge = (
            f"ML Pattern Similarity: {top1_prob * 100:.2f}% (statistical match — NOT a yield or profit guarantee)"
            if top1_prob is not None
            else "Probability scores not supported by estimator"
        )

        st.markdown('<div class="km-result-hero">', unsafe_allow_html=True)
        rc1, rc2 = st.columns([0.45, 3.55])
        with rc1:
            st.markdown(get_crop_category_svg(top1_info["category"]), unsafe_allow_html=True)
        with rc2:
            st.markdown(
                f"""
                <span class="km-badge">Top Statistical Match • {top1_info['category']}</span>
                <h2 style="margin:0.15rem 0; color:#225B42;">{top1_info['display_name']} <code>({result['predicted_crop']})</code></h2>
                <p style="margin:0.2rem 0;"><strong>{prob_badge}</strong></p>
                <p style="margin:0; color:#253B30;">{top1_info['description']}</p>
                """,
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

        st.info(advice["ml_model_scope_note"])

        # Personalized Farm Suitability Breakdown
        p1, p2 = st.columns(2)
        with p1:
            st.markdown('<div class="km-card-mint">', unsafe_allow_html=True)
            st.subheader("Why Suggested & Supporting Conditions")
            for item in advice["why_suggested"]:
                st.markdown(f"- {item}")
            for item in advice["supporting_conditions"]:
                st.markdown(f"- ✅ {item}")
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown('<div class="km-card-yellow">', unsafe_allow_html=True)
            st.subheader("What to Verify Before Sowing")
            for item in advice["verify_before_sowing"]:
                st.markdown(f"- 🔎 {item}")
            st.markdown("</div>", unsafe_allow_html=True)

        with p2:
            st.markdown('<div class="km-card-lavender">', unsafe_allow_html=True)
            st.subheader("Unsuitable Conditions & Risks")
            if advice["unsuitable_or_risks"]:
                for item in advice["unsuitable_or_risks"]:
                    st.markdown(f"- ⚠️ {item}")
            else:
                st.markdown("- No obvious conflicts detected against your recorded farm context, though local verification is still essential.")
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown('<div class="km-card">', unsafe_allow_html=True)
            st.subheader("Missing Farm Information")
            if advice["missing_information"]:
                for item in advice["missing_information"]:
                    st.markdown(f"- ❓ {item}")
            else:
                st.markdown("- Your My Farm profile fields are filled. Always pair with a local soil lab test.")
            st.markdown("</div>", unsafe_allow_html=True)

        # ML Top-3 & Probability Chart
        res_left, res_right = st.columns([1.15, 1])
        with res_left:
            st.markdown('<div class="km-card">', unsafe_allow_html=True)
            if result["supports_probabilities"]:
                st.plotly_chart(plot_top_probabilities(result["top_predictions"]), width="stretch")
            st.markdown("</div>", unsafe_allow_html=True)

        with res_right:
            st.markdown('<div class="km-card">', unsafe_allow_html=True)
            st.subheader("Top 3 ML Pattern Matches")
            top_rows = []
            for rank, item in enumerate(result["top_predictions"], start=1):
                c_info = get_crop_info(item["crop"])
                prob_val = item.get("probability")
                top_rows.append({
                    "Rank": f"#{rank}",
                    "Crop": c_info["display_name"],
                    "Label": item["crop"],
                    "Model Probability": f"{prob_val * 100:.2f}%" if prob_val is not None else "N/A",
                })
            st.dataframe(pd.DataFrame(top_rows), width="stretch", hide_index=True)
            tm = result.get("test_metrics", {})
            acc_txt = f"{tm['accuracy'] * 100:.2f}%" if "accuracy" in tm else "N/A"
            f1_txt = f"{tm['macro_f1'] * 100:.2f}%" if "macro_f1" in tm else "N/A"
            st.caption(
                f"Model: **{result['selected_model']}** (`v{result['model_version']}`) | "
                f"Test Accuracy: **{acc_txt}** | Macro F1: **{f1_txt}**"
            )
            st.markdown("</div>", unsafe_allow_html=True)

        # Input Soil & Climate Summary Strip
        st.subheader("Entered Soil & Climate Summary")
        s_cols = st.columns(7)
        for col, feat in zip(s_cols, EXPECTED_FEATURES):
            with col:
                st.markdown(
                    f'<div class="km-stat-tile"><div class="km-stat-label">{feat}</div>'
                    f'<div class="km-stat-value" style="font-size:1.15rem;">{result["cleaned_features"][feat]:.1f}</div></div>',
                    unsafe_allow_html=True,
                )

        # Download Reports
        st.subheader("📄 Download Prediction Report")
        model_info_summary = {
            "selected_model": result["selected_model"],
            "model_version": result["model_version"],
            "training_date": result["training_date"],
            "test_accuracy": result.get("test_metrics", {}).get("accuracy"),
            "test_macro_f1": result.get("test_metrics", {}).get("macro_f1"),
        }
        csv_bytes = generate_csv_report(
            entered_params=result["cleaned_features"],
            top_predictions=result["top_predictions"],
            model_info=model_info_summary,
            warnings=result["warnings"],
            generated_at=result["generated_at"],
        )
        pdf_bytes = generate_pdf_report(
            entered_params=result["cleaned_features"],
            top_predictions=result["top_predictions"],
            model_info=model_info_summary,
            warnings=result["warnings"],
            generated_at=result["generated_at"],
        )

        dl1, dl2 = st.columns(2)
        with dl1:
            st.download_button(
                label="⬇️ Download PDF Report (.pdf)",
                data=pdf_bytes,
                file_name=f"krishimitra_report_{result['predicted_crop']}.pdf",
                mime="application/pdf",
                width="stretch",
            )
        with dl2:
            st.download_button(
                label="⬇️ Download CSV Report (.csv)",
                data=csv_bytes,
                file_name=f"krishimitra_report_{result['predicted_crop']}.csv",
                mime="text/csv",
                width="stretch",
            )


def render_soil_analysis_page(
    df: pd.DataFrame,
    dataset_summary: dict[str, Any],
    metadata: dict[str, Any],
    lang: str,
) -> None:
    """Render Soil Health & Climate Analysis dashboard."""
    st.header(f"🧪 {get_text('nav_soil', lang)}")
    st.info(
        "Soil nutrient measurements (`N`, `P`, `K`) in the benchmark CSV do not specify lab units "
        "or soil types. Percentile positions compare your sample against the benchmark dataset "
        "distribution — **never** treat dataset medians as universal agronomic ideals."
    )

    last_pred = st.session_state.get("last_prediction")
    if last_pred:
        active_params = dict(last_pred["cleaned_features"])
        pred_ts = last_pred.get("generated_at")
        if st.session_state.get("soil_synced_timestamp") != pred_ts:
            for feat in EXPECTED_FEATURES:
                st.session_state[f"soil_adj_{feat}"] = float(active_params[feat])
            st.session_state["soil_synced_timestamp"] = pred_ts
        st.success(
            f"Inspecting active sample from Crop Advisor "
            f"(Top match: **{get_crop_info(last_pred['predicted_crop'])['display_name']}**)."
        )
    else:
        stats = dataset_summary["feature_stats"]
        active_params = {feat: float(stats[feat]["median"]) for feat in EXPECTED_FEATURES}
        st.caption("No prediction run yet — displaying dataset median profile. Run Crop Advisor or adjust values below.")

    with st.expander("Adjust Soil & Climate Parameters Locally", expanded=False):
        cols = st.columns(4)
        updated: dict[str, float] = {}
        for idx, feat in enumerate(EXPECTED_FEATURES):
            with cols[idx % 4]:
                updated[feat] = st.number_input(
                    FEATURE_DESCRIPTIONS[feat]["display_name"],
                    value=float(active_params[feat]),
                    key=f"soil_adj_{feat}",
                )
        val_check = validate_user_inputs(updated, metadata.get("train_feature_ranges"))
        if val_check.is_valid:
            active_params = val_check.cleaned_features
        else:
            for err in val_check.errors:
                st.error(err)

    m_cols = st.columns(7)
    for col, feat in zip(m_cols, EXPECTED_FEATURES):
        with col:
            st.metric(
                label=feat.upper() if len(feat) <= 2 else feat.title(),
                value=f"{active_params[feat]:.1f}",
            )

    c_left, c_right = st.columns(2)
    with c_left:
        st.markdown('<div class="km-card">', unsafe_allow_html=True)
        st.plotly_chart(
            plot_npk_comparison(active_params, dataset_summary["feature_stats"]),
            width="stretch",
        )
        st.markdown("</div>", unsafe_allow_html=True)
    with c_right:
        st.markdown('<div class="km-card">', unsafe_allow_html=True)
        st.plotly_chart(
            plot_feature_percentile_profile(active_params, df),
            width="stretch",
        )
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="km-card">', unsafe_allow_html=True)
    selected_feat = st.selectbox(
        "Inspect Detailed Benchmark Distribution for Feature:",
        options=EXPECTED_FEATURES,
        format_func=lambda f: f"{FEATURE_DESCRIPTIONS[f]['display_name']} ({f})",
    )
    st.plotly_chart(
        plot_feature_distribution_overlay(df, selected_feat, active_params[selected_feat]),
        width="stretch",
    )
    st.markdown("</div>", unsafe_allow_html=True)


def render_crop_library_page(df: pd.DataFrame, lang: str) -> None:
    """Render the pastel 22-crop factual Crop Library."""
    st.header(f"📚 {get_text('nav_crops', lang)} (22 Dataset Crops)")
    st.caption(
        "Factual profiles for all 22 crop labels present in the dataset, paired with observed "
        "medians from the CSV and verified reference links. No cultivation dosages or sowing calendars are invented."
    )

    all_crops = list_all_crops()
    categories = ["All Categories"] + sorted({c["category"] for c in all_crops})

    f1, f2 = st.columns([2, 1])
    with f1:
        search_query = st.text_input("Search crops by name or scientific name", placeholder="e.g., rice, chickpea, Malus...")
    with f2:
        selected_cat = st.selectbox("Filter by category", options=categories)

    filtered = []
    q = search_query.strip().lower()
    for crop in all_crops:
        if selected_cat != "All Categories" and crop["category"] != selected_cat:
            continue
        if q and q not in crop["display_name"].lower() and q not in crop["label"].lower() and q not in crop["scientific_name"].lower():
            continue
        filtered.append(crop)

    st.write(f"Showing **{len(filtered)}** of **{len(all_crops)}** dataset crops.")

    cols = st.columns(2)
    for idx, crop in enumerate(filtered):
        subset = df[df["label"] == crop["label"]]
        svg_badge = get_crop_category_svg(crop["category"])
        with cols[idx % 2]:
            st.markdown('<div class="km-card">', unsafe_allow_html=True)
            h_icon, h_text = st.columns([0.45, 3.2])
            with h_icon:
                st.markdown(svg_badge, unsafe_allow_html=True)
            with h_text:
                st.markdown(f'<span class="km-badge">{crop["category"]}</span>', unsafe_allow_html=True)
                st.subheader(f"{crop['display_name']} (`{crop['label']}`)")
                st.caption(f"Scientific Name: *{crop['scientific_name']}* | Dataset Samples: {len(subset)}")
            st.write(crop["description"])
            if not subset.empty:
                st.caption(
                    f"Observed dataset medians — N: {subset['N'].median():.0f}, "
                    f"P: {subset['P'].median():.0f}, K: {subset['K'].median():.0f}, "
                    f"Temp: {subset['temperature'].median():.1f}°C, "
                    f"Humidity: {subset['humidity'].median():.1f}%, "
                    f"pH: {subset['ph'].median():.2f}, "
                    f"Rainfall: {subset['rainfall'].median():.1f} mm"
                )
            if crop["reference_url"]:
                st.markdown(f"Reference: [{crop['reference_name']}]({crop['reference_url']})")
            st.markdown("</div>", unsafe_allow_html=True)


def render_model_insights_page(
    dataset_summary: dict[str, Any],
    metadata: dict[str, Any],
    lang: str,
) -> None:
    """Render real ML evaluation metrics, CV comparison, confusion matrix, and limitations."""
    st.header(f"📊 {get_text('nav_insights', lang)}")

    tm = metadata["test_metrics"]
    k1, k2, k3, k4 = st.columns(4)
    for col, (lbl, val) in zip(
        [k1, k2, k3, k4],
        [
            ("Held-Out Test Accuracy", f"{tm['accuracy'] * 100:.2f}%"),
            ("Macro Precision", f"{tm['macro_precision'] * 100:.2f}%"),
            ("Macro Recall", f"{tm['macro_recall'] * 100:.2f}%"),
            ("Macro F1-Score", f"{tm['macro_f1'] * 100:.2f}%"),
        ],
    ):
        with col:
            st.markdown(
                f'<div class="km-stat-tile"><div class="km-stat-label">{lbl}</div>'
                f'<div class="km-stat-value">{val}</div></div>',
                unsafe_allow_html=True,
            )

    st.markdown('<div class="km-card">', unsafe_allow_html=True)
    st.subheader("1. Training Cross-Validation Model Comparison (5-Fold Stratified)")
    st.caption(
        "Model selection was performed strictly on the 80% training split using 5-fold stratified "
        "cross-validation (`StandardScaler` fitted inside each fold to prevent data leakage)."
    )
    cv_df = pd.DataFrame(metadata["cv_comparison"])
    st.plotly_chart(plot_model_comparison(metadata["cv_comparison"]), width="stretch")
    st.dataframe(cv_df, width="stretch", hide_index=True)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="km-card">', unsafe_allow_html=True)
    st.subheader("2. Feature Importance & Explainability")
    st.plotly_chart(
        plot_feature_importance(
            metadata["feature_importances"],
            metadata.get("permutation_importances"),
        ),
        width="stretch",
    )
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="km-card">', unsafe_allow_html=True)
    st.subheader("3. Held-Out Test Set Confusion Matrix (20% Untouched Split)")
    st.plotly_chart(
        plot_confusion_matrix(metadata["confusion_matrix"], metadata["class_names"]),
        width="stretch",
    )
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="km-card">', unsafe_allow_html=True)
    st.subheader("4. Per-Class Classification Report (Test Set)")
    cls_dict = metadata["classification_report"]
    per_class_rows = []
    for label in metadata["class_names"]:
        metrics = cls_dict.get(label, {})
        per_class_rows.append({
            "Crop Class": label,
            "Precision": round(float(metrics.get("precision", 0.0)), 4),
            "Recall": round(float(metrics.get("recall", 0.0)), 4),
            "F1-Score": round(float(metrics.get("f1-score", 0.0)), 4),
            "Test Support": int(metrics.get("support", 0)),
        })
    st.dataframe(pd.DataFrame(per_class_rows), width="stretch", hide_index=True)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="km-card">', unsafe_allow_html=True)
    st.subheader("5. Dataset Audit & Summary Statistics")
    st.write(
        f"- **Rows:** {dataset_summary['row_count']} (Train: {metadata['train_row_count']}, Test: {metadata['test_row_count']})\n"
        f"- **Classes:** {dataset_summary['class_count']} balanced classes | **Duplicates:** {dataset_summary['duplicate_rows']} | **Missing:** {sum(dataset_summary['missing_values'].values())}"
    )
    stats_rows = []
    for feat in EXPECTED_FEATURES:
        s = dataset_summary["feature_stats"][feat]
        iqr_info = dataset_summary["iqr_outliers"][feat]
        stats_rows.append({
            "Feature": feat,
            "Min": s["min"],
            "Q25": s["q25"],
            "Median": s["median"],
            "Mean": s["mean"],
            "Q75": s["q75"],
            "Max": s["max"],
            "Std": s["std"],
            "IQR Outliers": iqr_info["outlier_count"],
        })
    st.dataframe(pd.DataFrame(stats_rows), width="stretch", hide_index=True)
    st.markdown("</div>", unsafe_allow_html=True)

    st.warning(
        "**Model Limitations (Model Card Summary):**\n"
        "- The 2,200-row benchmark has cleanly clustered numeric features per class, so random 80/20 holdout accuracy overstates performance on noisy real-world farm readings.\n"
        "- Real-world agronomic factors (soil texture, organic carbon, salinity, sowing season, irrigation, pest history, crop prices) are not included in the ML model.\n"
        "- Model predictions are educational decision support only — never a guarantee of yield or profitability."
    )


def render_about_page(metadata: dict[str, Any], lang: str) -> None:
    """Render About KrishiMitra & Technical Documentation page."""
    st.header(f"ℹ️ {get_text('nav_about', lang)} — {get_text('app_tagline', lang)}")

    st.markdown(
        """
        <div class="km-card-mint">
            <span class="km-badge">Doomsnight 2026 • GDG On Campus NSEC</span>
            <h3 style="margin:0.2rem 0;">Your Farm, Your Mitra</h3>
            <p style="margin:0;">
                KrishiMitra combines a validated scikit-learn crop pattern classifier with persistent
                SQLite farm profiles (Amar Jomi), multilingual Crop Journey timelines (Amar Fasal),
                actual farm expense tracking, and an offline Bengali/Hindi/English FAQ guide.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="km-card">', unsafe_allow_html=True)
        st.subheader("System Modules")
        st.markdown(
            "- **SQLite Persistence (`src/database.py`, `src/farm_profile.py`):** Stores farm profile, crop journeys, timeline logs, and expenses offline.\n"
            "- **Personalized Advisor (`src/personalized_advisor.py`):** Layers transparent irrigation, budget, season & rotation checks on top of the ML model.\n"
            "- **ML Pipeline (`src/model_training.py`, `src/predictor.py`):** Stratified 80/20 split, leak-free pipeline, 5-fold CV selection.\n"
            "- **Multilingual Support (`src/i18n.py`, `src/assistant.py`):** English, বাংলা, and हिन्दी offline UI & FAQ guardrails."
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="km-card">', unsafe_allow_html=True)
        st.subheader("Data Provenance & Scope")
        st.markdown(
            f"- **Primary Dataset Reference:** [Kaggle Crop Recommendation]({DATASET_SOURCES['primary_kaggle']})\n"
            f"- **Verified Mirror Used:** [Hugging Face Samarth-27]({DATASET_SOURCES['huggingface_mirror']})\n"
            f"- **Selected Model:** `{metadata.get('selected_model', 'N/A')}` (`v{metadata.get('model_version', '1.0.0')}`)\n"
            "- **Honesty Guarantee:** Zero fabricated weather feeds, market prices, yields, or chemical dosages."
        )
        st.markdown("</div>", unsafe_allow_html=True)

    st.info(EXPERIMENTAL_DISCLAIMER)


def main() -> None:
    """Main Streamlit application entry point."""
    inject_pastel_theme_css()

    try:
        df, dataset_summary = get_cached_dataset()
    except FileNotFoundError:
        st.error(get_text("missing_dataset_error"))
        st.code(get_missing_dataset_message(RAW_DATA_PATH), language="text")
        st.stop()
    except Exception as exc:
        st.error(f"Dataset validation error: {exc}")
        st.stop()

    try:
        _, metadata = get_cached_model()
    except ModelArtifactsMissingError:
        st.error(get_text("missing_model_error"))
        st.code(f"Expected model file: {MODEL_PATH}\nRun: python train_model.py", language="bash")
        st.stop()
    except Exception as exc:
        st.error(f"Failed to load model artifacts: {exc}")
        st.stop()

    farm_profile = get_active_farm_profile()
    active_page, lang_code = render_top_header_and_nav(dataset_summary, metadata, farm_profile)

    if active_page == "home":
        render_farmer_home_page(df, farm_profile, lang_code, navigate_to, _sync_prediction_inputs)
    elif active_page == "farm":
        render_my_farm_page(farm_profile, lang_code)
    elif active_page == "predict":
        render_prediction_page(df, metadata, farm_profile, lang_code)
    elif active_page == "journey":
        render_crop_journey_page(farm_profile, lang_code, navigate_to)
    elif active_page == "budget":
        render_budget_page(farm_profile, lang_code, navigate_to)
    elif active_page == "assistant":
        render_ask_krishimitra_page(lang_code)
    elif active_page == "soil":
        render_soil_analysis_page(df, dataset_summary, metadata, lang_code)
    elif active_page == "crops":
        render_crop_library_page(df, lang_code)
    elif active_page == "insights":
        render_model_insights_page(dataset_summary, metadata, lang_code)
    else:
        render_about_page(metadata, lang_code)


if __name__ == "__main__":
    main()
