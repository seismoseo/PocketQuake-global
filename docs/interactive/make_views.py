"""Interactive 3-D views of the examples' relocated sequences, for the documentation site.

    python docs/interactive/make_views.py          # writes docs/interactive/<example>_3d.html

Reads only files committed with the examples: the relocated catalog (<example>_relocated.csv), the available mechanism
planes and the mapped fault traces. Each view shows, at true scale, in km east and north of ComCat's mainshock
epicenter and in depth below sea level:
  - the events relocated with cross-correlation (HypoDD dt.cc), colored by time after the mainshock, sized by
    magnitude, with their bootstrap 95 % errors on hover; foreshocks in orange; the mainshock as a diamond;
  - the same events where ComCat puts them (hidden at first; click the legend to show them);
  - the reference event's nodal planes through the relocated hypocenter, as translucent rectangles;
  - the mapped fault traces at the surface (Pinnacles, Redwood Valley).
The pages embed the HTML in an iframe; plotly.js comes from its CDN.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go

HERE = Path(__file__).resolve().parent
EX = HERE.parents[1] / "examples"
KM_PER_DEG = 111.195

# The mainshock's planes: where each example takes them from (see the example's README and scripts).
EXAMPLES = {
    "pinnacles2026": dict(
        title="Pinnacles 2026: 176 events on the creeping San Andreas fault",
        mainshock="nc75468702",
        planes={"USGS Mww plane (135/82)": (135.04, 81.98)},         # examples/pinnacles2026/compare_ddrt.py MT_PLANES
        traces=("usgs_nshm23_san_andreas.geojson", "San Andreas fault trace (USGS)"),
        camera=dict(x=0.97, y=-1.62, z=0.45)),       # from the SSE, nearly along the fault
    "manhattanbeach2026": dict(
        title="Manhattan Beach 2026: 165 events, an offshore thrust (snapshot C)",
        mainshock="ci41581136",
        planes="mww",                                                # both nodal planes of the USGS Mww
        traces=None,
        camera=dict(x=1.87, y=-0.7, z=0.4)),       # from the ESE, along strike: the X of the planes
    "redwoodvalley2026": dict(
        title="Redwood Valley 2026: 381 events beside the creeping Maacama fault",
        mainshock="nc75382936",
        planes="nnw",                                                # the NNW planes of USGS Mwb and Mww
        traces=("usgs_qfaults.geojson", "Maacama fault traces (USGS)"),
        camera=dict(x=1.03, y=-1.61, z=0.45)),        # from the SSE, along strike: the dips
    "ocotillo2026": dict(
        title="Ocotillo 2026: waveform-linked core of the two bursts",
        core_start="2026-11-26",
        mainshock="ci41584152",
        second_reference="ci41580392",
        before_label="November followers and precursor",
        min_plane_half_km=0.45,
        planes={"SCSN NE–SW candidate (40/89)": (40, 89),
                "SCSN NW–SE candidate (130/89)": (130, 89)},
        traces=None,
        camera=dict(x=1.40, y=-1.42, z=0.65)),
}
PLANE_COLORS = ["#009E73", "#CC79A7"]
FORE, MAIN = "#E69F00", "#D55E00"


def planes_of(name, spec):
    if isinstance(spec, dict):
        return spec
    mt = pd.read_csv(EX / name / "moment_tensors.csv")
    if spec == "mww":
        r = mt[mt.magnitude_type == "Mww"].iloc[0]
        return {f"USGS Mww plane {k} ({r[f'np{k}_strike']:.0f}/{r[f'np{k}_dip']:.0f})": (r[f"np{k}_strike"], r[f"np{k}_dip"])
                for k in (1, 2)}
    out = {}
    for t in ("Mwb", "Mww"):                                         # the plane striking NNW (300-360 deg)
        r = mt[(mt.source == "us") & (mt.magnitude_type == t)].iloc[0]
        k = 1 if 300 <= r.np1_strike % 360 < 360 else 2
        out[f"USGS {t} NNW plane ({r[f'np{k}_strike']:.0f}/{r[f'np{k}_dip']:.0f})"] = (r[f"np{k}_strike"], r[f"np{k}_dip"])
    return out


def enu(lat, lon, lat0, lon0):
    return ((np.asarray(lon, float) - lon0) * KM_PER_DEG * np.cos(np.radians(lat0)),
            (np.asarray(lat, float) - lat0) * KM_PER_DEG)


def plane_mesh(strike, dip, p0, half_len, half_width, name, color):
    """A rectangle of the plane (strike, dip; right-hand rule) through p0 = (east, north, depth)."""
    s, d = np.radians(strike), np.radians(dip)
    u = np.array([np.sin(s), np.cos(s), 0.0])                                 # along strike
    v = np.array([np.cos(s) * np.cos(d), -np.sin(s) * np.cos(d), np.sin(d)])  # down dip (depth positive)
    c = [np.asarray(p0) + a * half_len * u + b * half_width * v for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    x, y, z = zip(*c)
    return go.Mesh3d(x=x, y=y, z=z, i=[0, 0], j=[1, 2], k=[2, 3], color=color, opacity=0.22, name=name,
                     showlegend=True, hoverinfo="name", flatshading=True)


def traces_of(path, lat0, lon0, radius_km, step_km=0.2):
    """The fault traces within radius_km of the origin: each line densified first (vertices can be kilometres
    apart), so the clip cuts lines where they leave the circle."""
    xs, ys = [], []
    for f in json.load(open(path))["features"]:
        lon, lat = np.array(f["geometry"]["coordinates"], float)[:, :2].T
        x0, y0 = enu(lat, lon, lat0, lon0)
        seg = np.hypot(np.diff(x0), np.diff(y0))
        s_ = np.r_[0, np.cumsum(seg)]
        si = np.arange(0, s_[-1] + step_km / 2, step_km) if s_[-1] > 0 else s_
        x, y = np.interp(si, s_, x0), np.interp(si, s_, y0)
        keep = np.hypot(x, y) <= radius_km
        if keep.sum() < 2:
            continue
        xs += list(np.where(keep, x, np.nan)) + [None]
        ys += list(np.where(keep, y, np.nan)) + [None]
    return xs, ys


def view(name, cfg):
    df = pd.read_csv(EX / name / f"{name}_relocated.csv")
    df["t"] = pd.to_datetime(df.time)
    ms = df[df.event == cfg["mainshock"]].iloc[0]
    lat0, lon0 = float(ms.comcat_latitude), float(ms.comcat_longitude)     # frame: ComCat's mainshock epicenter
    hours = (df.t - ms.t).dt.total_seconds() / 3600
    rel = df[df.dtcc_latitude.notna()].copy()
    rel["x"], rel["y"] = enu(rel.dtcc_latitude, rel.dtcc_longitude, lat0, lon0)
    rel["z"], rel["h"] = rel.dtcc_depth_km, hours[rel.index]
    peripheral = rel.iloc[:0]
    core_start = cfg.get("core_start")
    if core_start:
        start = pd.Timestamp(core_start, tz="UTC")
        mask = (rel.t >= start) & ((rel.dtcc_p_observations + rel.dtcc_s_observations) > 0)
        peripheral, rel = rel[~mask], rel[mask]
    cat = df.copy()
    cat["x"], cat["y"] = enu(cat.comcat_latitude, cat.comcat_longitude, lat0, lon0)
    cat["z"] = cat.comcat_depth_km
    msr = rel[rel.event == cfg["mainshock"]].iloc[0]
    size = lambda m: np.clip(2.5 + 2.6 * (np.nan_to_num(np.asarray(m, float), nan=1.0) - 1.0), 2.5, 18)
    hover = lambda d, err: [f"{r.event}<br>{str(r.time)[:19].replace('T', ' ')} UTC<br>M {r.magnitude:g} {r.magnitude_type}"
                            f"<br>depth {r.z:.2f} km" + (f"<br>95 % errors E/N/Z: {r.dtcc_err95_east_m:.0f} / {r.dtcc_err95_north_m:.0f} / "
                                                        f"{r.dtcc_err95_depth_m:.0f} m" if err and pd.notna(r.dtcc_err95_east_m) else "")
                            for r in d.itertuples()]
    fig = go.Figure()
    # the network's catalog (hidden at first)
    fig.add_trace(go.Scatter3d(x=cat.x, y=cat.y, z=cat.z, mode="markers", name="ComCat (the network's locations)",
                               visible="legendonly", marker=dict(size=size(cat.magnitude) * 0.8, color="rgba(120,120,120,0.55)",
                                                                 line=dict(width=0)),
                               text=hover(cat, False), hovertemplate="%{text}<extra>ComCat</extra>"))
    if not peripheral.empty:
        fig.add_trace(go.Scatter3d(x=peripheral.x, y=peripheral.y, z=peripheral.z, mode="markers",
                                   name="Other relocated events", visible="legendonly",
                                   marker=dict(size=size(peripheral.magnitude), color="gray"),
                                   text=hover(peripheral, True), hovertemplate="%{text}<extra>Other relocated</extra>"))
    # Earlier events, aftershocks colored by log time, and the reference earthquakes.
    second = cfg.get("second_reference")
    fo = rel[(rel.h < 0) & ~rel.event.isin([cfg["mainshock"], second])]
    af = rel[(rel.h > 0)]
    if len(fo):
        fig.add_trace(go.Scatter3d(x=fo.x, y=fo.y, z=fo.z, mode="markers", name=f"{cfg.get('before_label', 'Foreshocks')} ({len(fo)})",
                                   marker=dict(size=size(fo.magnitude), color=FORE, line=dict(width=0.5, color="black")),
                                   text=hover(fo, True), hovertemplate="%{text}<extra>relocated</extra>"))
    tick_h = [h for h in (0.1, 1, 10, 100, 1000) if h <= af.h.max() * 1.5]
    lab = {0.1: "6 min", 1: "1 h", 10: "10 h", 100: "4 days", 1000: "6 weeks"}
    fig.add_trace(go.Scatter3d(
        x=af.x, y=af.y, z=af.z, mode="markers", name=f"Aftershocks, relocated ({len(af)})",
        marker=dict(size=size(af.magnitude), color=np.log10(af.h.clip(lower=0.05)), colorscale="Viridis",
                    cmin=np.log10(0.05), cmax=np.log10(af.h.max()), opacity=0.9, line=dict(width=0),
                    colorbar=dict(title=dict(text="After the<br>mainshock", side="top"), tickvals=np.log10(tick_h),
                                  ticktext=[lab[h] for h in tick_h], len=0.6, thickness=14, x=1.0)),
        text=hover(af, True), hovertemplate="%{text}<extra>relocated</extra>"))
    fig.add_trace(go.Scatter3d(x=[msr.x], y=[msr.y], z=[msr.z], mode="markers", name=f"Mainshock, M {msr.magnitude:g}",
                               marker=dict(size=11, color=MAIN, symbol="diamond", line=dict(width=1, color="black")),
                               text=hover(rel[rel.event == cfg["mainshock"]], True), hovertemplate="%{text}<extra>mainshock</extra>"))
    if second:
        prior = rel[rel.event == second]
        fig.add_trace(go.Scatter3d(x=prior.x, y=prior.y, z=prior.z, mode="markers", name="Nov 26 reference, ML 3.61",
                                   marker=dict(size=10, color=FORE, symbol="diamond", line=dict(width=1, color="black")),
                                   text=hover(prior, True), hovertemplate="%{text}<extra>November reference</extra>"))
    if core_start:
        centers = [group[["x", "y", "z"]].mean() for group in (fo[fo.t > prior.t.iloc[0]], af)]
        x, y, z = np.array(centers).T
        fig.add_trace(go.Scatter3d(x=x, y=y, z=z, mode="markers+lines", name="Aftershock centroids",
                                   marker=dict(size=6, symbol="cross", color=["#E69F00", "#0072B2"]),
                                   line=dict(color="gray", width=2), text=["November", "December"],
                                   hovertemplate="%{text} centroid<extra></extra>"))
    # The candidate planes through the relocated reference hypocenter.
    d = np.sqrt((af.x - msr.x) ** 2 + (af.y - msr.y) ** 2 + (af.z - msr.z) ** 2)
    half = float(max(cfg.get("min_plane_half_km", 1.5), np.percentile(d, 85)))
    for (pname, (st, dp)), col in zip(planes_of(name, cfg["planes"]).items(), PLANE_COLORS):
        fig.add_trace(plane_mesh(st, dp, (msr.x, msr.y, msr.z), half, min(half, 0.95 * msr.z / max(np.sin(np.radians(dp)), 0.1)),
                                 pname, col))
    # mapped fault traces at the surface
    if cfg["traces"]:
        xs, ys = traces_of(EX / name / cfg["traces"][0], lat0, lon0, radius_km=max(1.6 * half, 6))
        fig.add_trace(go.Scatter3d(x=xs, y=ys, z=[0 if v is not None else None for v in xs], mode="lines",
                                   name=cfg["traces"][1], line=dict(color="black", width=3), hoverinfo="name"))
    fig.update_layout(
        title=dict(text=cfg["title"], x=0.01, y=0.98, font=dict(size=14)),
        scene=dict(aspectmode="data", domain=dict(x=[0.04, 0.88], y=[0.08, 1.0]), camera=dict(eye=cfg["camera"], center=dict(x=0, y=0, z=-0.12)),
                   xaxis=dict(title="East (km)"), yaxis=dict(title="North (km)"),
                   zaxis=dict(title="Depth (km)", autorange="reversed")),
        legend=dict(orientation="h", y=-0.02, x=0.0, font=dict(size=11), itemsizing="constant",
                    entrywidth=0.5, entrywidthmode="fraction"),               # two columns, also in a narrow page
        margin=dict(l=0, r=0, t=36, b=0), height=660, paper_bgcolor="white", font=dict(family="Helvetica, Arial, sans-serif"))
    out = HERE / f"{name}_3d.html"
    fig.write_html(out, include_plotlyjs="cdn", full_html=True,
                   config=dict(displaylogo=False, responsive=True, scrollZoom=True,
                               toImageButtonOptions=dict(filename=f"{name}_3d", scale=2)))
    return out, len(af), len(fo), half


if __name__ == "__main__":
    for name, cfg in EXAMPLES.items():
        out, n_af, n_fo, half = view(name, cfg)
        print(f"wrote {out.relative_to(HERE.parents[1])}: {n_af} aftershocks, {n_fo} foreshocks, planes {2 * half:.1f} km wide, "
              f"{out.stat().st_size / 1e3:.0f} kB")
