"""Farmer-first UI pages: Home, My Farm, Crop Journey, Budget, and Ask KrishiMitra."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any, Callable

import pandas as pd
import streamlit as st

from src.assistant import answer_farmer_question, get_quick_questions
from src.budget_tracker import (
    EXPENSE_CATEGORIES,
    add_expense,
    delete_expense,
    list_expenses,
    summarize_budget,
)
from src.config import EXPECTED_FEATURES, PROJECT_ROOT
from src.crop_journey import (
    ALLOWED_EVENT_TYPES,
    ALLOWED_JOURNEY_STATUSES,
    add_timeline_event,
    create_crop_journey,
    delete_crop_journey,
    get_crop_timeline,
    list_crop_journeys,
    update_crop_journey,
)
from src.farm_profile import (
    ALLOWED_IRRIGATION_MODES,
    ALLOWED_LAND_UNITS,
    ALLOWED_LANGUAGES,
    ALLOWED_SEASONS,
    ALLOWED_SOIL_TYPES,
    save_farm_profile,
)
from src.i18n import SUPPORTED_LANGUAGES, get_text
from src.ui_components import get_hero_farm_svg, get_weather_illustration_svg

HERO_IMAGE_PATH: Path = PROJECT_ROOT / "assets" / "indian_farm_hero.png"


def _compute_real_reminders(
    farm_profile: dict[str, Any] | None,
    journeys: list[dict[str, Any]],
    budget_summary: dict[str, Any] | None,
) -> list[str]:
    """Generate honest, state-driven reminders from actual saved farm records only."""
    if farm_profile is None:
        return [
            "Complete your **My Farm (Amar Jomi)** profile so Crop Advisor can check irrigation, rotation, and budget fit.",
        ]

    reminders: list[str] = []
    if farm_profile.get("soil_type", "Unknown / Not Tested") == "Unknown / Not Tested":
        reminders.append(
            "Soil type is not recorded yet — consider getting a Soil Health Card at your nearest Krishi Vigyan Kendra (KVK)."
        )
    if farm_profile.get("irrigation_availability", "Unknown") == "Unknown":
        reminders.append(
            "Update your irrigation source in **My Farm** so Crop Advisor can flag water-sensitive crops."
        )
    if float(farm_profile.get("budget_inr", 0.0) or 0.0) <= 0:
        reminders.append(
            "Set your seasonal budget in **My Farm** to track remaining funds in **My Farming Budget**."
        )
    if not journeys:
        reminders.append(
            "Start your first crop record in **Amar Fasal (Crop Journey)** to keep sowing, watering, and fertilizer dates."
        )
    else:
        active_count = sum(1 for j in journeys if j["status"] == "Active")
        if active_count > 0:
            reminders.append(
                f"You have **{active_count}** active crop record(s) in **Crop Journey** — log recent watering or field observations."
            )
    if budget_summary and budget_summary.get("is_over_budget"):
        reminders.append(
            f"Budget alert: Recorded expenses (Rs. {budget_summary['total_spent_inr']:,.0f}) exceed your recorded budget "
            f"(Rs. {budget_summary['budget_inr']:,.0f})."
        )
    return reminders


def render_weather_section(df: pd.DataFrame, sync_inputs_fn: Callable[[dict[str, float]], None]) -> None:
    """Render an honest pastel weather card with optional manual weather entry."""
    manual_weather = st.session_state.get("manual_weather")
    if manual_weather:
        weather_status = "Manual Weather Profile (User-Entered)"
        weather_summary = (
            f"Temperature: **{manual_weather['temperature']:.1f} °C** | "
            f"Humidity: **{manual_weather['humidity']:.1f} %** | "
            f"Rainfall: **{manual_weather['rainfall']:.1f} mm**"
        )
    else:
        weather_status = "Live Weather API: Not Configured (Offline Mode)"
        weather_summary = (
            "No live weather feed is connected. You can optionally enter today's local weather below "
            "to pre-fill **Crop Advisor**."
        )

    st.markdown('<div class="km-card-sky">', unsafe_allow_html=True)
    w_col1, w_col2 = st.columns([0.9, 3.6])
    with w_col1:
        st.markdown(get_weather_illustration_svg(), unsafe_allow_html=True)
    with w_col2:
        st.markdown(f'<span class="km-badge">{weather_status}</span>', unsafe_allow_html=True)
        st.markdown("### Local Weather Context")
        st.markdown(weather_summary)
    st.markdown("</div>", unsafe_allow_html=True)

    with st.expander("Enter Optional Manual Weather Profile", expanded=False):
        with st.form("manual_weather_form"):
            wc1, wc2, wc3 = st.columns(3)
            default_temp = float(manual_weather["temperature"]) if manual_weather else float(df["temperature"].median())
            default_hum = float(manual_weather["humidity"]) if manual_weather else float(df["humidity"].median())
            default_rain = float(manual_weather["rainfall"]) if manual_weather else float(df["rainfall"].median())
            with wc1:
                w_temp = st.number_input("Observed Temperature (°C)", min_value=-50.0, max_value=70.0, value=default_temp, step=0.5)
            with wc2:
                w_hum = st.number_input("Observed Humidity (%)", min_value=0.0, max_value=100.0, value=default_hum, step=0.5)
            with wc3:
                w_rain = st.number_input("Observed Rainfall (mm)", min_value=0.0, max_value=5000.0, value=default_rain, step=1.0)
            apply_weather = st.form_submit_button("Apply Weather to Crop Advisor", width="stretch")

        if apply_weather:
            st.session_state["manual_weather"] = {
                "temperature": float(w_temp),
                "humidity": float(w_hum),
                "rainfall": float(w_rain),
            }
            current = st.session_state.get("form_inputs", {feat: float(df[feat].median()) for feat in EXPECTED_FEATURES})
            current.update(st.session_state["manual_weather"])
            sync_inputs_fn(current)
            st.success("Manual weather profile applied to Crop Advisor.")
            st.rerun()


def render_farmer_home_page(
    df: pd.DataFrame,
    farm_profile: dict[str, Any] | None,
    lang: str,
    navigate_fn: Callable[[str], None],
    sync_inputs_fn: Callable[[dict[str, float]], None],
) -> None:
    """Render the farmer-first companion homepage."""
    # Personalized friendly greeting
    if farm_profile:
        farmer_name = farm_profile.get("farmer_name", "").strip()
        place_parts = [p for p in (farm_profile.get("village", ""), farm_profile.get("district", "")) if p]
        place_str = ", ".join(place_parts)
        if farmer_name and place_str:
            greeting = f"Namaste, {farmer_name} ({place_str})!"
        elif farmer_name:
            greeting = f"Namaste, {farmer_name}!"
        elif place_str:
            greeting = f"Welcome back to your farm in {place_str}!"
        else:
            greeting = get_text("hero_welcome", lang)
    else:
        greeting = get_text("hero_welcome", lang)

    # Hero Section
    st.markdown('<div class="km-hero-card">', unsafe_allow_html=True)
    h_left, h_right = st.columns([1.3, 1])
    with h_left:
        st.markdown(
            f"""
            <span class="km-hero-eyebrow">🌱 {get_text("app_tagline", lang)}</span>
            <h1 class="km-hero-heading">{greeting}</h1>
            <p>{get_text("hero_sub", lang)}</p>
            """,
            unsafe_allow_html=True,
        )
        st.write("")
        c1, c2 = st.columns(2)
        with c1:
            if st.button(f"🌱 {get_text('nav_predict', lang)} →", key="home_cta_predict", type="primary", width="stretch"):
                navigate_fn("predict")
        with c2:
            farm_cta_label = f"🌾 {get_text('nav_farm', lang)}" if farm_profile else "🌾 Set Up My Farm (Amar Jomi)"
            if st.button(farm_cta_label, key="home_cta_farm", type="secondary", width="stretch"):
                navigate_fn("farm")
    with h_right:
        if HERO_IMAGE_PATH.exists():
            st.image(str(HERO_IMAGE_PATH), use_container_width=True)
        else:
            st.markdown(get_hero_farm_svg(), unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(
        f'<div class="km-disclaimer"><strong>{get_text("app_title", lang)}:</strong> '
        f'{get_text("disclaimer_banner", lang)}</div>',
        unsafe_allow_html=True,
    )

    # Load real saved SQLite summaries for farmer cards
    journeys = list_crop_journeys(farm_profile["id"]) if farm_profile else []
    budget_summary = (
        summarize_budget(farm_profile["id"], float(farm_profile.get("budget_inr", 0.0)))
        if farm_profile
        else None
    )

    # Farmer Companion Summary Cards (My Farm, Crop Journey, Budget, Ask KrishiMitra)
    r1c1, r1c2 = st.columns(2)
    with r1c1:
        st.markdown('<div class="km-card-mint">', unsafe_allow_html=True)
        st.markdown(f'<span class="km-badge">{get_text("my_farm_title", lang)}</span>', unsafe_allow_html=True)
        if farm_profile:
            loc = ", ".join([p for p in (farm_profile["village"], farm_profile["district"], farm_profile["state"]) if p]) or "Location not set"
            st.subheader(f"{farm_profile['land_area']:g} {farm_profile['land_unit']} • {farm_profile['current_season']}")
            st.write(
                f"- **Location:** {loc}\n"
                f"- **Irrigation:** {farm_profile['irrigation_availability']}\n"
                f"- **Soil Type:** {farm_profile['soil_type']}\n"
                f"- **Previous Crop:** {farm_profile['previous_crop'] or 'Not recorded'}"
            )
        else:
            st.subheader("Set up your farm profile")
            st.write("Save your land size, water source, soil type, season, and budget once — edit anytime.")
        st.markdown("</div>", unsafe_allow_html=True)
        if st.button(f"Open {get_text('nav_farm', lang)}", key="home_card_farm", width="stretch"):
            navigate_fn("farm")

    with r1c2:
        st.markdown('<div class="km-card-yellow">', unsafe_allow_html=True)
        st.markdown(f'<span class="km-badge">{get_text("crop_journey_title", lang)}</span>', unsafe_allow_html=True)
        if journeys:
            latest = journeys[0]
            active_n = sum(1 for j in journeys if j["status"] == "Active")
            st.subheader(f"{len(journeys)} Crop Record(s) • {active_n} Active")
            st.write(
                f"Latest: **{latest['crop_name']}** ({latest['status']})  \n"
                f"Sowed on `{latest['sowing_date']}` ({latest['land_area']:g} {latest['land_unit']})."
            )
        else:
            st.subheader("No crop records yet")
            st.write("Record sowing date, watering, fertilizers, and field observations in your own language.")
        st.markdown("</div>", unsafe_allow_html=True)
        if st.button(f"Open {get_text('nav_journey', lang)}", key="home_card_journey", width="stretch"):
            navigate_fn("journey")

    r2c1, r2c2 = st.columns(2)
    with r2c1:
        st.markdown('<div class="km-card-lavender">', unsafe_allow_html=True)
        st.markdown(f'<span class="km-badge">{get_text("budget_title", lang)}</span>', unsafe_allow_html=True)
        if budget_summary:
            st.subheader(f"Spent: Rs. {budget_summary['total_spent_inr']:,.0f}")
            st.write(
                f"- **Recorded Budget:** Rs. {budget_summary['budget_inr']:,.0f}\n"
                f"- **Remaining Balance:** Rs. {budget_summary['remaining_inr']:,.0f}\n"
                f"- **Logged Entries:** {budget_summary['expense_count']}"
            )
        else:
            st.subheader("Track real farm expenses")
            st.write("Log seeds, fertilizer, irrigation, labour, and pesticide costs to watch your remaining budget.")
        st.markdown("</div>", unsafe_allow_html=True)
        if st.button(f"Open {get_text('nav_budget', lang)}", key="home_card_budget", width="stretch"):
            navigate_fn("budget")

    with r2c2:
        st.markdown('<div class="km-card-sky">', unsafe_allow_html=True)
        st.markdown(f'<span class="km-badge">{get_text("ask_title", lang)}</span>', unsafe_allow_html=True)
        st.subheader("Simple Help in বাংলা / हिन्दी / English")
        st.write(
            "Ask basic farming questions offline, learn how soil testing and crop rotation work, "
            "and know when to contact your local Krishi Vigyan Kendra (KVK)."
        )
        st.markdown("</div>", unsafe_allow_html=True)
        if st.button(f"Open {get_text('nav_assistant', lang)}", key="home_card_assistant", width="stretch"):
            navigate_fn("assistant")

    # Relevant Reminders
    reminders = _compute_real_reminders(farm_profile, journeys, budget_summary)
    st.markdown('<div class="km-card">', unsafe_allow_html=True)
    st.subheader("🔔 Helpful Reminders for Your Farm")
    for rem in reminders:
        st.markdown(f"- {rem}")
    st.markdown("</div>", unsafe_allow_html=True)

    # Weather Context Card
    render_weather_section(df, sync_inputs_fn)


def render_my_farm_page(
    farm_profile: dict[str, Any] | None,
    lang: str,
) -> None:
    """Render My Farm - Amar Jomi onboarding and persistent SQLite profile editor."""
    st.header(f"🌾 {get_text('my_farm_title', lang)}")
    st.write(get_text("my_farm_subtitle", lang))

    existing = farm_profile or {}
    with st.form("my_farm_form"):
        c1, c2 = st.columns(2)
        with c1:
            farmer_name = st.text_input(
                "Your Preferred Name (Optional)",
                value=str(existing.get("farmer_name", "")),
                placeholder="e.g., Ramesh / অমিত (not required)",
            )
            village = st.text_input(
                "Village / Town",
                value=str(existing.get("village", "")),
                placeholder="e.g., Sonarpur",
            )
            district = st.text_input(
                "District",
                value=str(existing.get("district", "")),
                placeholder="e.g., South 24 Parganas",
            )
            state = st.text_input(
                "State",
                value=str(existing.get("state", "")),
                placeholder="e.g., West Bengal",
            )
            cur_lang = str(existing.get("preferred_language", lang))
            lang_idx = list(ALLOWED_LANGUAGES).index(cur_lang) if cur_lang in ALLOWED_LANGUAGES else 0
            preferred_language = st.selectbox(
                "Preferred Language",
                options=list(ALLOWED_LANGUAGES),
                index=lang_idx,
                format_func=lambda code: SUPPORTED_LANGUAGES[code],
            )
        with c2:
            l1, l2 = st.columns([1.3, 1])
            with l1:
                land_area = st.number_input(
                    "Land Area",
                    min_value=0.0,
                    max_value=10000.0,
                    value=float(existing.get("land_area", 0.0)),
                    step=0.5,
                )
            with l2:
                cur_unit = str(existing.get("land_unit", "bigha"))
                unit_idx = list(ALLOWED_LAND_UNITS).index(cur_unit) if cur_unit in ALLOWED_LAND_UNITS else 0
                land_unit = st.selectbox(
                    "Land Unit",
                    options=list(ALLOWED_LAND_UNITS),
                    index=unit_idx,
                    help="Local bigha/katha sizes vary by state; KrishiMitra stores your unit directly.",
                )

            cur_soil = str(existing.get("soil_type", "Unknown / Not Tested"))
            soil_idx = list(ALLOWED_SOIL_TYPES).index(cur_soil) if cur_soil in ALLOWED_SOIL_TYPES else 0
            soil_type = st.selectbox("Soil Type (if known)", options=list(ALLOWED_SOIL_TYPES), index=soil_idx)

            cur_irr = str(existing.get("irrigation_availability", "Unknown"))
            irr_idx = list(ALLOWED_IRRIGATION_MODES).index(cur_irr) if cur_irr in ALLOWED_IRRIGATION_MODES else 0
            irrigation = st.selectbox("Irrigation Availability", options=list(ALLOWED_IRRIGATION_MODES), index=irr_idx)

            budget_inr = st.number_input(
                "Available Farming Budget (Rs.)",
                min_value=0.0,
                max_value=10000000.0,
                value=float(existing.get("budget_inr", 0.0)),
                step=500.0,
            )
            previous_crop = st.text_input(
                "Previous Crop Grown on This Land",
                value=str(existing.get("previous_crop", "")),
                placeholder="e.g., rice, mustard, potato",
            )
            cur_season = str(existing.get("current_season", "Kharif (Monsoon)"))
            season_idx = list(ALLOWED_SEASONS).index(cur_season) if cur_season in ALLOWED_SEASONS else 0
            current_season = st.selectbox("Current Farming Season", options=list(ALLOWED_SEASONS), index=season_idx)

        saved_clicked = st.form_submit_button(
            get_text("save_farm_btn", lang),
            type="primary",
            width="stretch",
        )

    if saved_clicked:
        try:
            saved = save_farm_profile(
                {
                    "farmer_name": farmer_name,
                    "village": village,
                    "district": district,
                    "state": state,
                    "preferred_language": preferred_language,
                    "land_area": land_area,
                    "land_unit": land_unit,
                    "soil_type": soil_type,
                    "irrigation_availability": irrigation,
                    "budget_inr": budget_inr,
                    "previous_crop": previous_crop,
                    "current_season": current_season,
                },
                profile_id=existing.get("id"),
            )
            st.session_state["ui_language"] = saved["preferred_language"]
            st.success("Your farm profile has been saved locally! Crop Advisor, Journey, and Budget will now use it.")
            st.rerun()
        except ValueError as err:
            st.error(f"Could not save farm profile: {err}")


def render_crop_journey_page(
    farm_profile: dict[str, Any] | None,
    lang: str,
    navigate_fn: Callable[[str], None],
) -> None:
    """Render Amar Fasal - Crop Journey records and multilingual timeline."""
    st.header(f"📅 {get_text('crop_journey_title', lang)}")
    st.write(get_text("crop_journey_subtitle", lang))

    if farm_profile is None:
        st.info("Please save your **My Farm (Amar Jomi)** profile first so crop journeys stay linked to your farm.")
        if st.button("Go to My Farm Setup →", type="primary"):
            navigate_fn("farm")
        return

    with st.expander("➕ Start a New Crop Record", expanded=False):
        with st.form("new_crop_journey_form"):
            jc1, jc2, jc3 = st.columns(3)
            with jc1:
                j_crop = st.text_input("Crop Name", placeholder="e.g., Rice (Aman), Mustard")
                j_sow = st.date_input("Sowing Date", value=date.today())
            with jc2:
                j_area = st.number_input(
                    "Land Area Used",
                    min_value=0.0,
                    max_value=10000.0,
                    value=float(farm_profile.get("land_area", 1.0) or 1.0),
                    step=0.5,
                )
                j_unit = st.selectbox(
                    "Unit",
                    options=list(ALLOWED_LAND_UNITS),
                    index=list(ALLOWED_LAND_UNITS).index(farm_profile.get("land_unit", "bigha")),
                )
            with jc3:
                j_seed = st.text_input("Seed Variety / Source", placeholder="e.g., Swarna / KVK certified")
                j_status = st.selectbox("Status", options=list(ALLOWED_JOURNEY_STATUSES), index=1)
            j_notes = st.text_area(
                "Notes (write in English, বাংলা, or हिन्दी)",
                placeholder="e.g., জমি তৈরি করে রোপণ করা হলো / बुवाई पूरी हुई",
            )
            create_btn = st.form_submit_button("Save Crop Record", type="primary", width="stretch")

        if create_btn:
            try:
                create_crop_journey(
                    farm_id=farm_profile["id"],
                    crop_name=j_crop,
                    sowing_date=j_sow.isoformat(),
                    land_area=j_area,
                    land_unit=j_unit,
                    seed_info=j_seed,
                    status=j_status,
                    notes=j_notes,
                    language=lang,
                )
                st.success(f"Added crop journey for **{j_crop}**!")
                st.rerun()
            except ValueError as err:
                st.error(str(err))

    journeys = list_crop_journeys(farm_profile["id"])
    if not journeys:
        st.info("No crop journeys recorded yet. Open **Start a New Crop Record** above to begin.")
        return

    journey_map = {
        f"{j['crop_name']} — Sowed {j['sowing_date']} ({j['status']}) [#{j['id']}]": j
        for j in journeys
    }
    selected_label = st.selectbox("Select Crop Record to View / Update", options=list(journey_map.keys()))
    active_j = journey_map[selected_label]

    st.markdown('<div class="km-card-mint">', unsafe_allow_html=True)
    st.subheader(f"🌱 {active_j['crop_name']} ({active_j['status']})")
    st.write(
        f"- **Sowing Date:** `{active_j['sowing_date']}` | **Land:** {active_j['land_area']:g} {active_j['land_unit']}\n"
        f"- **Seed Info:** {active_j['seed_info'] or 'Not specified'} | "
        f"**Harvest Date:** {active_j['harvest_date'] or 'Not harvested yet'}"
    )
    if active_j["notes"]:
        st.caption(f"Notes: {active_j['notes']}")
    st.markdown("</div>", unsafe_allow_html=True)

    col_log, col_timeline = st.columns([1, 1.2])
    with col_log:
        with st.form("add_timeline_event_form"):
            st.subheader("Add Timeline Entry")
            ev_type = st.selectbox("Activity / Observation Type", options=list(ALLOWED_EVENT_TYPES), index=1)
            ev_date = st.date_input("Date", value=date.today())
            ev_title = st.text_input("Short Summary", placeholder="e.g., First irrigation / Urea top-dress / Leaf spots seen")
            ev_details = st.text_area("Details (English / বাংলা / हिन्दी)", placeholder="Record observations or questions for KVK...")
            add_ev = st.form_submit_button("Add to Crop Timeline", type="primary", width="stretch")

        if add_ev:
            try:
                add_timeline_event(
                    journey_id=active_j["id"],
                    event_date=ev_date.isoformat(),
                    event_type=ev_type,
                    title=ev_title,
                    details=ev_details,
                    language=lang,
                )
                st.success("Timeline entry added!")
                st.rerun()
            except ValueError as err:
                st.error(str(err))

        with st.expander("Update Status or Remove Record", expanded=False):
            with st.form("update_journey_status_form"):
                u_status = st.selectbox(
                    "Status",
                    options=list(ALLOWED_JOURNEY_STATUSES),
                    index=list(ALLOWED_JOURNEY_STATUSES).index(active_j["status"]),
                )
                u_harvest = st.text_input("Harvest Date (YYYY-MM-DD, optional)", value=active_j["harvest_date"])
                u_notes = st.text_area("Notes", value=active_j["notes"])
                if st.form_submit_button("Update Crop Record", width="stretch"):
                    update_crop_journey(active_j["id"], status=u_status, harvest_date=u_harvest, notes=u_notes)
                    st.success("Updated crop record.")
                    st.rerun()
            if st.button("Delete This Crop Record", key=f"del_journey_{active_j['id']}", width="stretch"):
                delete_crop_journey(active_j["id"])
                st.warning("Crop record deleted.")
                st.rerun()

    with col_timeline:
        st.subheader("Crop Timeline")
        events = get_crop_timeline(active_j["id"])
        for ev in events:
            st.markdown(
                f"""
                <div class="km-timeline-item">
                    <span class="km-badge">{ev['event_type']} • {ev['event_date']}</span>
                    <div style="font-weight:700; color:#225B42;">{ev['title']}</div>
                    <div style="color:#253B30; font-size:0.95rem;">{ev['details'] or ''}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_budget_page(
    farm_profile: dict[str, Any] | None,
    lang: str,
    navigate_fn: Callable[[str], None],
) -> None:
    """Render My Farming Budget expense tracker."""
    st.header(f"💰 {get_text('budget_title', lang)}")
    st.write(get_text("budget_subtitle", lang))

    if farm_profile is None:
        st.info("Please save your **My Farm (Amar Jomi)** profile first so expenses and budget are saved to your farm.")
        if st.button("Go to My Farm Setup →", type="primary"):
            navigate_fn("farm")
        return

    budget_val = float(farm_profile.get("budget_inr", 0.0) or 0.0)
    summary = summarize_budget(farm_profile["id"], total_budget_inr=budget_val)
    journeys = list_crop_journeys(farm_profile["id"])

    k1, k2, k3 = st.columns(3)
    for col, (lbl, val) in zip(
        [k1, k2, k3],
        [
            ("Available Budget", f"Rs. {summary['budget_inr']:,.0f}"),
            ("Actual Total Spent", f"Rs. {summary['total_spent_inr']:,.0f}"),
            ("Remaining Balance", f"Rs. {summary['remaining_inr']:,.0f}"),
        ],
    ):
        with col:
            st.markdown(
                f'<div class="km-stat-tile"><div class="km-stat-label">{lbl}</div>'
                f'<div class="km-stat-value">{val}</div></div>',
                unsafe_allow_html=True,
            )

    if summary["is_over_budget"]:
        st.warning("Your recorded expenditure has exceeded your recorded farming budget.")
    st.caption(summary["estimate_notice"])

    col_form, col_breakdown = st.columns([1, 1.2])
    with col_form:
        with st.form("add_expense_form"):
            st.subheader("Add Farm Expense")
            e_cat = st.selectbox("Expense Category", options=list(EXPENSE_CATEGORIES))
            e_amt = st.number_input("Amount Spent (Rs.)", min_value=1.0, max_value=10000000.0, value=500.0, step=50.0)
            e_date = st.date_input("Expense Date", value=date.today())
            journey_options = {"None (General Farm Expense)": None}
            for j in journeys:
                journey_options[f"{j['crop_name']} ({j['sowing_date']})"] = j["id"]
            e_journey_lbl = st.selectbox("Link to Crop Journey (Optional)", options=list(journey_options.keys()))
            e_desc = st.text_input("Notes / Description", placeholder="e.g., 10 kg seed bag, 2 labour days")
            add_exp = st.form_submit_button("Save Expense", type="primary", width="stretch")

        if add_exp:
            try:
                add_expense(
                    farm_id=farm_profile["id"],
                    expense_date=e_date.isoformat(),
                    category=e_cat,
                    amount_inr=e_amt,
                    description=e_desc,
                    journey_id=journey_options[e_journey_lbl],
                )
                st.success(f"Saved Rs. {e_amt:,.0f} under **{e_cat}**.")
                st.rerun()
            except ValueError as err:
                st.error(str(err))

    with col_breakdown:
        st.markdown('<div class="km-card">', unsafe_allow_html=True)
        st.subheader("Actual Spending by Category")
        cat_rows = [
            {"Category": cat, "Actual Spent (Rs.)": amt}
            for cat, amt in summary["by_category"].items()
        ]
        st.dataframe(pd.DataFrame(cat_rows), width="stretch", hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)

        expenses = list_expenses(farm_profile["id"])
        if expenses:
            st.subheader("Recorded Expense History")
            exp_df = pd.DataFrame([
                {
                    "ID": e["id"],
                    "Date": e["expense_date"],
                    "Category": e["category"],
                    "Amount (Rs.)": e["amount_inr"],
                    "Description": e["description"],
                }
                for e in expenses
            ])
            st.dataframe(exp_df, width="stretch", hide_index=True)
            del_id = st.selectbox(
                "Remove an expense entry (if entered by mistake):",
                options=[e["id"] for e in expenses],
                format_func=lambda eid: next(
                    f"#{e['id']} — {e['category']} Rs. {e['amount_inr']:,.0f} ({e['expense_date']})"
                    for e in expenses
                    if e["id"] == eid
                ),
            )
            if st.button("Delete Selected Expense", key="btn_delete_expense"):
                delete_expense(del_id)
                st.success("Expense deleted.")
                st.rerun()


def render_ask_krishimitra_page(lang: str) -> None:
    """Render Ask KrishiMitra offline multilingual FAQ & safety guide."""
    st.header(f"💬 {get_text('ask_title', lang)}")
    st.write(get_text("ask_subtitle", lang))

    st.info(
        "**Mode:** Offline FAQ & Guided Farming Assistant (No external AI API configured). "
        "For leaf diseases, pest outbreaks, chemical doses, or local market prices, KrishiMitra "
        "always advises consulting your local **Krishi Vigyan Kendra (KVK)**."
    )

    quick_items = get_quick_questions(lang)
    st.subheader("Common Farmer Questions")
    q_cols = st.columns(2)
    for idx, item in enumerate(quick_items):
        with q_cols[idx % 2]:
            if st.button(item["question"], key=f"faq_chip_{item['id']}", width="stretch"):
                st.session_state["assistant_query"] = item["question"]

    with st.form("ask_krishimitra_form"):
        user_q = st.text_input(
            "Ask your question (English, বাংলা, or हिन्दी)",
            value=str(st.session_state.get("assistant_query", "")),
            placeholder="e.g., How should I test my soil? / মাটি পরীক্ষা কীভাবে করব? / सिंचाई क्यों जरूरी है?",
        )
        ask_btn = st.form_submit_button("Get Answer", type="primary", width="stretch")

    if ask_btn:
        st.session_state["assistant_query"] = user_q

    active_q = str(st.session_state.get("assistant_query", "")).strip()
    if active_q:
        resp = answer_farmer_question(active_q, lang=lang)
        if resp["is_high_risk"]:
            st.warning(resp["answer"])
        else:
            st.markdown(
                f'<div class="km-card-mint"><span class="km-badge">{resp["mode"]}</span>'
                f'<div style="margin-top:0.35rem;">{resp["answer"]}</div></div>',
                unsafe_allow_html=True,
            )
            if resp["recommend_kvk"]:
                st.caption("Tip: Contact your nearest Krishi Vigyan Kendra (KVK) for local verification.")
