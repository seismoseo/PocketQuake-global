"""The figures of the Les Diablerets 2026 example.

    python examples/lesdiablerets2026/figure.py [--run-dir DIR] [--work DIR] [--out-dir DIR]

lesdiablerets2026_velmodel.png
  (a) Bagagli et al. (2025)'s minimum 1-D P model against depth below sea level, with the model's surface at the median
  elevation of the stations used and the station elevations; (b) Vp/Vs from SED's picks: the S times against the P
  times, each less its event's mean, and the line through them.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE))
import pqglobal                                        # noqa: F401,E402
import geometry as G                                   # noqa: E402
import velmodel as V                                   # noqa: E402

import matplotlib                                      # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                        # noqa: E402
from matplotlib.lines import Line2D                    # noqa: E402

BLUE, VERM, GRAY = "#0072B2", "#D55E00", "0.55"
SED = "0.45"
PLS = {"ENE plane": ("k", "-", 1.1), "NNW plane": ("k", (0, (4, 2)), 1.0)}
CLS = {"like the ML 3.54": "#0072B2", "other strike-slip or oblique": "#E69F00", "normal": "#009E73", "reverse": "#CC79A7"}


def style():
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Helvetica", "Arial", "Nimbus Sans", "DejaVu Sans"],
                         "font.size": 9, "axes.linewidth": 0.8, "pdf.fonttype": 42, "legend.framealpha": 1.0,
                         "legend.edgecolor": "0.6", "axes.unicode_minus": False})


def letter(ax, c):
    ax.text(0.0, 1.02, f"({c})", transform=ax.transAxes, ha="left", va="bottom", fontsize=10, fontweight="bold")


def _save(fig, out_dir, work, name):
    out = Path(out_dir or work) / name
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return out


def velocity_model(work=G.WORK, out_dir=None):
    """The P model below sea level with the model's surface and the station elevations; the Vp/Vs fit."""
    style()
    lay, vpvs, both = V.build(work)
    vp, top_bsl = V.read_velest_mod()
    s = pd.read_csv(Path(work) / "station_table" / "sensors.csv", dtype={"location": str})
    elev = s[s.verdict == "used"].elevation_m.values / 1e3
    datum = vpvs["model_surface_km_above_sea_level"]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.2, 3.9), gridspec_kw=dict(width_ratios=[1, 1.15], wspace=0.32))
    zmax = 20.0
    z = np.r_[np.repeat(top_bsl, 2)[1:], zmax]
    v = np.repeat(vp, 2)
    ax.plot(v, -z, color="0.35", lw=1.0, ls=(0, (3, 2)), label="Bagagli et al. (2025), from sea level")
    zl = np.r_[np.repeat(lay.top_km.values - datum, 2)[1:], zmax]
    ax.plot(np.repeat(lay.vp_km_s.values, 2), -zl, color=BLUE, lw=1.6, label=f"The run's model, surface {datum:.1f} km a.s.l.")
    ax.axhline(datum, color=VERM, lw=1.0, label="Model surface (median station elevation)")
    ax.plot(np.full(len(elev), 4.55), elev, ls="", marker="_", ms=9, mew=1.0, color="k",
            label=f"Station elevations ({len(elev)})")
    ax.axhline(0, color="0.8", lw=0.6, zorder=0)
    ax.set_xlim(4.4, 6.4)
    ax.set_ylim(-zmax, 5)
    t = np.arange(-20, 6, 5)
    ax.set_yticks(t)
    ax.set_yticklabels([f"{-v:.0f}" for v in t])
    ax.set_xlabel("P velocity (km/s)")
    ax.set_ylabel("Depth below sea level (km)")
    ax.legend(loc="lower left", fontsize=6.8)
    letter(ax, "a")
    bx.plot(both.dx, both.dy, "o", ms=3, mfc=BLUE, mec="none", alpha=0.6,
            label=f"SED's picks: {vpvs['station_pairs']} station-event pairs, {vpvs['events']} events")
    x = np.array([both.dx.min(), both.dx.max()])
    bx.plot(x, vpvs["k"] * x, "-", color=VERM, lw=1.2,
            label=f"Vp/Vs = {vpvs['k']:.3f} (95 %: {vpvs['ci95'][0]:.3f}–{vpvs['ci95'][1]:.3f})")
    bx.set_xlabel("P time less the event's mean (s)")
    bx.set_ylabel("S time less the event's mean (s)")
    bx.legend(loc="upper left", fontsize=6.8)
    letter(bx, "b")
    return _save(fig, out_dir, work, "lesdiablerets2026_velmodel.png")


def unit(az):
    return np.array([np.sin(np.radians(az)), np.cos(np.radians(az))])


def _size(m):
    return 6 + 14 * np.clip(np.asarray(m, float) + 0.3, 0, None) ** 1.6


def _depth_axis(ax, top=1.5, bottom=-7.0, step=1):
    """Depth below sea level, km (positive down), with the model's surface."""
    ax.axhline(G.DATUM_KM, color=VERM, lw=0.6, ls=(0, (3, 2)), zorder=0)
    ax.set_ylim(bottom, top)
    t = np.arange(np.ceil(bottom), top + 1e-9, step)
    ax.set_yticks(t)
    ax.set_yticklabels([f"{-v + 0.0:.0f}" for v in t])
    ax.set_aspect("equal")


def _frames(run_dir, work):
    """This run's events (positions) and SED's (east, north, depth below sea level, km) in the same frame: from the
    ML 3.54's relocated epicenter."""
    pos = G.positions(run_dir, work)
    h = pos.attrs["hypocenter"]
    cat = pd.read_csv(Path(work) / "event_catalog.csv")
    S = G.enu(cat.latitude, cat.longitude, cat.depth, h["lat"], h["lon"])
    sed = pd.DataFrame(dict(event=cat.source_id, east=S[:, 0], north=S[:, 1], depth=S[:, 2], magnitude=cat.magnitude))
    return pos, sed, h


def overview(run_dir=G.RUN_DIR, work=G.WORK, out_dir=None):
    """Stations; every event in SED's catalog (open) and in this relocation (filled), in map and in true-scale sections
    through the ML 3.54's relocated hypocenter along the strikes of its two nodal planes."""
    style()
    work = Path(work)
    pos, sed, h = _frames(run_dir, work)
    planes = G.ml354_planes(run_dir, work)
    s_ene, s_nnw = planes["ENE plane"][0] % 180, planes["NNW plane"][0] % 360
    sta = pd.read_csv(work / "station_table" / "FDSN_station.csv")
    used = pd.read_csv(G.run_path(run_dir, "station_table/used_stations_*.csv"))
    got = sta.merge(used[["Network", "Code"]], how="left", indicator=True)._merge.eq("both").values
    kx = 111.195 * np.cos(np.radians(h["lat"]))
    fig = plt.figure(figsize=(7.4, 7.4))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 0.75], hspace=0.26, wspace=0.26)
    ax = fig.add_subplot(gs[0, 0])
    ax.scatter(sta.Longitude[got], sta.Latitude[got], marker="^", s=30, color="w", edgecolor="k", lw=0.7, zorder=4,
               label=f"Station, waveforms used ({int(got.sum())})")
    ax.scatter(sta.Longitude[~got], sta.Latitude[~got], marker="^", s=30, color="0.75", edgecolor="0.5", lw=0.5, zorder=3,
               label=f"Station, no waveforms: 9S, restricted ({int((~got).sum())})")
    ax.plot(h["lon"], h["lat"], marker="*", ms=11, color=VERM, mec="k", mew=0.5, zorder=6, ls="")
    pad = 0.06
    ax.set_xlim(sta.Longitude.min() - pad, sta.Longitude.max() + pad)
    ax.set_ylim(sta.Latitude.min() - pad, sta.Latitude.max() + pad)
    ax.set_aspect(1 / np.cos(np.radians(h["lat"])))
    x0, y0 = ax.get_xlim()[0] + 0.05, ax.get_ylim()[0] + 0.04
    ax.plot([x0, x0 + 20 / kx], [y0, y0], color="k", lw=1.5)
    ax.text(x0 + 10 / kx, y0 + 0.015, "20 km", ha="center", va="bottom", fontsize=7)
    ax.set_xlabel("Longitude (°)")
    ax.set_ylabel("Latitude (°)")
    letter(ax, "a")
    bx = fig.add_subplot(gs[0, 1])
    bx.scatter(sed.east, sed.north, s=_size(sed.magnitude), facecolor="none", edgecolor=SED, lw=0.6, zorder=2,
               label=f"SED's catalog: {len(sed)}")
    bx.scatter(pos.east, pos.north, s=_size(pos.magnitude), color=BLUE, edgecolor="none", alpha=0.85, zorder=3,
               label=f"This run (HypoDD dt.cc): {len(pos)}")
    bx.plot(0, 0, marker="*", ms=12, color=VERM, mec="k", mew=0.5, zorder=6, ls="", label="ML 3.54 (relocated)")
    L = 2.2
    for az, lab in ((s_ene, ("A", "A′")), (s_nnw, ("B", "B′"))):
        p = L * unit(az)
        bx.plot([-p[0], p[0]], [-p[1], p[1]], color="k", lw=0.6, zorder=4)
        bx.text(-p[0] * 1.07, -p[1] * 1.07, lab[0], ha="center", va="center", fontsize=8)
        bx.text(p[0] * 1.07, p[1] * 1.07, lab[1], ha="center", va="center", fontsize=8)
    bx.set_xlim(-2.6, 2.6)
    bx.set_ylim(-2.6, 2.6)
    bx.set_aspect("equal")
    bx.set_xlabel("East of the ML 3.54 (km)")
    bx.set_ylabel("North (km)")
    letter(bx, "b")
    for k, (az, lab) in enumerate(((s_ene, f"Toward {s_ene:.0f}°, along the ENE plane (km); A to A′"),
                                   (s_nnw, f"Toward {s_nnw:.0f}°, along the NNW plane (km); B to B′"))):
        cx = fig.add_subplot(gs[1, k])
        u = unit(az)
        cx.scatter(sed[["east", "north"]].values @ u, -sed.depth, s=_size(sed.magnitude), facecolor="none", edgecolor=SED,
                   lw=0.6, zorder=2)
        cx.scatter(pos[["east", "north"]].values @ u, -pos.depth, s=_size(pos.magnitude), color=BLUE, edgecolor="none",
                   alpha=0.85, zorder=3)
        cx.plot(0, -h["depth_bsl_km"], marker="*", ms=12, color=VERM, mec="k", mew=0.5, zorder=6)
        cx.set_xlim(-2.6, 2.6)
        _depth_axis(cx)
        cx.set_xlabel(lab)
        if k == 0:
            cx.set_ylabel("Depth below sea level (km)")
        letter(cx, "cd"[k])
    hd, lb = ax.get_legend_handles_labels()
    h2, l2 = bx.get_legend_handles_labels()
    hd += h2 + [Line2D([], [], color=VERM, lw=0.6, ls=(0, (3, 2)))]
    lb += l2 + [f"Model surface, {G.DATUM_KM:.1f} km above sea level (c, d)"]
    fig.legend(hd, lb, loc="lower center", bbox_to_anchor=(0.5, 0.91), ncol=2, fontsize=7,
               title="Symbol size: magnitude; (b–d) every event, true scale, from the ML 3.54's relocated hypocenter",
               title_fontsize=7)
    return _save(fig, out_dir, work, "lesdiablerets2026_overview.png")


def vs_sed(run_dir=G.RUN_DIR, work=G.WORK, out_dir=None):
    """The same events in SED's catalog and in this relocation, each cloud less its own centroid, tied event by event:
    map and sections along the strikes of the ML 3.54's two nodal planes."""
    style()
    pos, sed, h = _frames(run_dir, work)
    s = sed.set_index("event").loc[pos.event]
    planes = G.ml354_planes(run_dir, work)
    s_ene, s_nnw = planes["ENE plane"][0] % 180, planes["NNW plane"][0] % 360
    A = pos[["east", "north", "depth"]].values
    B = s[["east", "north", "depth"]].values
    A, B = A - A.mean(0), B - B.mean(0)
    k = pos.cc_data.values
    fig = plt.figure(figsize=(7.4, 3.2))
    gs = fig.add_gridspec(1, 3, wspace=0.30)
    views = (("East (km)", "North (km)", lambda P: P[:, 0], lambda P: P[:, 1]),
             (f"Toward {s_ene:.0f}° (km)", "Up (km)", lambda P: P[:, :2] @ unit(s_ene), lambda P: -P[:, 2]),
             (f"Toward {s_nnw:.0f}° (km)", "Up (km)", lambda P: P[:, :2] @ unit(s_nnw), lambda P: -P[:, 2]))
    for j, (xl, yl, fx, fy) in enumerate(views):
        ax = fig.add_subplot(gs[0, j])
        for p, q in zip(B, A):
            ax.plot([fx(p[None])[0], fx(q[None])[0]], [fy(p[None])[0], fy(q[None])[0]], color="0.7", lw=0.4, zorder=1)
        ax.scatter(fx(B), fy(B), s=9, facecolor="none", edgecolor=SED, lw=0.6, zorder=2)
        ax.scatter(fx(A[k]), fy(A[k]), s=9, color=BLUE, lw=0, zorder=3)
        ax.scatter(fx(A[~k]), fy(A[~k]), s=12, facecolor="w", edgecolor=BLUE, lw=0.9, zorder=3)
        ax.set_xlim(-2, 2)
        ax.set_ylim(-2, 2)
        ax.set_aspect("equal")
        ax.set_xlabel(xl)
        ax.set_ylabel(yl)
        letter(ax, "abc"[j])
    hd = [Line2D([], [], marker="o", ls="", ms=4, mfc="none", mec=SED, label="SED's catalog"),
          Line2D([], [], marker="o", ls="", ms=4, mfc=BLUE, mec="none", label=f"This run, with cross-correlation data ({int(k.sum())})"),
          Line2D([], [], marker="o", ls="", ms=4, mfc="w", mec=BLUE, label=f"This run, catalog times only ({int((~k).sum())})"),
          Line2D([], [], color="0.7", lw=0.6, label="Same event")]
    fig.legend(handles=hd, loc="lower center", bbox_to_anchor=(0.5, 0.93), ncol=2, fontsize=7,
               title=f"The {len(A)} events relocated by HypoDD dt.cc, each cloud less its own centroid; true scale",
               title_fontsize=7)
    return _save(fig, out_dir, work, "lesdiablerets2026_vs_sed.png")


PER = dict(zip([p[0] for p in G.PERIODS], ["#CC79A7", "#D55E00", "#0072B2", "#009E73"]))


def _close(run_dir, work):
    """The events with cross-correlation data, in metres from the ML 3.54's relocated hypocenter (east, north, up), with
    their coordinates on its two nodal planes, period and days after it."""
    pos = G.positions(run_dir, work)
    h = pos.attrs["hypocenter"]
    planes = G.ml354_planes(run_dir, work)
    d = pos[pos.cc_data].copy()
    X = np.c_[d.east, d.north, d.depth - h["depth_bsl_km"]]
    for name, sdr in planes.items():
        k = name.split()[0]
        d[f"{k}_along"], d[f"{k}_downdip"], d[f"{k}_off"] = [v * 1e3 for v in G.on_plane(X, *sdr[:2])]
    d["e"], d["n"], d["u"] = X[:, 0] * 1e3, X[:, 1] * 1e3, -X[:, 2] * 1e3
    d["period"] = [G.period(t) for t in d.time]
    d["days"] = (pd.to_datetime(d.time) - G.ML354_TIME).dt.total_seconds() / 86400
    return d, planes, pos


def swarm(run_dir=G.RUN_DIR, work=G.WORK, out_dir=None):
    """The swarm close up, in metres from the ML 3.54's relocated hypocenter (the events with cross-correlation data):
    (a) map, with the ML 3.54's two nodal planes; (b) the section across the ENE plane, which is the line through 0 at
    its dip; (c) the distance along the ENE plane against days after the ML 3.54. Bars: the 95 % bootstrap errors."""
    style()
    d, planes, pos = _close(run_dir, work)
    ene = planes["ENE plane"]
    toward = (ene[0] + 90) % 360
    big = (d.event == G.MAINSHOCK).values
    fig = plt.figure(figsize=(7.4, 7.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 0.72], hspace=0.30, wspace=0.28)
    ax = fig.add_subplot(gs[0, 0])
    r = np.array([-700, 700])
    for name, sdr in planes.items():
        ax.plot(r * unit(sdr[0])[0], r * unit(sdr[0])[1], color=PLS[name][0], ls=PLS[name][1], lw=PLS[name][2], zorder=1)
    for p, c in PER.items():
        s = d[(d.period == p) & ~big]
        ax.errorbar(s.e, s.n, xerr=s.ex95, yerr=s.ey95, fmt="none", ecolor=c, elinewidth=0.5, alpha=0.6, zorder=2)
        ax.scatter(s.e, s.n, s=_size(s.magnitude), color=c, edgecolor="k", lw=0.3, zorder=3)
    m = d[big].iloc[0]
    ax.errorbar(m.e, m.n, xerr=m.ex95, yerr=m.ey95, fmt="none", ecolor="k", elinewidth=0.6, zorder=4)
    ax.plot(m.e, m.n, marker="*", ms=13, color=VERM, mec="k", mew=0.5, zorder=6)
    ax.set_xlim(-250, 450)
    ax.set_ylim(-200, 350)
    ax.set_aspect("equal")
    ax.set_xlabel("East of the ML 3.54 (m)")
    ax.set_ylabel("North (m)")
    letter(ax, "a")
    bx = fig.add_subplot(gs[0, 1])
    zz = np.array([-450.0, 450.0])
    bx.plot(-zz / np.tan(np.radians(ene[1])), zz, color=PLS["ENE plane"][0], ls=PLS["ENE plane"][1], lw=PLS["ENE plane"][2],
            zorder=1)
    x = d[["e", "n"]].values @ unit(toward)
    ex = np.hypot(d.ex95 * unit(toward)[0], d.ey95 * unit(toward)[1])
    for p, c in PER.items():
        k = ((d.period == p) & ~big).values
        bx.errorbar(x[k], d.u[k], xerr=ex[k], yerr=d.ez95[k], fmt="none", ecolor=c, elinewidth=0.5, alpha=0.6, zorder=2)
        bx.scatter(x[k], d.u[k], s=_size(d.magnitude[k]), color=c, edgecolor="k", lw=0.3, zorder=3)
    bx.errorbar(x[big], d.u[big], xerr=ex[big], yerr=d.ez95[big], fmt="none", ecolor="k", elinewidth=0.6, zorder=4)
    bx.plot(x[big], d.u[big], marker="*", ms=13, color=VERM, mec="k", mew=0.5, ls="", zorder=6)
    bx.set_xlim(-350, 350)
    bx.set_ylim(-300, 250)
    bx.set_aspect("equal")
    bx.set_xlabel(f"Across the ENE plane, toward {toward:.0f}° (m)")
    bx.set_ylabel("Above the ML 3.54 (m)")
    letter(bx, "b")
    cx = fig.add_subplot(gs[1, :])
    for p, c in PER.items():
        s = d[(d.period == p) & ~big]
        cx.scatter(s.days, s.ENE_along, s=_size(s.magnitude), color=c, edgecolor="k", lw=0.3, zorder=3)
    cx.plot(0, 0, marker="*", ms=13, color=VERM, mec="k", mew=0.5, zorder=6)
    cx.axhline(0, color="0.8", lw=0.6, zorder=0)
    cx.set_xlabel("Days after the ML 3.54 (22 October 2026, 08:45 UTC)")
    cx.set_ylabel(f"Along the ENE plane,\ntoward {ene[0]:.0f}° (m)")
    letter(cx, "c")
    hd = [Line2D([], [], marker="o", ls="", ms=6, mfc=c, mec="k", mew=0.3, label=f"{p} ({int(((d.period == p) & ~big).sum())})")
          for p, c in PER.items()]
    hd += [Line2D([], [], marker="*", ls="", ms=10, mfc=VERM, mec="k", label="ML 3.54")]
    hd += [Line2D([], [], color=PLS[k][0], ls=PLS[k][1], lw=PLS[k][2], label=f"ML 3.54's {k}, {v[0]:.0f}/{v[1]:.0f}/{v[2]:.0f} (SKHASH)")
           for k, v in planes.items()]
    fig.legend(handles=hd, loc="lower center", bbox_to_anchor=(0.5, 0.905), ncol=3, fontsize=7,
               title=f"The {len(d)} events with cross-correlation data, from the ML 3.54's relocated hypocenter; "
                     "bars: 95 % bootstrap errors; symbol size: magnitude", title_fontsize=7)
    return _save(fig, out_dir, work, "lesdiablerets2026_swarm.png")


def mechanisms_table(run_dir, work, pos):
    """The reliable mechanisms with their class (against the ML 3.54's own solution) and position."""
    fm = G.mechanisms(run_dir, work)
    ms = fm[fm.event == G.MAINSHOCK].iloc[0]
    ref = (ms.strike, ms.dip, ms.rake)
    fm = fm[fm.reliable].drop(columns=["time", "magnitude"]).merge(pos, on="event")   # SED's time and magnitude

    def cls(r):
        if G.kagan((r.strike, r.dip, r.rake), ref) <= 30:
            return "like the ML 3.54"
        s = G.style((r.strike, r.dip, r.rake))
        return s if s in ("normal", "reverse") else "other strike-slip or oblique"
    fm["cls"] = fm.apply(cls, axis=1)
    return fm


def mechanisms(run_dir=G.RUN_DIR, work=G.WORK, out_dir=None):
    """(a) Where the reliable mechanisms are (numbered by time), in metres from the ML 3.54's relocated hypocenter, over
    the events with cross-correlation data and the ML 3.54's two nodal planes; (b) the mechanisms themselves, lower
    hemisphere, with the Kagan angle of each to the ML 3.54's."""
    from obspy.imaging.beachball import beach
    style()
    d, planes, pos = _close(run_dir, work)
    mech = mechanisms_table(run_dir, work, pos).merge(d[["event", "e", "n", "u"]], on="event")
    mech = mech.sort_values("time").reset_index(drop=True)
    ms = mech[mech.event == G.MAINSHOCK].iloc[0]
    ref = (ms.strike, ms.dip, ms.rake)
    fig = plt.figure(figsize=(7.4, 6.4))
    ax = fig.add_axes([0.08, 0.36, 0.50, 0.56])
    r = np.array([-700, 700])
    for name, sdr in planes.items():
        ax.plot(r * unit(sdr[0])[0], r * unit(sdr[0])[1], color=PLS[name][0], ls=PLS[name][1], lw=PLS[name][2], zorder=1)
    ax.scatter(d.e, d.n, s=8, color="0.7", lw=0, zorder=2)
    for i, m in enumerate(mech.itertuples(), 1):
        star = m.event == G.MAINSHOCK
        ax.plot(m.e, m.n, marker="*" if star else "o", ms=12 if star else 5, color=VERM if star else CLS[m.cls], mec="k",
                mew=0.5, zorder=5, ls="")
        ax.annotate(str(i), (m.e, m.n), xytext=(4, 4), textcoords="offset points", fontsize=7, zorder=6)
    ax.set_xlim(-250, 450)
    ax.set_ylim(-200, 350)
    ax.set_aspect("equal")
    ax.set_xlabel("East of the ML 3.54 (m)")
    ax.set_ylabel("North (m)")
    letter(ax, "a")
    hd = [Line2D([], [], marker="o", ls="", ms=3, mfc="0.7", mec="none", label=f"Events with cross-correlation data ({len(d)})")]
    hd += [Line2D([], [], color=PLS[k][0], ls=PLS[k][1], lw=PLS[k][2], label=f"ML 3.54's {k}, {v[0]:.0f}/{v[1]:.0f}/{v[2]:.0f}")
           for k, v in planes.items()]
    fig.legend(handles=hd, loc="upper left", bbox_to_anchor=(0.62, 0.92), fontsize=7)
    bx = fig.add_axes([0.02, 0.02, 0.96, 0.26])
    n = len(mech)
    for i, m in enumerate(mech.itertuples()):
        x = i * 1.3
        bx.add_collection(beach((m.strike, m.dip, m.rake), xy=(x, 0), width=0.95, facecolor=CLS[m.cls], edgecolor="k",
                                linewidth=0.8 if m.event == G.MAINSHOCK else 0.5))
        k = G.kagan((m.strike, m.dip, m.rake), ref)
        bx.text(x, 0.62, f"{i + 1}", ha="center", va="bottom", fontsize=8, fontweight="bold")
        bx.text(x, -0.58, f"{pd.Timestamp(m.time):%d %b %H:%M}\nML {m.magnitude:.2f}, {m.quality}\n"
                          f"{m.strike:.0f}/{m.dip:.0f}/{m.rake:.0f}\n" + ("the ML 3.54" if m.event == G.MAINSHOCK else f"{k:.0f}° from it"),
                ha="center", va="top", fontsize=6.5)
    bx.set_xlim(-0.7, (n - 1) * 1.3 + 0.7)
    bx.set_ylim(-1.75, 0.85)
    bx.set_aspect("equal")
    bx.axis("off")
    bx.text(0.0, 1.0, "(b)", transform=bx.transAxes, ha="left", va="bottom", fontsize=10, fontweight="bold")
    bx.text(0.05, 1.0, f"The {n} reliable mechanisms (SKHASH, quality A or B with one solution), lower hemisphere; "
                       "angle: Kagan, to the ML 3.54's", transform=bx.transAxes, ha="left", va="bottom", fontsize=7.5)
    return _save(fig, out_dir, work, "lesdiablerets2026_mechanisms.png")


def draw(run_dir=G.RUN_DIR, work=G.WORK, out_dir=None):
    return [velocity_model(work, out_dir), overview(run_dir, work, out_dir), vs_sed(run_dir, work, out_dir),
            swarm(run_dir, work, out_dir), mechanisms(run_dir, work, out_dir)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", default=str(G.RUN_DIR))
    ap.add_argument("--work", default=str(G.WORK))
    ap.add_argument("--out-dir", help="default: the --work folder")
    a = ap.parse_args()
    for p in draw(a.run_dir, a.work, a.out_dir):
        print(f"wrote {p}")


if __name__ == "__main__":
    main()
