import numpy as np
import pandas as pd


def _anchored(tel: pd.DataFrame, lap_duration: float, track_length: float):
    """Time and distance arrays that start at (0, 0) and end at (lap_duration, track_length)."""
    t = np.concatenate([[0.0], tel["time_s"].to_numpy(), [lap_duration]])
    v = tel["speed"].to_numpy() / 3.6
    v = np.concatenate([[v[0]], v, [v[-1]]])
    # Trapezoid rule: average speed of each interval times its duration
    d = np.concatenate([[0.0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(t))])
    return t, d / d[-1] * track_length


def add_lap_distance(tel: pd.DataFrame, lap_duration: float, track_length: float) -> pd.DataFrame:
    """Copy of tel with lap_distance_m: distance scaled so the full lap equals track_length."""
    _, d = _anchored(tel, lap_duration, track_length)
    out = tel.copy()
    out["lap_distance_m"] = d[1:-1]
    return out


def time_delta(
    tel_a: pd.DataFrame, duration_a: float,
    tel_b: pd.DataFrame, duration_b: float,
    track_length: float, step: float = 10.0,
) -> pd.DataFrame:
    """Gap of driver A to driver B along the lap. Negative means A is ahead."""
    t_a, d_a = _anchored(tel_a, duration_a, track_length)
    t_b, d_b = _anchored(tel_b, duration_b, track_length)
    grid = np.arange(0.0, track_length + step / 2, step)
    grid[-1] = track_length
    delta = np.interp(grid, d_a, t_a) - np.interp(grid, d_b, t_b)
    return pd.DataFrame({"distance_m": grid, "delta_s": delta})
