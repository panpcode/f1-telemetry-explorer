import datetime as dt

import pandas as pd
import streamlit as st

from telemetry.compare import add_lap_distance, lap_length, time_delta
from telemetry.laps import fastest_lap, lap_telemetry, session_laps
from telemetry.openf1 import get
from telemetry.plots import comparison_figure

st.set_page_config(page_title="F1 lap compare", layout="wide")

THIS_YEAR = dt.date.today().year


def fmt_lap(seconds: float) -> str:
    m, s = divmod(seconds, 60)
    return f"{int(m)}:{s:06.3f}"


@st.cache_data(ttl=3600)
def load_sessions(year: int) -> pd.DataFrame:
    # the current season keeps changing, so skip the disk cache for it
    use_cache = year != THIS_YEAR
    meetings = get("meetings", use_cache=use_cache, year=year)
    sessions = get("sessions", use_cache=use_cache, year=year)
    df = sessions.merge(meetings[["meeting_key", "meeting_name"]], on="meeting_key")

    df["date_end"] = pd.to_datetime(df["date_end"], format="ISO8601")
    finished = df["date_end"] < pd.Timestamp.now(tz="UTC") - pd.to_timedelta(1, unit="h")
    testing = df["meeting_name"].str.contains("Testing", case=False)
    return df[finished & ~testing & ~df["is_cancelled"].fillna(False)].sort_values("date_end")


@st.cache_data
def load_laps(session_key: int) -> pd.DataFrame:
    return session_laps(session_key)


@st.cache_data
def load_comparison(session_key: int, a: str, b: str):
    laps = load_laps(session_key)
    lap_a, lap_b = fastest_lap(laps, a), fastest_lap(laps, b)
    raw_a, raw_b = lap_telemetry(session_key, lap_a), lap_telemetry(session_key, lap_b)

    # openf1 doesn't give track length, the average of the two laps is close enough
    length = (lap_length(raw_a, lap_a["lap_duration"]) + lap_length(raw_b, lap_b["lap_duration"])) / 2
    tel_a = add_lap_distance(raw_a, lap_a["lap_duration"], length)
    tel_b = add_lap_distance(raw_b, lap_b["lap_duration"], length)
    delta = time_delta(tel_a, lap_a["lap_duration"], tel_b, lap_b["lap_duration"], length)
    return lap_a, lap_b, tel_a, tel_b, delta


def pick(label, options, default=None, **kwargs):
    index = options.index(default) if default in options else 0
    return st.selectbox(label, options, index=index, **kwargs)


st.title("F1 lap compare")
st.caption("Fastest lap of two drivers side by side, using public OpenF1 data. "
           "Zoom in on any corner, hover to read values.")

try:
    c1, c2, c3 = st.columns(3)
    with c1:
        year = pick("Season", list(range(THIS_YEAR, 2022, -1)), default=2024)
    sessions = load_sessions(year)
    if sessions.empty:
        st.info("No finished sessions for this season yet.")
        st.stop()
    with c2:
        meeting = pick("Grand Prix", list(sessions["meeting_name"].unique()), default="Italian Grand Prix")
    meeting_sessions = sessions[sessions["meeting_name"] == meeting]
    with c3:
        session_name = pick("Session", list(meeting_sessions["session_name"]), default="Qualifying")
    session_key = int(meeting_sessions.loc[meeting_sessions["session_name"] == session_name, "session_key"].iloc[0])

    laps = load_laps(session_key)
    best = (laps.dropna(subset=["lap_duration"])
                .groupby(["name_acronym", "team_name"], as_index=False)["lap_duration"].min()
                .sort_values("lap_duration"))
    if len(best) < 2:
        st.info("Not enough timed laps in this session.")
        st.stop()
    labels = {r.name_acronym: f"{r.name_acronym}  {r.team_name}  {fmt_lap(r.lap_duration)}" for r in best.itertuples()}
    order = list(labels)

    c1, c2 = st.columns(2)
    with c1:
        a = pick("Driver A", order, default=order[0], format_func=labels.get)
    with c2:
        b = pick("Driver B", [d for d in order if d != a], default=order[1], format_func=labels.get)

    with st.spinner("Loading telemetry..."):
        lap_a, lap_b, tel_a, tel_b, delta = load_comparison(session_key, a, b)

except RuntimeError as e:
    st.error(f"OpenF1 request failed: {e}")
    st.caption("During a live F1 session the free API is locked for everyone, old data included. Try again after it ends.")
    st.stop()

gap = lap_a["lap_duration"] - lap_b["lap_duration"]
m1, m2, m3 = st.columns(3)
m1.metric(a, fmt_lap(lap_a["lap_duration"]))
m2.metric(b, fmt_lap(lap_b["lap_duration"]))
m3.metric("Gap", f"{gap:+.3f}s", help=f"{a} minus {b}, negative means {a} was faster")


def color(lap):
    c = lap.get("team_colour")
    return f"#{c}" if isinstance(c, str) and c else "#888888"


# teammates share a colour, so the second one gets a dashed line
same = color(lap_a) == color(lap_b)
fig = comparison_figure([
    {"name": a, "tel": tel_a, "color": color(lap_a), "dash": "solid"},
    {"name": b, "tel": tel_b, "color": color(lap_b), "dash": "dash" if same else "solid"},
], delta)
st.plotly_chart(fig, width="stretch")

cols = {"duration_sector_1": "S1", "duration_sector_2": "S2", "duration_sector_3": "S3",
        "i1_speed": "Speed trap 1", "i2_speed": "Speed trap 2", "st_speed": "Main speed trap"}
table = pd.DataFrame({a: lap_a[list(cols)], b: lap_b[list(cols)]}).astype(float)
table[f"{a} - {b}"] = table[a] - table[b]
table.index = list(cols.values())
st.subheader("Sectors and speed traps")
st.dataframe(table.round(3), width="stretch")

st.caption("Car data is ~4 Hz and brake is on/off only, so short spikes on the gap line in heavy braking are noise. "
           "Code: github.com/panpcode/f1-telemetry-explorer")
