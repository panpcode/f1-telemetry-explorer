import numpy as np
import pandas as pd
import pytest

from telemetry.compare import add_lap_distance, lap_length, time_delta


def constant_speed_lap(speed_kmh: float, duration: float) -> pd.DataFrame:
    time_s = np.arange(0.2, duration, 0.25)
    return pd.DataFrame({"time_s": time_s, "speed": speed_kmh})


def test_lap_distance_scaled_to_track_length():
    tel = add_lap_distance(constant_speed_lap(100, 36), lap_duration=36, track_length=1000)
    assert tel["lap_distance_m"].is_monotonic_increasing
    assert tel["lap_distance_m"].iloc[-1] < 1000
    assert tel["lap_distance_m"].iloc[0] == pytest.approx(1000 * 0.2 / 36)


def test_time_delta_constant_speeds():
    # A is 1 s faster over the lap, gaining evenly
    a = constant_speed_lap(100, 36)
    b = constant_speed_lap(100 * 36 / 37, 37)
    delta = time_delta(a, 36, b, 37, track_length=1000)

    assert delta["delta_s"].iloc[0] == pytest.approx(0)
    assert delta["delta_s"].iloc[-1] == pytest.approx(-1)
    half = delta.loc[delta["distance_m"] == 500, "delta_s"].iloc[0]
    assert half == pytest.approx(-0.5)


def test_lap_length_constant_speed():
    # pinned to 0 and 36 s, so this should be the full 1000 m
    assert lap_length(constant_speed_lap(100, 36), 36) == pytest.approx(1000)
