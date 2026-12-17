import pytest

from backend.main import api_home_summary
from demo import check_frontend, check_walkthrough, seed_demo


def test_competition_farm(tmp_path, monkeypatch):
    monkeypatch.setenv("KRISHIMITRA_DB_PATH", str(tmp_path / "demo.db"))
    seed_demo()
    for lang in ("en", "bn", "hi"):
        summary = api_home_summary(lang)
        assert summary["profile"]["farmer_name"] == "Asha"
        assert summary["journeys_count"] == 1
        assert summary["budget_summary"]["remaining_inr"] == 17200


def test_demo_build_check(tmp_path):
    with pytest.raises(SystemExit, match="npm --prefix frontend run build"):
        check_frontend(tmp_path)
    index = tmp_path / "index.html"
    index.write_text("<head></head>", encoding="utf-8")
    with pytest.raises(SystemExit, match="Invalid frontend"):
        check_frontend(tmp_path)
    index.write_text('<head><script src="/assets/app.js"></script>'
                     '<link rel="stylesheet" href="/assets/app.css"></head>', encoding="utf-8")
    assets = tmp_path / "assets"
    assets.mkdir()
    with pytest.raises(SystemExit, match="app.js"):
        check_frontend(tmp_path)
    (assets / "app.js").write_text("init()")
    (assets / "app.css").touch()
    with pytest.raises(SystemExit, match="app.css"):
        check_frontend(tmp_path)
    (assets / "app.css").write_text("body {}")
    check_frontend(tmp_path)


def test_demo_walkthrough(tmp_path, monkeypatch):
    monkeypatch.setenv("KRISHIMITRA_DB_PATH", str(tmp_path / "demo.db"))
    seed_demo()
    check_walkthrough()
    monkeypatch.setattr("backend.main.api_advisor_predict",
                        lambda payload: {"ml_result": {"top_predictions": []}})
    with pytest.raises(SystemExit, match="Unexpected crop ranking"):
        check_walkthrough()
