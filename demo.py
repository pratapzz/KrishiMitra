"""Run an isolated single-presenter demo with a new SQLite file per launch."""
import argparse
import re
from datetime import date, timedelta
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import uvicorn


def seed_demo():
    from backend.main import (api_save_farm, api_create_journey, api_add_expense,
                              api_add_timeline_event, health_check)
    from backend.schemas import (FarmProfilePayload, CropJourneyCreatePayload,
                                 ExpenseCreatePayload, TimelineEventPayload)
    health_check()
    def ago(days):
        return (date.today() - timedelta(days=days)).isoformat()

    api_save_farm(FarmProfilePayload(
        farmer_name="Asha", village="Barasat", district="North 24 Parganas",
        state="West Bengal", land_area=3, budget_inr=24000, soil_type="Alluvial",
        irrigation_availability="Canal / Pond Available", previous_crop="rice",
        current_season="Rabi (Winter)"))
    journey = api_create_journey(CropJourneyCreatePayload(
        crop_name="Wheat", sowing_date=ago(28), land_area=2))["journey"]
    api_add_timeline_event(journey["id"], TimelineEventPayload(
        event_date=ago(5), event_type="Watering", title="First irrigation"))
    for category, amount, days in [("Seeds", 3200, 28), ("Labour", 2400, 27),
                                   ("Irrigation", 1200, 5)]:
        api_add_expense(ExpenseCreatePayload(
            expense_date=ago(days), category=category, amount_inr=amount,
            journey_id=journey["id"]))


def check_frontend(dist: Path) -> None:
    """Catch incomplete Vite builds before the presenter opens a blank page."""
    rebuild = "Run npm --prefix frontend run build"
    index = dist / "index.html"
    if not index.is_file():
        raise SystemExit(f"Missing frontend index. {rebuild}")
    html = index.read_text(encoding="utf-8")
    assets = re.findall(r'(?:src|href)="(/assets/[^"]+)"', html)
    if "<head>" not in html or not any(asset.endswith(".js") for asset in assets):
        raise SystemExit(f"Invalid frontend index. {rebuild}")
    for asset in assets:
        path = dist / asset.lstrip("/")
        if not path.is_file() or not path.stat().st_size:
            raise SystemExit(f"Missing or empty {asset}. {rebuild}")


def check_walkthrough() -> None:
    """Verify the advertised demo against the temporary farm and real classifier."""
    from backend.main import api_advisor_example, api_advisor_predict, api_home_summary
    from backend.schemas import PredictionInputPayload

    for lang in ("en", "bn", "hi"):
        summary = api_home_summary(lang)
        if (not summary["profile"] or summary["profile"]["farmer_name"] != "Asha"
                or summary["journeys_count"] != 1
                or summary["budget_summary"]["remaining_inr"] != 17200):
            raise SystemExit(f"Unexpected demo farm or budget in {lang}. Check demo.py seed data.")

    example = api_advisor_example(cursor=0)
    result = api_advisor_predict(PredictionInputPayload(**example["inputs"]))
    top = result["ml_result"]["top_predictions"]
    if len(top) != 3 or top[0]["crop"].lower() != "rice":
        raise SystemExit("Unexpected crop ranking. Check the dataset and trained model against DEMO.md.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the demo and exit without serving.")
    args = parser.parse_args()
    check_frontend(Path(__file__).resolve().parent / "frontend" / "dist")
    with TemporaryDirectory(prefix="krishimitra-") as folder:
        os.environ["KRISHIMITRA_DB_PATH"] = str(Path(folder) / "demo.db")
        os.environ["KRISHIMITRA_DEMO"] = "1"
        seed_demo()
        if args.check:
            check_walkthrough()
            print("Demo check passed. Frontend, farm, budget and rice prediction verified.")
        else:
            uvicorn.run("backend.main:app", host="127.0.0.1", port=8766)
