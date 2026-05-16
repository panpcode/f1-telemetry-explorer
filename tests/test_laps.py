import pandas as pd
import pytest

from telemetry import laps as laps_module
from telemetry.laps import fastest_lap, lap_telemetry


def test_fastest_lap_ignores_untimed_laps():
    laps = pd.DataFrame({
        "name_acronym": ["LEC", "LEC", "LEC", "NOR"],
        "lap_number": [1, 2, 3, 1],
        "lap_duration": [None, 80.5, 79.4, 79.3],
    })
    assert fastest_lap(laps, "LEC")["lap_number"] == 3


def test_fastest_lap_unknown_driver():
    laps = pd.DataFrame({"name_acronym": ["LEC"], "lap_duration": [79.4]})
    with pytest.raises(ValueError):
        fastest_lap(laps, "XYZ")


def test_lap_telemetry_constant_speed(monkeypatch):
    # 100 km/h for 36 s covers exactly 1000 m
    start = pd.Timestamp("2024-08-31T15:00:00Z")
    car = pd.DataFrame({
        "date": [(start + pd.to_timedelta(s, unit="s")).isoformat() for s in range(-5, 42)],
        "speed": 100,
    })
    monkeypatch.setattr(laps_module, "get", lambda *args, **kwargs: car.copy())

    lap = pd.Series({"driver_number": 16, "date_start": start.isoformat(), "lap_duration": 36.0})
    tel = lap_telemetry(9586, lap)

    assert tel["time_s"].iloc[0] == 0
    assert tel["time_s"].iloc[-1] == 36
    assert tel["distance_m"].iloc[-1] == pytest.approx(1000)
