"""The figures of the Ocotillo 2026 example.

    python examples/ocotillo2026/figure.py [--run-dir DIR] [--work DIR] [--out-dir DIR]

ocotillo2026_overview.png
  (a) the stations; (b) every event in SCSN's catalog (open) and in this relocation (filled), with the USGS Quaternary
  fault traces (vermilion: the Coyote Mountain section of the Elsinore fault zone); (c, d) true-scale sections through
  the ML 3.64's relocated hypocenter, along and across the strike of its NE nodal plane (SCSN's first motions).
ocotillo2026_bursts.png
  the three bursts close up, in metres from the ML 3.64's relocated hypocenter (events with cross-correlation data):
  (a) map, with the ML 3.64's two nodal planes through its hypocenter, the ML 3.77's through its own, and the mapped
  traces at the surface above; (b) the section across the ML 3.64's NE plane and (c) across its NW plane, where that
  plane is the vertical line through 0 and the ML 3.77's matching plane is drawn through the ML 3.77; (d) height above
  the ML 3.64 against hours after each burst's event. Bars: the 95 % bootstrap errors.
ocotillo2026_mechanisms.png
  the reliable mechanisms (SKHASH quality A or B, one solution): (a) map (lower hemisphere), (b) the section across
  the ML 3.64's NE plane (the hemisphere behind the section), coloured by class against SCSN's solution of the ML 3.64;
  (c) the three burst events' solutions, SCSN's automatic first motions and this run's.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE))
import pqglobal                                        # noqa: F401,E402
import geometry as G                                   # noqa: E402

import matplotlib                                      # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                        # noqa: E402
import matplotlib.ticker                               # noqa: E402
from matplotlib.lines import Line2D                    # noqa: E402

BURST = {"burst 1": "#0072B2", "burst 2": "#D55E00", "burst 3": "#009E73", "other": "0.6"}
BURST_NAME = {"burst 1": "Burst 1, 26–28 November (ML 3.61)", "burst 2": "Burst 2, 1–2 December (ML 3.64)",
              "burst 3": "Burst 3, 3 December (ML 3.77)", "other": "Other events"}
CM = "#CC79A7"                                          # the Coyote Mountain section's traces
SCSN = "0.55"
CLS = {"like the ML 3.64": "#0072B2", "other strike-slip or oblique": "#E69F00", "normal": "#009E73", "reverse": "#CC79A7"}
PLS = {"NE plane": ("k", "-", 1.1), "NW plane": ("k", (0, (4, 2)), 1.0)}


def style():
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Helvetica", "Arial", "Nimbus Sans", "DejaVu Sans"],
                         "font.size": 9, "axes.linewidth": 0.8, "pdf.fonttype": 42, "legend.framealpha": 1.0,
                         "legend.edgecolor": "0.6", "axes.unicode_minus": False})


def letter(ax, c):
    ax.text(0.0, 1.02, f"({c})", transform=ax.transAxes, ha="left", va="bottom", fontsize=10, fontweight="bold")


def unit(az):
    return np.array([np.sin(np.radians(az)), np.cos(np.radians(az))])


def _size(m):
    return 6 + 14 * np.clip(np.asarray(m, float) - 0.5, 0, None) ** 1.6


def _save(fig, out_dir, work, name):
    out = Path(out_dir or work) / name
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return out


def overview(run_dir=G.RUN_DIR, work=G.WORK, out_dir=None):
    """Stations, and every event in SCSN's catalog (open) and in this relocation (filled): map, and true-scale sections
    along and across the NE plane's strike through the ML 3.64's relocated hypocenter."""
    style()
    work = Path(work)
    pos = G.positions(run_dir, work)
    h = pos.attrs["hypocenter"]
    cat = pd.read_csv(work / "event_catalog.csv")
    sta = pd.read_csv(work / "station_table" / "FDSN_station.csv")
    strike = G.PLANES["NE plane"][0]
    toward = (strike + 90) % 360
    kx = 111.195 * np.cos(np.radians(h["lat"]))
    en = lambda lat, lon: np.c_[(np.asarray(lon) - h["lon"]) * kx, (np.asarray(lat) - h["lat"]) * 111.195]
    C, O = en(cat.latitude, cat.longitude), pos[["east", "north"]].values
    fig = plt.figure(figsize=(7.4, 7.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 0.62], hspace=0.24, wspace=0.24)
    ax = fig.add_subplot(gs[0, 0])
    for cm, xy in G.qfaults():
        ax.plot(xy[:, 0], xy[:, 1], color=CM if cm else "0.6", lw=0.6, zorder=1)
    ax.scatter(sta.Longitude, sta.Latitude, marker="^", s=34, color="w", edgecolor="k", lw=0.7, zorder=4)
    for r in sta.itertuples():
        ax.text(r.Longitude + 0.02, r.Latitude, r.Code, ha="left", va="center", fontsize=5.2, zorder=5)
    ax.plot(h["lon"], h["lat"], marker="*", ms=11, color=BURST["burst 2"], mec="k", mew=0.5, zorder=6)
    pad = 0.1
    ax.set_xlim(sta.Longitude.min() - pad, sta.Longitude.max() + pad)
    ax.set_ylim(sta.Latitude.min() - pad, sta.Latitude.max() + pad)
    ax.set_aspect(1 / np.cos(np.radians(h["lat"])))
    x0, y0 = ax.get_xlim()[0] + 0.06, ax.get_ylim()[0] + 0.06
    ax.plot([x0, x0 + 20 / kx], [y0, y0], color="k", lw=1.5)
    ax.text(x0 + 10 / kx, y0 + 0.02, "20 km", ha="center", va="bottom", fontsize=7)
    ax.set_xlabel("Longitude (°)")
    ax.set_ylabel("Latitude (°)")
    ax.set_title(f"{len(sta)} stations", fontsize=8.5)
    letter(ax, "a")
    bx = fig.add_subplot(gs[0, 1])
    for cm, xy in G.qfaults():
        bx.plot(xy[:, 0], xy[:, 1], color=CM if cm else "0.6", lw=1.0 if cm else 0.6, zorder=1)
    bx.scatter(cat.longitude, cat.latitude, s=_size(cat.magnitude), facecolor="none", edgecolor=SCSN, lw=0.6, zorder=2,
               label=f"SCSN catalog (ComCat): {len(cat)}")
    bx.scatter(pos.lon, pos.lat, s=_size(pos.magnitude), color="#0072B2", edgecolor="none", alpha=0.85, zorder=3,
               label=f"This run (HypoDD dt.cc): {len(pos)}")
    bx.plot(h["lon"], h["lat"], marker="*", ms=12, color=BURST["burst 2"], mec="k", mew=0.5, zorder=6, ls="",
            label="ML 3.64 (relocated)")
    a, st = unit(toward), unit(strike)
    for p, q, lab in ((-6 * a, 6 * a, ("A", "A′")), (-6 * st, 6 * st, ("B", "B′"))):
        bx.plot([h["lon"] + p[0] / kx, h["lon"] + q[0] / kx], [h["lat"] + p[1] / 111.195, h["lat"] + q[1] / 111.195],
                color="k", lw=0.6, zorder=4)
        bx.text(h["lon"] + p[0] / kx, h["lat"] + p[1] / 111.195, lab[0], ha="center", va="top", fontsize=8)
        bx.text(h["lon"] + q[0] / kx, h["lat"] + q[1] / 111.195, lab[1], ha="center", va="bottom", fontsize=8)
    bx.set_xlim(h["lon"] - 9 / kx, h["lon"] + 9 / kx)
    bx.set_ylim(h["lat"] - 9 / 111.195, h["lat"] + 9 / 111.195)
    bx.set_aspect(1 / np.cos(np.radians(h["lat"])))
    bx.set_xticks(np.round(np.arange(-116.30, -116.13, 0.05), 2))
    bx.xaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter("%.2f"))
    bx.set_xlabel("Longitude (°)")
    letter(bx, "b")
    zc, zo = cat.depth.values, h["depth_km"] + pos.down.values
    for k, (ax_, x_c, x_o, lab, lim) in enumerate(((fig.add_subplot(gs[1, 0]), C @ st, O @ st, f"Along strike, toward {strike:.0f}° (km); B to B′", (-8, 8)),
                                                  (fig.add_subplot(gs[1, 1]), C @ a, O @ a, f"Across strike, toward {toward:.0f}° (km); A to A′", (-8, 8)))):
        ax_.scatter(x_c, -zc, s=_size(cat.magnitude), facecolor="none", edgecolor=SCSN, lw=0.6, zorder=2)
        ax_.scatter(x_o, -zo, s=_size(pos.magnitude), color="#0072B2", edgecolor="none", alpha=0.85, zorder=3)
        ax_.plot(0, -h["depth_km"], marker="*", ms=12, color=BURST["burst 2"], mec="k", mew=0.5, zorder=6)
        ax_.set_xlim(*lim)
        ax_.set_ylim(-16, 0.5)
        t = np.arange(-16, 1, 4)
        ax_.set_yticks(t)
        ax_.set_yticklabels([f"{-v:.0f}" for v in t])
        ax_.set_aspect("equal")
        ax_.set_xlabel(lab)
        if k == 0:
            ax_.set_ylabel("Depth (km)")
        letter(ax_, "cd"[k])
    hd, lb = bx.get_legend_handles_labels()
    hd += [Line2D([], [], marker="^", ls="", ms=6, mfc="w", mec="k"), Line2D([], [], color=CM, lw=1.0),
           Line2D([], [], color="0.6", lw=0.6)]
    lb += ["Station", "Elsinore fault zone, Coyote Mountain section", "Other Quaternary faults (USGS)"]
    fig.legend(hd, lb, loc="lower center", bbox_to_anchor=(0.5, 0.91), ncol=3, fontsize=7,
               title="Symbol size: magnitude; sections (c, d): all events, true scale, through the ML 3.64's relocated hypocenter",
               title_fontsize=7)
    return _save(fig, out_dir, work, "ocotillo2026_overview.png")


def apparent_trace(sdr, toward, x0, z0, x):
    """The trace of a plane (strike, dip) through a point at (x0 along `toward`, depth z0) in the vertical section
    toward `toward`, at that point's own position along the section's normal: depths (same units) at x."""
    n = G.plane_basis(*sdr[:2])[2]
    return z0 - (n[:2] @ unit(toward)) / n[2] * (np.asarray(x, float) - x0)


def bursts(run_dir=G.RUN_DIR, work=G.WORK, out_dir=None):
    """The three bursts close up (m from the ML 3.64's relocated hypocenter): map, the sections across each of the
    ML 3.64's nodal planes, and depth against time; 95 % bootstrap error bars."""
    style()
    pos = G.positions(run_dir, work)
    h = pos.attrs["hypocenter"]
    d = pos[pos.cc_data & (pos.burst != "other")].copy()
    X = d[["east", "north", "down"]].values * 1e3
    p = pos.set_index("event")
    X77 = p.loc[G.ML377, ["east", "north", "down"]].values.astype(float) * 1e3
    kx = 111.195 * np.cos(np.radians(h["lat"]))
    fig = plt.figure(figsize=(7.4, 12.6))
    gs = fig.add_gridspec(3, 2, height_ratios=[1.0, 1.05, 0.55], hspace=0.36, wspace=0.28)
    C77 = BURST["burst 3"]

    def dots(ax, x, y, ex, ey):
        for b in G.BURSTS:
            k = (d.burst == b).values & ~d.event.isin(G.BIG).values
            ax.errorbar(x[k], y[k], xerr=ex[k], yerr=ey[k], fmt="none", ecolor=BURST[b], elinewidth=0.6, alpha=0.6, zorder=2)
            ax.scatter(x[k], y[k], s=_size(d.magnitude[k]), color=BURST[b], edgecolor="k", lw=0.3, zorder=3)
        for e in G.BIG:
            k = (d.event == e).values
            b = d.burst[k].iloc[0]
            ax.errorbar(x[k], y[k], xerr=ex[k], yerr=ey[k], fmt="none", ecolor="k", elinewidth=0.8, zorder=4)
            ax.scatter(x[k], y[k], marker="*", s=230, color=BURST[b], edgecolor="k", lw=0.6, zorder=5)

    # (a) map
    ax = fig.add_subplot(gs[0, :])
    for cm, xy in G.qfaults():
        if cm:
            ax.plot((xy[:, 0] - h["lon"]) * kx * 1e3, (xy[:, 1] - h["lat"]) * 111.195 * 1e3, color=CM, lw=1.0, zorder=1)
    r = np.array([-600, 600])
    for name, sdr in G.PLANES.items():
        col, ls, lw = PLS[name]
        ax.plot(r * unit(sdr[0])[0], r * unit(sdr[0])[1], color=col, ls=ls, lw=lw, zorder=1)
    for name, sdr in G.ML377_PLANES.items():
        ax.plot(X77[0] + r * unit(sdr[0])[0], X77[1] + r * unit(sdr[0])[1], color=C77, ls=PLS[name][1], lw=PLS[name][2], zorder=1)
    dots(ax, X[:, 0], X[:, 1], d.ex95.values, d.ey95.values)
    ax.set_xlim(-600, 600)
    ax.set_ylim(-450, 550)
    ax.set_aspect("equal")
    ax.set_xlabel("East of the ML 3.64 (m)")
    ax.set_ylabel("North (m)")
    letter(ax, "a")
    pl = lambda P, nm: f"{P[nm][0]:.0f}/{P[nm][1]:.0f}"
    hd = [Line2D([], [], marker="o", ls="", ms=6, mfc=BURST[b], mec="k", mew=0.3, label=BURST_NAME[b]) for b in G.BURSTS]
    hd += [Line2D([], [], marker="*", ls="", ms=12, mfc="w", mec="k", label="The three burst events"),
           Line2D([], [], color="k", lw=1.1, label=f"ML 3.64's NE plane, {pl(G.PLANES, 'NE plane')} (SCSN)"),
           Line2D([], [], color="k", ls=(0, (4, 2)), lw=1.0, label=f"ML 3.64's NW plane, {pl(G.PLANES, 'NW plane')} (SCSN)"),
           Line2D([], [], color=C77, lw=1.1, label=f"ML 3.77's NE plane, {pl(G.ML377_PLANES, 'NE plane')} (SCSN)"),
           Line2D([], [], color=C77, ls=(0, (4, 2)), lw=1.0, label=f"ML 3.77's NW plane, {pl(G.ML377_PLANES, 'NW plane')} (SCSN)"),
           Line2D([], [], color=CM, lw=1.0, label=f"Coyote Mountain section traces, at the surface {h['depth_km']:.1f} km above")]
    ax.legend(handles=hd, loc="lower center", bbox_to_anchor=(0.5, 1.05), ncol=2, fontsize=7,
              title="Events with cross-correlation data; bars: 95 % bootstrap errors", title_fontsize=7)
    # (b, c) across each of the ML 3.64's planes: that plane is the vertical line through 0; the ML 3.77's matching
    # plane is drawn through the ML 3.77, at its own position along the section's normal
    for k, name in enumerate(("NE plane", "NW plane")):
        sdr = G.PLANES[name]
        toward = (sdr[0] + 90) % 360
        x = X[:, :2] @ unit(toward)
        ex = np.hypot(d.ex95.values * unit(toward)[0], d.ey95.values * unit(toward)[1])
        bx = fig.add_subplot(gs[1, k])
        bx.axvline(0, color="k", ls=PLS[name][1], lw=PLS[name][2], zorder=1)
        xs = np.array([-450.0, 450.0])
        bx.plot(xs, -apparent_trace(G.ML377_PLANES[name], toward, X77[:2] @ unit(toward), X77[2], xs), color=C77,
                ls=PLS[name][1], lw=PLS[name][2], zorder=1)
        dots(bx, x, -X[:, 2], ex, d.ez95.values)
        bx.set_xlim(-450, 450)
        bx.set_ylim(-700, 400)
        bx.set_aspect("equal")
        bx.set_xlabel(f"Across the ML 3.64's {name}, toward {toward:.0f}° (m)")
        bx.set_ylabel("Above the ML 3.64 (m)" if k == 0 else "")
        bx.set_title(f"Across the {name}s ({sdr[0]:.0f}° and {G.ML377_PLANES[name][0]:.0f}°)", fontsize=8.5, loc="right")
        letter(bx, "bc"[k])
    # (d) depth against time after each burst's event
    cx = fig.add_subplot(gs[2, :])
    for b in G.BURSTS:
        x = d[d.burst == b]
        hrs = (pd.to_datetime(x.time) - pd.Timestamp(p.loc[G.BURST_EVENT[b], "time"])).dt.total_seconds() / 3600
        k = x.event.isin(G.BIG).values
        cx.errorbar(hrs, -x.down * 1e3, yerr=x.ez95, fmt="none", ecolor=BURST[b], elinewidth=0.6, alpha=0.6, zorder=2)
        cx.scatter(hrs[~k], -x.down[~k] * 1e3, s=_size(x.magnitude[~k]), color=BURST[b], edgecolor="k", lw=0.3, zorder=3)
        cx.scatter(hrs[k], -x.down[k] * 1e3, marker="*", s=230, color=BURST[b], edgecolor="k", lw=0.6, zorder=5)
        cx.axhline(-x.down.mean() * 1e3, color=BURST[b], lw=0.8, ls=(0, (3, 2)), zorder=1)
    cx.set_xscale("symlog", linthresh=0.1, linscale=0.5)
    ticks = [-1, 0, 0.1, 1, 10, 50]
    cx.set_xticks(ticks)
    cx.set_xticklabels([f"{v:g}" for v in ticks])
    cx.set_xlim(-1.5, 60)
    cx.set_ylim(-700, 400)
    cx.set_xlabel("Hours after the burst's event (logarithmic beyond 0.1 h)")
    cx.set_ylabel("Above the ML 3.64 (m)")
    cx.text(0.99, 0.04, "Dashed: each burst's mean depth", transform=cx.transAxes, ha="right", va="bottom", fontsize=7)
    letter(cx, "d")
    return _save(fig, out_dir, work, "ocotillo2026_bursts.png")


def mechanisms_table(run_dir, work, pos):
    """The reliable mechanisms with their class (against SCSN's solution of the ML 3.64) and position."""
    fm = G.mechanisms(run_dir, work)
    fm = fm[fm.reliable].merge(pos, on="event")

    def cls(r):
        if G.kagan((r.strike, r.dip, r.rake), G.SCSN_FM) <= 30:
            return "like the ML 3.64"
        s = G.style((r.strike, r.dip, r.rake))
        return s if s in ("normal", "reverse") else "other strike-slip or oblique"
    fm["cls"] = fm.apply(cls, axis=1)
    return fm


def mechanisms(run_dir=G.RUN_DIR, work=G.WORK, out_dir=None):
    from obspy.imaging.beachball import beach
    style()
    pos = G.positions(run_dir, work)
    mech = mechanisms_table(run_dir, work, pos)
    big = mech.event.isin(list(G.BIG)).values
    toward = (G.PLANES["NE plane"][0] + 90) % 360
    fig = plt.figure(figsize=(7.4, 9.6))
    ax = fig.add_axes([0.10, 0.50, 0.86, 0.37])
    r = np.array([-600, 600])
    for name, sdr in G.PLANES.items():
        col, ls, lw = PLS[name]
        ax.plot(r * unit(sdr[0])[0], r * unit(sdr[0])[1], color=col, ls=ls, lw=lw, zorder=1)
    for i, m in enumerate(mech.itertuples()):
        w = 90 if big[i] else 60
        ax.add_collection(beach((m.strike, m.dip, m.rake), xy=(m.east * 1e3, m.north * 1e3), width=w,
                                facecolor=CLS[m.cls], edgecolor="k", linewidth=0.8 if big[i] else 0.4, zorder=6 if big[i] else 5))
    ax.set_xlim(-600, 600)
    ax.set_ylim(-400, 500)
    ax.set_aspect("equal")
    ax.set_xlabel("East of the ML 3.64 (m)")
    ax.set_ylabel("North (m)")
    letter(ax, "a")
    hd = [Line2D([], [], marker="o", ls="", ms=7, mfc=c, mec="k", label=f"{k} ({int((mech.cls == k).sum())})")
          for k, c in CLS.items() if (mech.cls == k).any()]
    hd += [Line2D([], [], color="k", lw=1.1, label="ML 3.64's NE plane (SCSN)"),
           Line2D([], [], color="k", ls=(0, (4, 2)), lw=1.0, label="ML 3.64's NW plane (SCSN)")]
    ax.legend(handles=hd, loc="lower center", bbox_to_anchor=(0.5, 1.04), ncol=2, fontsize=7,
              title="SKHASH, quality A or B with one solution; large: the ML 3.61, ML 3.64 and ML 3.77; lower hemisphere",
              title_fontsize=7)
    bx = fig.add_axes([0.09, 0.03, 0.42, 0.40])
    bx.axvline(0, color="k", lw=1.1, zorder=1)
    for i, m in enumerate(mech.itertuples()):
        x = np.array([m.east, m.north]) @ unit(toward) * 1e3
        w = 90 if big[i] else 60
        bx.add_collection(beach(G.section_view((m.strike, m.dip, m.rake), toward), xy=(x, -m.down * 1e3), width=w,
                                facecolor=CLS[m.cls], edgecolor="k", linewidth=0.8 if big[i] else 0.4, zorder=6 if big[i] else 5))
    bx.set_xlim(-450, 450)
    bx.set_ylim(-700, 400)
    bx.set_aspect("equal")
    bx.set_xlabel(f"Across the NE plane, toward {toward:.0f}° (m)")
    bx.set_ylabel("Above the ML 3.64 (m)")
    bx.text(0.97, 0.03, "Seen from the side:\nthe hemisphere\nbehind the section", transform=bx.transAxes, ha="right", va="bottom", fontsize=7)
    letter(bx, "b")
    solutions_grid(fig.add_axes([0.58, 0.03, 0.40, 0.40]))
    return _save(fig, out_dir, work, "ocotillo2026_mechanisms.png")


def solutions_grid(cx):
    """(c) The three burst events: SCSN's automatic first-motion solution and SKHASH's (this run), lower hemisphere."""
    from obspy.imaging.beachball import beach
    fm = G.mechanisms().set_index("event")
    sm = G.scsn_mechanisms()
    for j, (e, lab) in enumerate(((G.ML361, "ML 3.61, 26 Nov"), (G.ML364, "ML 3.64, 1 Dec"), (G.ML377, "ML 3.77, 3 Dec"))):
        y = 1.0 - j * 1.25
        cx.text(-0.15, y, lab, ha="right", va="center", fontsize=7.5, rotation=90)
        for i, (who, sdr, col) in enumerate((("SCSN", tuple(sm.loc[e, ["np1_strike", "np1_dip", "np1_rake"]]), "0.35"),
                                             (f"this run ({fm.loc[e, 'quality']})", tuple(fm.loc[e, ["strike", "dip", "rake"]]), "#0072B2"))):
            x = 0.55 + i * 1.25
            cx.add_collection(beach(sdr, xy=(x, y), width=0.85, facecolor=col, edgecolor="k", linewidth=0.6))
            cx.text(x, y - 0.5, f"{who}\n{sdr[0]:.0f}/{sdr[1]:.0f}/{sdr[2]:.0f}", ha="center", va="top", fontsize=6.8)
    cx.set_xlim(-0.3, 2.4)
    cx.set_ylim(-2.2, 1.5)
    cx.set_aspect("equal")
    cx.axis("off")
    cx.text(0.0, 1.0, "(c)", transform=cx.transAxes, ha="left", va="bottom", fontsize=10, fontweight="bold")
    cx.text(0.12, 1.0, "The three burst events (lower hemisphere)", transform=cx.transAxes, ha="left", va="bottom", fontsize=7.5)


def draw(run_dir=G.RUN_DIR, work=G.WORK, out_dir=None):
    return [overview(run_dir, work, out_dir), bursts(run_dir, work, out_dir), mechanisms(run_dir, work, out_dir)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", default=str(G.RUN_DIR))
    ap.add_argument("--work", default=str(G.WORK))
    ap.add_argument("--out-dir", help="default: the --work folder")
    a = ap.parse_args()
    for p in draw(a.run_dir, a.work, a.out_dir):
        print("wrote", p)


if __name__ == "__main__":
    main()
