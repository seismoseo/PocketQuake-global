"""The figures of the Manhattan Beach 2026 example (matplotlib; PyGMT only for the shoreline, optional), from a
finished run (`examples/manhattanbeach2026.sh apply`):

  manhattanbeach2026.png         (a) map with the moment-tensor beachballs (lower hemisphere); (b) the true-scale
                                 section looking WNW along the strike of USGS Mww plane 2: the two nodal planes
                                 form an X through the hypocenter, and the beachballs are drawn as seen in this
                                 section (the hemisphere behind it), so their nodal lines run parallel to the X
  manhattanbeach2026_plane2.png  the sequence on USGS Mww plane 2 (303/43), seen face-on from the hanging wall:
                                 all events, edge-on view, five time windows, position against time
  manhattanbeach2026_planes.png  one fault plane or two (planes.py): the two-plane split in map view and seen along
                                 the planes' intersection line (both edge-on), each aftershock's distance to both
                                 planes, the planes' bootstrap orientations, the null test

    python examples/manhattanbeach2026/figure.py [--out-dir work/manhattanbeach2026a]

The README shows the reference run's copies (docs/images/manhattanbeach2026*.png).
"""
from __future__ import annotations

import argparse
import os
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pqglobal                                        # noqa: F401,E402
import geometry as G                                   # noqa: E402

import matplotlib                                      # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                        # noqa: E402
from matplotlib.colors import ListedColormap, LogNorm  # noqa: E402
from matplotlib.lines import Line2D                    # noqa: E402
from matplotlib.patches import Circle                  # noqa: E402

SEC = G.USGS_MWW_2[0] + 90                     # the section looks along the strike of plane 2: x toward 33.3 deg
CMAP = ListedColormap(plt.get_cmap("viridis")(np.linspace(0.0, 0.88, 256)))
TNORM = LogNorm(1, 3000)                       # minutes; snapshot C reaches 2.0 days (2,900 min)
FORE, MAIN = "#E69F00", "#D55E00"
PCOL = {"plane 2": "#009E73", "plane 1": "#CC79A7", "fitted": "0.15"}
PLS = {"plane 2": "-", "plane 1": (0, (5, 2.5)), "fitted": (0, (1, 1.6))}
BB = {"us": "0.15", "ci": "#56B4E9"}           # beachball fill: USGS dark, SCSN blue
OFF_MAX = 0.5                                  # face-on view: filled within 0.5 km of the plane, open farther
WINDOWS = [("Foreshocks", -1e9, 0), ("0–10 min", 0, 10), ("10–60 min", 10, 60), ("1–3 h", 60, 180), ("after 3 h", 180, 1e9)]


def style():
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Helvetica", "Arial", "Nimbus Sans", "DejaVu Sans"],
                         "font.size": 9, "axes.linewidth": 0.8, "pdf.fonttype": 42, "legend.framealpha": 1.0,
                         "legend.edgecolor": "0.6", "axes.unicode_minus": False})


def letter(ax, c):
    ax.text(0.0, 1.02, f"({c})", transform=ax.transAxes, ha="left", va="bottom", fontsize=10, fontweight="bold")


def sz(m):
    return 7 + 5.0 * np.clip(np.asarray(m, float) - 1.0, 0, None) ** 2


def tcol(minutes):
    return CMAP(TNORM(np.clip(np.asarray(minutes, float), 1, 400)))


def events(ax, x, y, d, filled=None, err=None, small=False, mainshock=True, fore=True):
    """Aftershocks colored by time after the mainshock (open where not `filled`), foreshocks orange diamonds,
    the mainshock a star; err = (xerr, yerr) in km."""
    x, y = np.asarray(x), np.asarray(y)
    k = 0.55 if small else 1.0
    filled = np.ones(len(d), bool) if filled is None else np.asarray(filled)
    o = np.argsort(-d.magnitude.values)
    aft = (d.minutes.values > 0) & ~d.ms.values
    fo = d.minutes.values < 0
    if err is not None:
        m = aft | fo
        ax.errorbar(x[m], y[m], xerr=err[0][m], yerr=err[1][m], fmt="none", ecolor="0.55", elinewidth=0.4, capsize=0, zorder=2)
    for msk, fill in ((aft & filled, True), (aft & ~filled, False)):
        i = o[msk[o]]
        if len(i):
            c = tcol(d.minutes.values[i])
            if fill:
                ax.scatter(x[i], y[i], s=sz(d.magnitude.values[i]) * k, c=c, edgecolor="k", lw=0.35, zorder=4)
            else:
                ax.scatter(x[i], y[i], s=sz(d.magnitude.values[i]) * k, facecolor="none", edgecolor=c, lw=1.0, zorder=4)
    if fore and fo.any():
        i = o[fo[o]]
        ax.scatter(x[i], y[i], s=sz(d.magnitude.values[i]) * k * 0.9 + 4, marker="D", color=FORE, edgecolor="k", lw=0.4, zorder=5)
    if mainshock and d.ms.any():
        i = np.flatnonzero(d.ms.values)
        ax.scatter(x[i], y[i], marker="*", s=260 * k, color=MAIN, edgecolor="k", lw=0.6, zorder=7)


def colorbar(fig, axs, **kw):
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=TNORM, cmap=CMAP), ax=axs, **kw)
    cb.set_label("Aftershocks: minutes after the mainshock")
    cb.set_ticks([1, 3, 10, 30, 100, 300, 1000, 3000])
    cb.set_ticklabels(["1", "3", "10", "30", "100", "300", "1000", "3000"])


def offframe(ax, x, y):
    """Note how many points lie outside the axes' limits (frames sized for the main cloud; snapshot C's remote burst)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    (x0, x1), (y0, y1) = sorted(ax.get_xlim()), sorted(ax.get_ylim())
    n = int(((x < x0) | (x > x1) | (y < y0) | (y > y1)).sum())
    if n:
        ax.text(0.98, 0.02, f"{n} event{'s' if n > 1 else ''} beyond the frame", transform=ax.transAxes, ha="right", va="bottom",
                fontsize=6.3, color="0.3", zorder=60)


def depth_ticks(ax):
    from matplotlib.ticker import FuncFormatter
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{-v:g}" if abs(v) > 1e-9 else "0"))


def plane_trace(sdr, x, az=SEC, along=0.0):
    """Elevation (km above the hypocenter) of a plane through the hypocenter in the vertical section toward az, at
    `along` km toward the strike of plane 2 (plane 2's trace does not move with it; plane 1's does)."""
    st2 = np.array([np.sin(np.radians(G.USGS_MWW_2[0])), np.cos(np.radians(G.USGS_MWW_2[0])), 0.0])
    ex = np.array([np.sin(np.radians(az)), np.cos(np.radians(az)), 0.0])
    n = G.normal_of(sdr[0], sdr[1])
    return (along * (n @ st2) + np.asarray(x) * (n @ ex)) / n[2]


def beachball(ax, fm, xy, width, fc):
    from obspy.imaging.beachball import beach
    ax.add_collection(beach(fm, xy=xy, width=width, facecolor=fc, edgecolor="k", linewidth=0.6, zorder=20))  # data units


def coastline_km(lat0, lon0, pad=0.15):
    """GSHHG shoreline around the hypocenter in km (east, north) from it, NaN between segments; None without PyGMT."""
    try:
        os.environ.setdefault("GMT_SESSIONDIR", tempfile.mkdtemp(prefix="gmt_"))
        import pygmt
    except Exception:                                   # noqa: BLE001  (the map is drawn without the shore)
        return None
    f = Path(tempfile.mkdtemp(prefix="coast_")) / "coast.txt"
    with pygmt.clib.Session() as s:
        s.call_module("coast", f"-R{lon0 - pad}/{lon0 + pad}/{lat0 - pad}/{lat0 + pad} -Df -W -M ->{f}")
    xs, ys = [], []
    for ln in open(f):
        if ln.startswith(">"):
            xs.append(np.nan)
            ys.append(np.nan)
        else:
            lon, lat = map(float, ln.split()[:2])
            e, n, _ = G.enu([lat], [lon], [0.0], lat0, lon0)[0]
            xs.append(e)
            ys.append(n)
    return pd.DataFrame(dict(east=xs, north=ys))


def land(ax, coast):
    if coast is None:
        return
    xs, ys = coast.east.values, coast.north.values
    for seg in np.split(np.c_[xs, ys], np.flatnonzero(np.isnan(xs))):
        seg = seg[~np.isnan(seg[:, 0])]
        if len(seg) > 2:                                # land is east of the shore here
            poly = np.vstack([seg, [[60, seg[-1, 1]], [60, seg[0, 1]]]])
            ax.fill(poly[:, 0], poly[:, 1], color="0.93", zorder=0, lw=0)
            ax.plot(seg[:, 0], seg[:, 1], color="0.45", lw=0.6, zorder=1)


def legend(fig, y, planes=True, open_=False, ncol=3):
    h = [Line2D([], [], marker="*", ls="", ms=12, mfc=MAIN, mec="k", mew=0.6, label="Mw 5.01 mainshock"),
         Line2D([], [], marker="D", ls="", ms=5, mfc=FORE, mec="k", mew=0.4, label="Foreshocks"),
         Line2D([], [], marker="o", ls="", ms=6, mfc=CMAP(0.55), mec="k", mew=0.35, label="Aftershocks (color: time)")]
    if open_:
        h.append(Line2D([], [], marker="o", ls="", ms=6, mfc="none", mec=CMAP(0.55), mew=1.0, label=f"More than {OFF_MAX} km off the plane"))
    if planes:
        h += [Line2D([], [], color=PCOL["plane 2"], ls=PLS["plane 2"], lw=1.6, label="USGS Mww plane 2, 303/43 (dips NE)"),
              Line2D([], [], color=PCOL["plane 1"], ls=PLS["plane 1"], lw=1.4, label="USGS Mww plane 1, 106/48 (dips SSW)"),
              Line2D([], [], color=PCOL["fitted"], ls=PLS["fitted"], lw=1.4, label="Plane fitted to the aftershocks")]
    fig.legend(handles=h, loc="lower center", bbox_to_anchor=(0.5, y), ncol=ncol, fontsize=7.2, columnspacing=1.2,
               handlelength=2.6).set_zorder(50)


def overview(pos, mts, coast=None):
    """(a) map, (b) the section A-A' across the strike of plane 2, with the moment tensors."""
    style()
    d = pos
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 4.1), gridspec_kw=dict(wspace=0.22, width_ratios=[1.0, 1.08]))
    a = np.radians(SEC)
    ax = axs[0]
    land(ax, coast)
    ax.text(6.8, 4.3, "Land", ha="right", va="top", fontsize=7.5, color="0.4")
    L = 3.3
    ax.plot([-L * np.sin(a), L * np.sin(a)], [-L * np.cos(a), L * np.cos(a)], color="0.25", lw=0.9, zorder=2)
    ax.text(-L * np.sin(a) + 0.15, -L * np.cos(a) - 0.05, "A", ha="left", va="top", fontsize=8.5, fontweight="bold")
    ax.text(L * np.sin(a) + 0.12, L * np.cos(a) + 0.12, "A′", ha="left", va="bottom", fontsize=8.5, fontweight="bold")
    events(ax, d.east, d.north, d)
    place = {"ci41581136": (3.3, 1.5), "ci41581512": (-0.1, 3.2), "ci41581824": (-2.6, 3.2), "ci41581864": (-3.7, -2.2),
             "ci41582168": (3.2, -1.9), "ci41581448": (0.9, -3.0)}
    for r in mts.itertuples():
        bx, by = place.get(r.event, (r.east + 1.5, r.north + 1.5))
        w = 1.35 if r.event == G.MAINSHOCK else 0.95
        ax.plot([r.east, bx], [r.north, by], color="0.3", lw=0.6, zorder=5)
        beachball(ax, (r.strike, r.dip, r.rake), (bx, by), w, BB[r.source])
        ax.text(bx, by - w / 2 - 0.12, f"M {r.magnitude:.2f}\n{r.solution}", ha="center", va="top", fontsize=6.3, zorder=21,
                bbox=dict(fc="white", ec="none", pad=0.4, alpha=0.85))
    ax.plot([4.4, 6.4], [-4.2, -4.2], color="k", lw=1.5, solid_capstyle="butt")
    ax.text(5.4, -4.1, "2 km", ha="center", va="bottom", fontsize=7.5)
    ax.set_xlim(-4.6, 7.0)
    ax.set_ylim(-4.6, 4.6)
    ax.set_aspect("equal")
    ax.set_xlabel("East of the hypocenter (km)")
    ax.set_ylabel("North of the hypocenter (km)")
    ax.set_title("Map", fontsize=8, loc="right")
    # (b) section A-A'
    ax = axs[1]
    xr, yr = (-3.6, 3.0), (-2.4, 3.3)
    x = np.linspace(*xr, 50)
    ax.plot(x, plane_trace(G.USGS_MWW_2, x), color=PCOL["plane 2"], ls=PLS["plane 2"], lw=1.5, zorder=3)
    y0, y1 = plane_trace(G.USGS_MWW_1, x, along=d.plane2_along.min()), plane_trace(G.USGS_MWW_1, x, along=d.plane2_along.max())
    ax.fill_between(x, np.minimum(y0, y1), np.maximum(y0, y1), color=PCOL["plane 1"], alpha=0.12, lw=0, zorder=1)
    ax.plot(x, plane_trace(G.USGS_MWW_1, x), color=PCOL["plane 1"], ls=PLS["plane 1"], lw=1.5, zorder=3)
    ax.text(-2.15, -2.05, "plane 1 across\nthe cloud's length", fontsize=6.3, color="#A0507F", ha="right", va="center", zorder=22)
    aft = d[d.minutes > 0]
    P = aft[["east", "north", "down"]].values
    st, dp, _ = G.plane_of(P)
    c = P.mean(0)
    cx = c[0] * np.sin(a) + c[1] * np.cos(a)
    slope = np.tan(np.radians(dp)) * np.cos(np.radians(SEC - (st + 90)))
    ax.plot(x, -c[2] - slope * (x - cx), color=PCOL["fitted"], ls=PLS["fitted"], lw=1.4, zorder=3)
    sx = d.east.values * np.sin(a) + d.north.values * np.cos(a)
    e_h = np.hypot(d.ex95.values * np.sin(a), d.ey95.values * np.cos(a)) / 1000
    events(ax, sx, -d.down.values, d, err=(e_h, d.ez95.values / 1000))
    splace = {"ci41581136": (1.75, 2.35), "ci41581512": (-0.2, 2.4), "ci41581824": (-1.55, 2.4), "ci41581864": (-2.9, 2.4),
              "ci41582168": (2.4, -0.8), "ci41581448": (-1.35, -1.45)}
    for r in mts.itertuples():
        bx, by = splace.get(r.event, (r.east, 2.4))
        w = 1.05 if r.event == G.MAINSHOCK else 0.78
        ax.plot([r.east * np.sin(a) + r.north * np.cos(a), bx], [-r.down, by], color="0.3", lw=0.6, zorder=5)
        beachball(ax, G.section_view((r.strike, r.dip, r.rake), SEC), (bx, by), w, BB[r.source])
        ax.text(bx, by - w / 2 - 0.1, f"M {r.magnitude:.2f}\n{r.solution}", ha="center", va="top", fontsize=5.9, zorder=21,
                bbox=dict(fc="white", ec="none", pad=0.4, alpha=0.85))
    box = dict(fc="white", ec="none", pad=0.6)
    ax.text(xr[0] + 0.1, yr[1] - 0.12, "A  (SSW)", ha="left", va="top", fontsize=8, fontweight="bold", bbox=box, zorder=22)
    ax.text(xr[1] - 0.1, yr[1] - 0.12, "(NNE)  A′", ha="right", va="top", fontsize=8, fontweight="bold", bbox=box, zorder=22)
    ax.set_xlim(*xr)
    ax.set_ylim(*yr)
    ax.set_aspect("equal")
    offframe(ax, sx, -d.down.values)
    depth_ticks(ax)
    ax.set_xlabel("Distance toward 33° from the hypocenter (km)")
    ax.set_ylabel("Depth below the hypocenter (km)")
    ax.set_title("Section A–A′, looking WNW", fontsize=8, loc="right")
    colorbar(fig, axs, orientation="horizontal", fraction=0.045, pad=0.14, aspect=50)
    legend(fig, 0.93)
    for ax_, c_ in zip(axs, "ab"):
        letter(ax_, c_)
    return fig


def _face(ax, d, sdr, small=False, rake_arrow=True):
    xa, ya, off = d.plane2_along.values, d.plane2_updip.values, d.plane2_off.values
    ax.add_patch(Circle((0, 0), float(G.crack_radius_km(5.01)), fill=False, ec=MAIN, lw=0.9, ls=(0, (4, 2)), zorder=2))
    for r in d[(d.magnitude >= 3.0) & ~d.ms].itertuples():
        col = FORE if r.minutes < 0 else tcol(r.minutes)
        ax.add_patch(Circle((r.plane2_along, r.plane2_updip), r.crack_radius_km, facecolor=col, alpha=0.18, edgecolor=col, lw=0.8, zorder=2))
    events(ax, xa, ya, d, filled=np.abs(off) <= OFF_MAX, small=small)
    if rake_arrow:
        lam = np.radians(sdr[2])
        ax.annotate("", xy=(1.1 * np.cos(lam), 1.1 * np.sin(lam)), xytext=(0, 0), zorder=8,
                    arrowprops=dict(arrowstyle="-|>", color="k", lw=1.3, shrinkA=0, shrinkB=0, mutation_scale=10))
    ax.set_aspect("equal")


def plane_view(pos):
    """The sequence on USGS Mww plane 2, seen face-on from the hanging wall (along strike to the right = 303 deg)."""
    style()
    d, sdr = pos, G.USGS_MWW_2
    dip = sdr[1]
    fig = plt.figure(figsize=(7.4, 8.4))
    gs = fig.add_gridspec(3, 5, height_ratios=[2.55, 1.15, 1.25], hspace=0.42, wspace=0.08)
    ax = fig.add_subplot(gs[0, :4])
    axe = fig.add_subplot(gs[0, 4], sharey=ax)
    _face(ax, d, sdr)
    xr = (min(-2.3, d.plane2_along.min() - 0.4), max(2.3, d.plane2_along.max() + 0.4))
    yr = (min(-1.6, d.plane2_updip.min() - 0.3), max(2.6, d.plane2_updip.max() + 0.3))
    ax.set_xlim(*xr)
    ax.set_ylim(*yr)
    ax.axhline(0, color="0.8", lw=0.5, zorder=0)
    ax.axvline(0, color="0.8", lw=0.5, zorder=0)
    tb = dict(fontsize=7, color="0.3", zorder=9)
    ax.text(xr[0] + 0.06, yr[0] + 0.06, "← ESE (123°)", ha="left", va="bottom", **tb)
    ax.text(xr[1] - 0.06, yr[0] + 0.06, "WNW (303°) →", ha="right", va="bottom", **tb)
    ax.text(xr[0] + 0.06, yr[1] - 0.06, "↑ up-dip: shallower, SSW", ha="left", va="top", **tb)
    ax.text(xr[0] + 0.06, yr[0] + 0.32, "↓ down-dip: deeper, NNE", ha="left", va="bottom", **tb)
    ax.text(0.35, yr[0] + 0.05, "Mw 5.01 crack at 3 MPa\n(centered on the hypocenter)", fontsize=6.5, color=MAIN, ha="center",
            va="bottom", zorder=9)
    lam = np.radians(sdr[2])
    ax.text(1.1 * np.cos(lam) - 0.08, 1.1 * np.sin(lam) + 0.38, f"hanging-wall slip\n(rake {sdr[2]:.0f}°)", fontsize=6.5, ha="right",
            va="center", zorder=9)                     # above the arrow's tip, clear of the M >= 3.9 labels
    for r in d[(d.magnitude >= 3.9) & ~d.ms].itertuples():
        ax.text(r.plane2_along, r.plane2_updip + r.crack_radius_km + 0.03, f"M {r.magnitude:.2f}", fontsize=6.5, ha="center",
                va="bottom", color="0.2", zorder=9)
    ax.set_xlabel("Along strike from the hypocenter (km)")
    ax.set_ylabel("Up-dip from the hypocenter (km)")
    ax.set_title("Plane 2 (303/43), seen from the hanging wall (NNE, above)", fontsize=8.5, loc="right")
    off = d.plane2_off.values
    events(axe, off, d.plane2_updip.values, d, filled=np.abs(off) <= OFF_MAX, small=True)
    axe.axvline(0, color=PCOL["plane 2"], lw=1.6, zorder=3)
    axe.axvspan(-OFF_MAX, OFF_MAX, color=PCOL["plane 2"], alpha=0.08, lw=0, zorder=0)
    axe.set_xlim(-1.6, 1.6)
    n_out = int((np.abs(off) > 1.6).sum())
    if n_out:
        axe.text(0.5, 0.01, f"{n_out} beyond ±1.6 km", transform=axe.transAxes, ha="center", va="bottom", fontsize=6.3, color="0.3")
    axe.set_xlabel("Off the plane (km)\n← footwall   hanging wall →", fontsize=7.5)
    axe.tick_params(labelleft=False)
    axe.set_title("Edge-on", fontsize=8.5, loc="right")
    from matplotlib.ticker import FuncFormatter
    sec = axe.secondary_yaxis("right", functions=(lambda u: -u * np.sin(np.radians(dip)), lambda z: -z / np.sin(np.radians(dip))))
    sec.set_ylabel("Depth below the hypocenter (km)")
    sec.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}" if abs(v) > 1e-9 else "0"))
    axes = [ax, axe]
    wax = [fig.add_subplot(gs[1, j]) for j in range(5)]
    prev = d.iloc[0:0]
    for j, (nm, lo, hi) in enumerate(WINDOWS):
        w = d[(d.minutes > lo) & (d.minutes <= hi) & ~d.ms] if lo > -1e8 else d[d.minutes < 0]
        a_ = wax[j]
        if len(prev):
            a_.scatter(prev.plane2_along, prev.plane2_updip, s=5, color="0.78", lw=0, zorder=1)
        _face(a_, pd.concat([w, d[d.ms]]), sdr, small=True, rake_arrow=False)
        a_.set_xlim(min(-2.6, xr[0]), max(3.0, xr[1]))
        a_.set_ylim(min(-1.4, yr[0]), max(2.4, yr[1]))
        a_.set_title(f"{nm} ({len(w)})", fontsize=8, loc="right")
        a_.axhline(0, color="0.85", lw=0.4, zorder=0)
        a_.axvline(0, color="0.85", lw=0.4, zorder=0)
        a_.tick_params(labelsize=7, labelleft=(j == 0))
        prev = pd.concat([prev, w])
    wax[0].set_ylabel("Up-dip (km)", fontsize=8)
    wax[2].set_xlabel("Along strike (km), toward 303° →", fontsize=8)
    tax = [fig.add_subplot(gs[2, 0:2]), fig.add_subplot(gs[2, 3:5])]
    aft = d[(d.minutes > 0) & ~d.ms]
    for a_, col, yl in ((tax[0], "plane2_along", "Along strike (km)\ntoward 303° →"), (tax[1], "plane2_updip", "Up-dip (km)\nshallower →")):
        events(a_, aft.minutes.values, aft[col].values, aft, filled=np.abs(aft.plane2_off.values) <= OFF_MAX, small=True,
               mainshock=False, fore=False)
        bigs = aft[aft.magnitude >= 3]
        a_.scatter(bigs.minutes, bigs[col], s=sz(bigs.magnitude) * 0.55 + 30, facecolor="none", edgecolor="k", lw=0.9, zorder=6)
        a_.axhline(0, color="0.6", lw=0.6, zorder=0)
        a_.set_xscale("log")
        a_.set_xlim(1, max(400.0, float(aft.minutes.max()) * 1.3))
        a_.set_xticks([1, 10, 100, 1000])
        a_.set_xticklabels(["1", "10", "100", "1000"])
        a_.set_xlabel("Minutes after the mainshock")
        a_.set_ylabel(yl, fontsize=8)
        for edge in (10, 60, 180):
            a_.axvline(edge, color="0.85", lw=0.5, zorder=0)
    tax[0].text(1.15, tax[0].get_ylim()[1], "rings: M ≥ 3", fontsize=6.5, va="top")
    axes += wax + tax
    legend(fig, 0.955, planes=False, open_=True, ncol=4)
    colorbar(fig, [ax, axe], orientation="vertical", fraction=0.02, pad=0.13, aspect=35)
    for a_, c_ in zip(axes, "abcdefghi"):
        letter(a_, c_)
    return fig


PCOLS = ["#0072B2", "#E69F00"]                    # plane A, plane B of the two-plane split


def _pole_xy(n):
    v = np.asarray(n, float)
    v = -v if v[2] < 0 else v                       # downward pole (east, north, down)
    i = np.degrees(np.arccos(min(1.0, v[2])))
    rr = np.sqrt(2) * np.sin(np.radians(i) / 2)
    az = np.arctan2(v[0], v[1])
    return rr * np.sin(az), rr * np.cos(az)


def planes_view(pos, analysis=None):
    """One fault plane or two: (a) map, (b) both planes edge-on (looking along their intersection line), (c) each
    aftershock's distance to both planes, (d) the planes' poles with their bootstrap orientations, (e) the null test."""
    import planes as PL
    style()
    res, aft, one, two, boot, null, L, x0 = analysis or PL.analyse(pos)
    lab = (aft.group == "B").values.astype(int)
    X = aft[["east", "north", "down"]].values
    tp = res["two_planes"]
    names = [f"Plane A {tp[0]['strike']:.0f}/{tp[0]['dip']:.0f} ({tp[0]['events']})", f"Plane B {tp[1]['strike']:.0f}/{tp[1]['dip']:.0f} ({tp[1]['events']})"]
    fig = plt.figure(figsize=(7.4, 6.4))
    gs = fig.add_gridspec(2, 3, hspace=0.42, wspace=0.42, height_ratios=[1.15, 1])
    ax = [fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1:]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1]),
          fig.add_subplot(gs[1, 2])]
    a0 = ax[0]
    for j in (0, 1):
        k = lab == j
        a0.scatter(X[k, 0], X[k, 1], s=12, color=PCOLS[j], edgecolor="k", lw=0.3, zorder=3, label=names[j])
        cc, nn = two[2][j]
        st, dp = PL.sd(nn)
        s_, dd = np.radians(st), np.radians(st + 90)
        a0.plot(cc[0] + np.array([-1.2, 1.2]) * np.sin(s_), cc[1] + np.array([-1.2, 1.2]) * np.cos(s_), color=PCOLS[j], lw=2.2, zorder=4)
        a0.plot([cc[0], cc[0] + 0.35 * np.sin(dd)], [cc[1], cc[1] + 0.35 * np.cos(dd)], color=PCOLS[j], lw=2.2, zorder=4)
        end = cc[:2] + 1.2 * np.array([np.sin(s_), np.cos(s_)])
        a0.text(end[0] + 0.2 * np.sin(dd), end[1] + 0.2 * np.cos(dd), f"dip {dp:.0f}°", color=PCOLS[j], fontsize=7, ha="center",
                va="center", zorder=5, bbox=dict(fc="white", ec="none", pad=0.2))
    Lh = np.array([L[0], L[1]]) / max(np.hypot(L[0], L[1]), 1e-9)
    a0.plot(x0[0] + np.array([-2.5, 2.5]) * Lh[0], x0[1] + np.array([-2.5, 2.5]) * Lh[1], color="k", lw=0.8, ls=(0, (4, 2)), zorder=2,
            label="Intersection line (map trace)")
    a0.scatter([0], [0], marker="*", s=160, color=MAIN, edgecolor="k", lw=0.5, zorder=6)
    a0.set_xlim(-3.6, 2.0)
    a0.set_ylim(-2.4, 2.6)
    a0.set_aspect("equal")
    offframe(a0, X[:, 0], X[:, 1])
    a0.set_xlabel("East (km)")
    a0.set_ylabel("North (km)")
    # (b) looking along the intersection line: both planes edge-on
    a1 = ax[1]
    right, up = PL.view_basis(L)
    Pe = PL.enu(X)
    for j in (0, 1):
        k = lab == j
        a1.scatter(Pe[k] @ right, Pe[k] @ up, s=14, color=PCOLS[j], edgecolor="k", lw=0.3, zorder=3)
        cc, nn = two[2][j]
        dvec = np.cross(PL.enu(nn), L)
        line = PL.enu(cc)[None, :] + np.array([-4, 4])[:, None] * dvec[None, :]
        a1.plot(line @ right, line @ up, color=PCOLS[j], lw=2.0, zorder=2)
    a1.scatter([0], [0], marker="*", s=180, color=MAIN, edgecolor="k", lw=0.5, zorder=5)
    a1.scatter([x0 @ right], [x0 @ up], marker="x", s=40, color="k", zorder=6)
    a1.set_xlim(-2.6, 2.6)
    a1.set_ylim(-1.6, 2.0)
    a1.set_aspect("equal")
    offframe(a1, Pe @ right, Pe @ up)
    tr, pl = PL.trend_plunge(L)
    a1.set_title(f"Both planes edge-on\nlooking along the intersection line ({tr:.0f}°, plunge {pl:.0f}°)", fontsize=8)
    a1.set_xlabel(f"Screen right (km), toward ~{np.degrees(np.arctan2(right[0], right[1])) % 360:.0f}°")
    a1.set_ylabel("Screen up (km), ~vertical")
    # (c) distances to both planes
    a2 = ax[2]
    for j in (0, 1):
        k = lab == j
        a2.scatter(aft.dist_to_A_km[k], aft.dist_to_B_km[k], s=12, color=PCOLS[j], edgecolor="k", lw=0.3, zorder=3)
    a2.axvline(0, color=PCOLS[0], lw=1.0)
    a2.axhline(0, color=PCOLS[1], lw=1.0)
    a2.set_xlim(-1.3, 1.3)
    a2.set_ylim(-1.3, 1.3)
    offframe(a2, aft.dist_to_A_km, aft.dist_to_B_km)
    a2.set_aspect("equal")
    a2.set_xlabel("Distance to plane A (km)")
    a2.set_ylabel("Distance to plane B (km)")
    # (d) poles
    a3 = ax[3]
    th = np.linspace(0, 2 * np.pi, 361)
    a3.plot(np.cos(th), np.sin(th), color="k", lw=0.8)
    for j in (0, 1):
        xy = np.array([_pole_xy(n) for n in boot[j]])
        a3.scatter(xy[:, 0], xy[:, 1], s=3, color=PCOLS[j], alpha=0.35, lw=0, zorder=2)
        a3.plot(*_pole_xy(two[2][j][1]), "o", color=PCOLS[j], mec="k", mew=0.6, ms=7, zorder=4)
    a3.plot(*_pole_xy(one[2][0][1]), "s", color="0.4", mec="k", mew=0.5, ms=6, zorder=4, label="One plane")
    for nm, sdr, mk in (("USGS Mww plane 1", G.USGS_MWW_1, "^"), ("USGS Mww plane 2", G.USGS_MWW_2, "v")):
        a3.plot(*_pole_xy(G.normal_of(*sdr[:2])), mk, color="white", mec="k", mew=1.0, ms=7, zorder=5, label=nm)
    a3.set_aspect("equal")
    a3.axis("off")
    a3.text(0, 1.04, "N", ha="center", va="bottom", fontsize=8)
    a3.set_title("Poles (lower hemisphere);\n200 resamples as dots", fontsize=8, pad=14)
    # (e) null test
    a4 = ax[4]
    a4.hist(null, bins=np.arange(0.3, 0.9, 0.01), color="0.6", edgecolor="0.3", lw=0.3)
    a4.axvline(res["null_rms_ratio_5_50_95"][0], color="0.2", lw=0.8, ls=(0, (3, 2)))
    a4.axvline(res["rms_ratio"], color=MAIN, lw=1.6)
    a4.axvline(0.5, color="k", lw=0.8, ls=(0, (1, 1.5)))
    a4.set_xlabel("RMS ratio, two planes / one")
    a4.set_ylabel("Synthetic single-plane clouds")
    a4.text(res["rms_ratio"] - 0.005, a4.get_ylim()[1] * 0.97, "observed", color=MAIN, fontsize=7, ha="right", va="top", rotation=90)
    h, l_ = a0.get_legend_handles_labels()
    h3, l3 = a3.get_legend_handles_labels()
    extra = [Line2D([], [], marker="*", ls="", ms=10, mfc=MAIN, mec="k", label="Mainshock hypocenter"),
             Line2D([], [], marker="x", ls="", ms=6, color="k", label="Intersection line, nearest the hypocenter")]
    fig.legend(h + extra + h3, l_ + [x.get_label() for x in extra] + l3, loc="lower center", bbox_to_anchor=(0.5, 0.95), ncol=3,
               fontsize=7.2).set_zorder(50)
    for a_, c_ in zip(ax, "abcde"):
        letter(a_, c_)
    return fig


def draw(run_dir=G.RUN_DIR, work=G.WORK, out_dir=None):
    """The three figures of a finished run; returns their paths."""
    out = Path(out_dir) if out_dir else Path(work)
    out.mkdir(parents=True, exist_ok=True)
    pos = G.positions(run_dir, work)
    mts = G.moment_tensors(pos)
    h = pos.attrs["hypocenter"]
    paths = []
    for fig, name in ((overview(pos, mts, coastline_km(h["lat"], h["lon"])), "manhattanbeach2026.png"),
                      (plane_view(pos), "manhattanbeach2026_plane2.png"),
                      (planes_view(pos), "manhattanbeach2026_planes.png")):
        fig.savefig(out / name, dpi=200, bbox_inches="tight")
        plt.close(fig)
        paths.append(out / name)
    return paths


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
