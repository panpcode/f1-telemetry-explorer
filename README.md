# f1-telemetry-explorer

Side project to get back into Python data work and learn what F1 telemetry actually looks like.
It pulls public data from [OpenF1](https://openf1.org/) and compares the fastest laps of two drivers, so you can see where one of them gains time on the other.

![Norris vs Leclerc, Monza 2024 qualifying](reports/nor_vs_lec_monza_2024_q.png)

## Try it

With Docker:

```bash
docker compose up
```

then open http://localhost:8501. You pick a season, Grand Prix, session and two drivers, and get speed, throttle, brake, gear and the running gap along the lap. Charts are interactive, you can zoom into a corner and hover to read values.

It opens on Monza 2024 qualifying. That session is in the repo (`data/demo/`), so it works offline. Anything else gets downloaded from OpenF1 the first time and cached in `data/raw/`.

Without Docker (Python 3.12+):

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

One thing to know: while an F1 session is live, OpenF1 locks the free API completely, old data too. If you get a 401, wait until the session ends.

## What I found at Monza 2024

Norris got pole by 0.134s over Leclerc's best lap. Splitting the gap by part of the track:

- Leclerc was quicker on all four straights, about 0.22s in total, and faster on every speed trap (350 vs 346 km/h at the main one). Looks like the Ferrari ran less wing.
- Norris was quicker in every corner, about 0.35s, most of it through Lesmo 1/2 and Ascari.

So the McLaren made more in the corners than the Ferrari made on the straights. Details in [notebooks/02_compare_drivers.ipynb](notebooks/02_compare_drivers.ipynb).

## How the comparison works

OpenF1 gives car data at roughly 4 Hz with timestamps but no distance. I cut the session data down to the lap using the lap start time and duration, then integrate speed over time to get distance. Both laps are pinned to the start/finish line and scaled to the same length, so they can be compared point by point. The gap is just the difference in time to reach each point, every 10 m.

Before scaling, the integrated distance comes out within 0.7% of the official Monza length (5,793 m), which was a nice sanity check.

```
app.py                  streamlit app
src/telemetry/
  openf1.py             api client + json cache
  laps.py               sessions, fastest lap, telemetry for one lap
  compare.py            lap distance and time gap
  plots.py              plotly charts for the app
notebooks/
  01_load_f1_session    first look at the data
  02_compare_drivers    the Monza analysis
tests/                  pytest, fake data only, no network
```

Notebooks and tests need the dev dependencies: `pip install -r requirements-dev.txt`, then `pytest`.

## Limitations

- 4 Hz isn't much. At 300 km/h that's ~20 m between samples, so exact braking points are a guess.
- `brake` is just on/off, no pressure.
- In heavy braking zones the gap line can spike for a moment because two low resolution traces don't line up perfectly. Totals over a sector or corner are fine, single spikes aren't.

## A few words from me

I'm Panos, a software engineer. I built this in a few hours with the help of AI, purely for my own personal use and fun.
If any of my friends, coders or not, want to contribute, feel free to open an issue or a PR.

Btw, I'm working on 2 more motorsport projects in parallel on my PC, I'll push them soon.

Cheers!

## Ideas that I have for next

- Store sessions in Postgres and put a small API in front.
- Anomaly detection on the telemetry channels.
- Overlay the lap on a track map using the location endpoint.
