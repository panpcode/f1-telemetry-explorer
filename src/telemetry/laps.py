import pandas as pd

from telemetry.openf1 import get


def lap_telemetry(session_key: int, lap: pd.Series) -> pd.DataFrame:
    """Car data for a single lap, with time and distance from lap start."""
    car = get("car_data", session_key=session_key, driver_number=int(lap["driver_number"]))
    car["date"] = pd.to_datetime(car["date"], format="ISO8601")

    start = pd.to_datetime(lap["date_start"], format="ISO8601")
    end = start + pd.Timedelta(seconds=float(lap["lap_duration"]))
    tel = car[(car["date"] >= start) & (car["date"] <= end)].copy().reset_index(drop=True)

    tel["time_s"] = (tel["date"] - start).dt.total_seconds()
    tel["distance_m"] = (tel["speed"] / 3.6 * tel["time_s"].diff().fillna(0)).cumsum()
    return tel
