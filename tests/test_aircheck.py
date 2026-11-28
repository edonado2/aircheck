import pytest

from aircheck.__main__ import report
from aircheck.aqi import GROUPS, advice, category


@pytest.mark.parametrize("aqi, label", [
    (0, "Good"), (50, "Good"), (51, "Moderate"), (100, "Moderate"),
    (101, "Unhealthy for Sensitive Groups"), (150, "Unhealthy for Sensitive Groups"),
    (151, "Unhealthy"), (200, "Unhealthy"), (201, "Very Unhealthy"),
    (300, "Very Unhealthy"), (301, "Hazardous"), (999, "Hazardous"),
])
def test_category_boundaries(aqi, label):
    assert category(aqi)[0] == label


def test_invalid_inputs():
    with pytest.raises(ValueError):
        category(-1)
    with pytest.raises(ValueError):
        advice(50, "unknown")


def test_advice_depends_on_group():
    assert advice(60, "asthma") != advice(60, "general")
    assert any("inhaler" in line.lower() for line in advice(120, "asthma"))
    assert any("children" in line.lower() for line in advice(120, "household"))
    assert any("indoors" in line.lower() for line in advice(220, "general"))
    assert all(GROUPS[group] for group in GROUPS)


def test_report_without_network(monkeypatch):
    monkeypatch.setattr("aircheck.__main__.geocode", lambda name: [
        {"name": "Madrid", "latitude": 40.42, "longitude": -3.70, "country": "Spain", "admin1": "Madrid"}
    ])
    monkeypatch.setattr("aircheck.__main__.air_quality", lambda lat, lon: {
        "timezone": "Europe/Madrid",
        "current": {"us_aqi": 89, "pm2_5": 23.9, "pm10": 26.6, "ozone": 9.0,
                    "nitrogen_dioxide": 56.4, "time": "2026-11-28T18:00"},
        "hourly": [("2026-11-28T18:00", 89)],
    })
    result = report("Madrid", "asthma")
    assert result["place"] == "Madrid, Spain"
    assert result["aqi"] == 89
    assert result["category"] == "Moderate"
    assert result["pollutants"]["pm2_5"] == 23.9
