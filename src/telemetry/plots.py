import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

CHANNELS = [
    ("speed", "Speed (km/h)", "linear"),
    ("throttle", "Throttle (%)", "linear"),
    ("brake", "Brake", "hv"),
    ("n_gear", "Gear", "hv"),
]


def comparison_figure(drivers: list[dict], delta: pd.DataFrame) -> go.Figure:
    """drivers is a list of two dicts with name, tel, color, dash. delta comes from time_delta()."""
    a, b = drivers
    fig = make_subplots(
        rows=5, cols=1, shared_xaxes=True, vertical_spacing=0.03,
        row_heights=[0.34, 0.15, 0.07, 0.14, 0.30],
        subplot_titles=[label for _, label, _ in CHANNELS] + [f"Gap {a['name']} to {b['name']} (s), below 0 = {a['name']} ahead"],
    )

    for d in drivers:
        for row, (col, _, shape) in enumerate(CHANNELS, start=1):
            fig.add_trace(go.Scatter(
                x=d["tel"]["lap_distance_m"], y=d["tel"][col],
                name=d["name"], legendgroup=d["name"], showlegend=row == 1,
                line=dict(color=d["color"], width=2, dash=d["dash"], shape=shape),
                hovertemplate=f"{d['name']} %{{y}}<extra></extra>",
            ), row=row, col=1)

    fig.add_trace(go.Scatter(
        x=delta["distance_m"], y=delta["delta_s"], name="gap", showlegend=False,
        line=dict(color="#888", width=2),
        hovertemplate="gap %{y:+.3f}s<extra></extra>",
    ), row=5, col=1)
    fig.add_hline(y=0, line=dict(color="#aaa", width=1), row=5, col=1)

    # brake is just on/off in openf1
    fig.update_yaxes(tickvals=[0, 100], ticktext=["off", "on"], row=3, col=1)
    fig.update_xaxes(title_text="Distance (m)", row=5, col=1)
    fig.update_layout(
        height=950, hovermode="x unified", margin=dict(l=10, r=10, t=60, b=10),
        legend=dict(orientation="h", y=1.06, x=0),
    )
    fig.update_annotations(font_size=12, x=0, xanchor="left")
    return fig
