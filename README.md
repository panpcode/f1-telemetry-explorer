# motorsport-telemetry-platform

Lap telemetry analysis for Formula 1 using public [OpenF1](https://openf1.org/) data.
It loads a session, extracts car data for a single lap, and compares two drivers along the lap to show where time is gained and lost.

## Example: Norris vs Leclerc, Monza 2024 Qualifying

Norris took pole by 0.134 s over Leclerc's best lap. Splitting the gap by track segment shows two opposite car characteristics:

| Track segments | Time gained | By |
|---|---|---|
| Straights (main, Curva Grande, Serraglio, back straight) | 0.22 s | Leclerc |
| Corners (Rettifilo, Roggia, Lesmo 1 & 2, Ascari, Parabolica) | 0.35 s | Norris |

Leclerc was faster on every straight and carried more top speed at every speed trap (350 vs 346 km/h), consistent with a lower-drag Ferrari setup.
Norris was faster in every corner, especially through the Lesmo pair and Ascari, where downforce matters most.

![Norris vs Leclerc telemetry comparison](reports/nor_vs_lec_monza_2024_q.png)

Full analysis: [notebooks/02_compare_drivers.ipynb](notebooks/02_compare_drivers.ipynb)

## How it works

1. **Fetch** sessions, drivers, laps and car data from the OpenF1 REST API. Every response is cached as raw JSON in `data/raw/`, so each request hits the API only once.
2. **Slice** the session's car data to a single lap using the lap's start time and duration.
3. **Integrate** speed over time (trapezoid rule) to get distance along the lap, anchored to the lap start and end and scaled to the official track length.
4. **Compare** two laps on a common 10 m distance grid. The time gap at each point is the difference between the two drivers' interpolated times.

## Project structure

```
src/telemetry/
  openf1.py     OpenF1 API client with local JSON cache
  laps.py       session lookup, fastest lap, single-lap telemetry
  compare.py    lap distance and time delta between two laps
notebooks/
  01_load_f1_session.ipynb    data exploration of one session and one lap
  02_compare_drivers.ipynb    two-driver comparison
tests/          pytest tests using synthetic data (no network)
reports/        exported figures
```

## Setup

Requires Python 3.12+.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run the tests:

```bash
pytest
```

Run the notebooks:

```bash
jupyter notebook notebooks/
```

The free OpenF1 tier needs no API key, but during a live F1 session the whole API, including historical data, is restricted to paid users. Cached data in `data/raw/` keeps working at any time.

## Limitations

- OpenF1 car data is sampled at about 4 Hz, so braking points and minimum speeds are only accurate to a few tens of metres at racing speeds.
- `brake` is an on/off signal, not brake pressure.
- Integrated distance is within 0.7% of the official track length before scaling. In heavy braking zones the gap curve shows short spikes from aligning two 4 Hz traces; segment totals are reliable, single spikes are not.

## Possible extensions

- Store telemetry in PostgreSQL and expose comparisons through a small API.
- Compare any two drivers or sessions from the command line.
- Anomaly detection on telemetry channels with scikit-learn.
