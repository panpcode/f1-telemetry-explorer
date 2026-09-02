import pandas as pd

from telemetry.openf1 import get


def find_session_key(year: int, circuit: str, session_name: str) -> int:
    sessions = get("sessions", year=year, circuit_short_name=circuit, session_name=session_name)
    if len(sessions) != 1:
        raise ValueError(f"Expected 1 session, got {len(sessions)}")
    return int(sessions.iloc[0]["session_key"])


def session_laps(session_key: int) -> pd.DataFrame:
    """All laps in the session, with driver acronym, team and team colour joined in."""
    drivers = get("drivers", session_key=session_key)
    laps = get("laps", session_key=session_key)
    cols = ["driver_number", "name_acronym", "team_name", "team_colour"]
    return laps.merge(drivers[cols], on="driver_number")


def fastest_lap(laps: pd.DataFrame, driver: str) -> pd.Series:
    timed = laps[laps["name_acronym"] == driver].dropna(subset=["lap_duration"])
    if timed.empty:
        raise ValueError(f"No timed laps for {driver}")
    return timed.loc[timed["lap_duration"].idxmin()]


def lap_telemetry(session_key: int, lap: pd.Series) -> pd.DataFrame:
    """Car data for one lap, plus time and distance from the start of the lap."""
    car = get("car_data", session_key=session_key, driver_number=int(lap["driver_number"]))
    car["date"] = pd.to_datetime(car["date"], format="ISO8601")

    start = pd.to_datetime(lap["date_start"], format="ISO8601")
    end = start + pd.to_timedelta(float(lap["lap_duration"]), unit="s")
    tel = car[(car["date"] >= start) & (car["date"] <= end)].copy().reset_index(drop=True)

    tel["time_s"] = (tel["date"] - start).dt.total_seconds()
    tel["distance_m"] = (tel["speed"] / 3.6 * tel["time_s"].diff().fillna(0)).cumsum()
    return tel
