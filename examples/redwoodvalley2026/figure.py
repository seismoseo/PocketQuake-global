"""The figures of the Redwood Valley 2026 example.

    python examples/redwoodvalley2026/figure.py [--run-dir DIR] [--work DIR] [--out-dir DIR]

redwoodvalley2026_map_section.png
  (a) map (decimal degrees): the relocated events (blue within 0.5 km of the guideline plane, USGS Mwb), the USGS
      Quaternary fault traces (orange: Maacama fault zone), the guideline plane through the relocated hypocenter
      as depth contours (0, 5, 10 km), where the USGS Mww and Mwr NNW planes reach the surface, the section line, and
      the reliable mechanisms (SKHASH quality A or B, one solution) as lower-hemisphere beachballs coloured by class,
      with the mainshock's USGS Mww;
  (b) the true-scale section across the guideline plane's strike through the hypocenter (events within 3 km along
      strike): the mainshock's NNW planes (USGS Mwb, Mwr, Mww; NCSN's first motions) through the hypocenter, where
      the mapped Maacama traces cross the section, and the mechanisms seen from the side (the hemisphere behind the
      section; screen right = the dip direction).
redwoodvalley2026_fault_plane.png
  the near-fault events on the guideline plane, seen from the hanging wall: (a) all, coloured by time; (b) the first
  week, with its kernel density and the crack radius of the USGS Mww moment at 3 and 10 MPa.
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
from matplotlib.colors import LogNorm                  # noqa: E402
from matplotlib.lines import Line2D                    # noqa: E402
from matplotlib.patches import Circle                  # noqa: E402

NEAR, HALF_SECTION = 0.5, 3.0
CLS = {"like the mainshock": "#0072B2", "other strike-slip or oblique": "#E69F00", "normal": "#009E73", "reverse": "#CC79A7"}
PLS = {"USGS Mwb": ("#D55E00", "-", 1.6), "USGS Mwr": ("k", (0, (5, 1.5, 1, 1.5)), 0.9),
       "USGS Mww": ("k", (0, (1, 1.2)), 1.0), "NCSN first motions": ("0.35", (0, (4, 2)), 0.9)}
FORE, MAIN = "#E69F00", "#D55E00"


def style():
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Helvetica", "Arial", "Nimbus Sans", "DejaVu Sans"],
                         "font.size": 9, "axes.linewidth": 0.8, "pdf.fonttype": 42, "legend.framealpha": 1.0,
                         "legend.edgecolor": "0.6", "axes.unicode_minus": False})


def letter(ax, c):
    ax.text(0.0, 1.02, f"({c})", transform=ax.transAxes, ha="left", va="bottom", fontsize=10, fontweight="bold")


def mechanisms(run_dir, work, pos):
    """The reliable aftershock mechanisms (quality A or B, one solution) with their class and position."""
    from pqglobal.waveforms import event_id
    cat = pd.read_csv(Path(work) / "event_catalog.csv")
    fm = pd.read_csv(G.run_path(run_dir, "3.FocalMech/*/mechanisms.csv"), dtype={"event_id": str}).drop_duplicates("event_id")
    fm["event"] = fm.event_id.map(dict(zip([event_id(t) for t in cat.time], cat.source_id)))
    fm = fm[fm.quality.isin(["A", "B"]) & ~fm.mult_solution_flag.astype(bool) & (fm.event != G.MAINSHOCK)]
    fm = fm.merge(pos, on="event")
    def cls(r):
        if G.kagan((r.strike, r.dip, r.rake), G.USGS_MWW) <= 30:
            return "like the mainshock"
        s = G.style((r.strike, r.dip, r.rake))
        return s if s in ("normal", "reverse") else "other strike-slip or oblique"
    fm["cls"] = fm.apply(cls, axis=1)
    return fm


def map_section(run_dir=G.RUN_DIR, work=G.WORK, out_dir=None):
    from obspy.imaging.beachball import beach
    style()
    pos = G.positions(run_dir, work)
    h = pos.attrs["hypocenter"]
    mech = mechanisms(run_dir, work, pos)
    sdr = G.PLANES["USGS Mwb"]
    dipdir = (sdr[0] + 90) % 360
    kx = 111.195 * np.cos(np.radians(h["lat"]))
    ll = lambda e, n: (h["lon"] + np.asarray(e) / kx, h["lat"] + np.asarray(n) / 111.195)
    near = pos.Mwb_off.abs() <= NEAR
    fig = plt.figure(figsize=(7.4, 9.6))
    ax = fig.add_axes([0.10, 0.47, 0.86, 0.45])
    for is_maa, xy in G.qfaults():
        ax.plot(xy[:, 0], xy[:, 1], color="#D55E00" if is_maa else "0.45", lw=1.2 if is_maa else 0.7, zorder=1)
    ax.scatter(pos.lon[~near], pos.lat[~near], s=4, color="0.72", lw=0, zorder=2)
    ax.scatter(pos.lon[near], pos.lat[near], s=6, color="#56B4E9", lw=0, zorder=2)
    st, dd, _ = G.plane_basis(*sdr[:2])
    t = np.linspace(-7, 7, 2)
    for z, lw in ((0.0, 1.6), (5.0, 0.9), (10.0, 0.9)):        # depth contours of the guideline plane
        off = (z - h["depth_km"]) / np.tan(np.radians(sdr[1]))
        p0 = off * np.array([np.sin(np.radians(dipdir)), np.cos(np.radians(dipdir))])
        e, n = p0[0] + t * st[0], p0[1] + t * st[1]
        ax.plot(*ll(e, n), color=MAIN, lw=lw, ls="-" if z == 0 else (0, (3, 2)), zorder=3)
        ax.text(*ll(e[1], n[1]), f"{z:.0f} km", color=MAIN, fontsize=7, ha="center", va="center", zorder=5,
                bbox=dict(fc="w", ec="none", pad=0.6))
    for name in ("USGS Mwr", "USGS Mww"):                     # where the steeper planes reach the surface
        s2 = G.PLANES[name]
        dd2 = np.radians(s2[0] + 90)
        off = -h["depth_km"] / np.tan(np.radians(s2[1]))
        p0 = off * np.array([np.sin(dd2), np.cos(dd2)])
        st2 = np.array([np.sin(np.radians(s2[0])), np.cos(np.radians(s2[0]))])
        col, ls, lw = PLS[name]
        ax.plot(*ll(p0[0] + t * st2[0], p0[1] + t * st2[1]), color=col, ls=ls, lw=lw, zorder=3)
    a = np.array([np.sin(np.radians(dipdir)), np.cos(np.radians(dipdir))])
    ax.plot(*ll([-9 * a[0], 7 * a[0]], [-9 * a[1], 7 * a[1]]), color="k", lw=0.6, zorder=3)
    ax.text(*ll(-9 * a[0], -9 * a[1]), "A ", ha="right", va="center", fontsize=8)
    ax.text(*ll(7 * a[0], 7 * a[1]), " A′", ha="left", va="center", fontsize=8)
    w = 0.42                                                  # beachball diameter, km
    for r in mech.itertuples():
        ax.add_collection(beach((r.strike, r.dip, r.rake), xy=(r.lon, r.lat), width=(w / kx, w / 111.195),
                                facecolor=CLS[r.cls], edgecolor="k", linewidth=0.4, zorder=6))
    ax.add_collection(beach(G.USGS_MWW, xy=(h["lon"], h["lat"]), width=(1.0 / kx, 1.0 / 111.195), facecolor="0.1",
                            edgecolor="k", linewidth=0.6, zorder=7))
    ax.set_xlim(-123.33, -123.14)
    ax.set_ylim(39.27, 39.44)
    ax.set_aspect(1 / np.cos(np.radians(h["lat"])))
    ax.set_xlabel("Longitude (°)")
    ax.set_ylabel("Latitude (°)")
    ax.set_xticks([-123.30, -123.25, -123.20, -123.15])
    ax.xaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter("%.2f"))
    x0, y0 = -123.322, 39.278                                 # scale bar, 5 km
    ax.plot([x0, x0 + 5 / kx], [y0, y0], color="k", lw=1.5)
    ax.text(x0 + 2.5 / kx, y0 + 0.003, "5 km", ha="center", va="bottom", fontsize=7.5)
    letter(ax, "a")
    hd = [Line2D([], [], marker="o", ls="", ms=7, mfc=c, mec="k", label=f"{k} ({int((mech.cls == k).sum())})") for k, c in CLS.items()]
    hd += [Line2D([], [], marker="o", ls="", ms=10, mfc="0.1", mec="k", label="Mainshock: USGS Mww"),
           Line2D([], [], color=MAIN, lw=1.6, label="USGS Mwb plane at the surface (dashed: at 5, 10 km)"),
           Line2D([], [], color="k", ls=PLS["USGS Mwr"][1], lw=0.9, label="USGS Mwr plane at the surface"),
           Line2D([], [], color="k", ls=PLS["USGS Mww"][1], lw=1.0, label="USGS Mww plane at the surface"),
           Line2D([], [], color="#D55E00", lw=1.2, label="Maacama fault zone (USGS Qfaults)"),
           Line2D([], [], marker="o", ls="", ms=4, color="#56B4E9", label=f"Within {NEAR} km of the Mwb plane"),
           Line2D([], [], marker="o", ls="", ms=4, color="0.72", label="Farther")]
    ax.legend(handles=hd, loc="lower center", bbox_to_anchor=(0.5, 1.06), ncol=2, fontsize=7)
    # (b) section across strike
    bx = fig.add_axes([0.10, 0.06, 0.86, 0.32])
    X = pos[["east", "north", "down"]].values
    xs = X[:, :2] @ a
    al = X[:, :2] @ np.array([np.sin(np.radians(sdr[0])), np.cos(np.radians(sdr[0]))])
    z = h["depth_km"] + X[:, 2]
    sel = np.abs(al) <= HALF_SECTION
    k1, k2 = sel & ~near.values, sel & near.values
    bx.scatter(xs[k1], -z[k1], s=6, color="0.72", lw=0, zorder=2)
    bx.scatter(xs[k2], -z[k2], s=8, color="#56B4E9", lw=0, zorder=2)
    fo = sel & (pos.days < 0).values
    bx.scatter(xs[fo], -z[fo], s=18, marker="D", color=FORE, edgecolor="k", lw=0.4, zorder=4)
    xx = np.array([-10.0, 7.0])
    for name, s2 in list(G.PLANES.items()) + [("NCSN first motions", G.NCSN_FM)]:
        app = G.apparent_dip(s2, dipdir)
        col, ls, lw = PLS[name]
        bx.plot(xx, -(h["depth_km"] + xx * np.tan(np.radians(app))), color=col, ls=ls, lw=lw, zorder=3,
                label=f"{name} {s2[0]:.0f}/{s2[1]:.0f} (apparent dip {app:.0f}°)")
    for xc in G.trace_crossings(h, sdr[0], dipdir):          # where the mapped Maacama traces cross the section
        bx.plot(xc, 0.15, marker="v", ms=8, color="#D55E00", mec="k", mew=0.4, clip_on=False, zorder=5)
    m_in = mech[np.abs(mech[["east", "north"]].values @ np.array([np.sin(np.radians(sdr[0])), np.cos(np.radians(sdr[0]))])) <= HALF_SECTION]
    for r in m_in.itertuples():
        x_ = np.array([r.east, r.north]) @ a
        bx.add_collection(beach(G.section_view((r.strike, r.dip, r.rake), dipdir), xy=(x_, -(h["depth_km"] + r.down)),
                                width=0.42, facecolor=CLS[r.cls], edgecolor="k", linewidth=0.4, zorder=6))
    bx.add_collection(beach(G.section_view(G.USGS_MWW, dipdir), xy=(0, -h["depth_km"]), width=1.0, facecolor="0.1",
                            edgecolor="k", linewidth=0.6, zorder=7))
    bx.set_xlim(*xx)
    bx.set_ylim(-12, 0.5)
    bx.set_aspect("equal")
    bx.set_yticks(np.arange(-12, 1, 2))
    bx.set_yticklabels([f"{-v:.0f}" for v in np.arange(-12, 1, 2)])
    bx.set_xlabel(f"Distance toward {dipdir:.0f}° from the hypocenter (km); A to A′")
    bx.set_ylabel("Depth (km)")
    hs, ls_ = bx.get_legend_handles_labels()
    hs += [Line2D([], [], marker="v", ls="", ms=7, mfc="#D55E00", mec="k", mew=0.4),
           Line2D([], [], marker="D", ls="", ms=4.5, mfc=FORE, mec="k", mew=0.4)]
    ls_ += ["Where the mapped Maacama traces cross", "Foreshocks"]
    bx.legend(hs, ls_, loc="lower left", fontsize=6.8, title="Mainshock planes through the hypocenter", title_fontsize=6.8)
    bx.text(0.985, 0.975, f"Events within {HALF_SECTION:.0f} km along strike\nMechanisms seen from the side:\n"
            "the hemisphere behind the section", transform=bx.transAxes, ha="right", va="top", fontsize=7)
    letter(bx, "b")
    out = Path(out_dir or work) / "redwoodvalley2026_map_section.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return out


def fault_plane(run_dir=G.RUN_DIR, work=G.WORK, out_dir=None):
    from scipy.stats import gaussian_kde
    style()
    pos = G.positions(run_dir, work)
    near = pos[(pos.Mwb_off.abs() <= NEAR) & ~pos.ms]
    aft, fore = near[near.days > 0], near[near.days < 0]
    r3, r10 = G.crack_radius_km(G.M0_MWW, 3e6), G.crack_radius_km(G.M0_MWW, 10e6)
    fig, axs = plt.subplots(2, 1, figsize=(7.0, 8.8), gridspec_kw=dict(hspace=0.32))
    norm = LogNorm(0.01, 160)
    size = lambda m: 4 + 9 * np.clip(np.asarray(m, float) - 0.5, 0, None) ** 2
    for i, (ax, sub, title) in enumerate(zip(axs, (aft, aft[aft.days <= 7]),
                                             (f"All events within {NEAR} km of the USGS Mwb plane", "The first week, with its kernel density"))):
        if i == 1:
            kde = gaussian_kde(np.c_[sub.Mwb_along, sub.Mwb_downdip].T)
            gx, gy = np.meshgrid(np.linspace(-6, 6, 200), np.linspace(-5, 5, 170))
            zz = kde(np.c_[gx.ravel(), gy.ravel()].T).reshape(gx.shape)
            ax.contourf(gx, gy, zz / zz.max(), levels=[0.1, 0.3, 0.5, 0.7, 0.9, 1.0], cmap="Greys", alpha=0.55, zorder=0)
        sc = ax.scatter(sub.Mwb_along, sub.Mwb_downdip, s=size(sub.magnitude), c=sub.days.clip(0.01, 160), cmap="viridis",
                        norm=norm, edgecolor="k", lw=0.25, zorder=3)
        ax.scatter(fore.Mwb_along, fore.Mwb_downdip, s=size(fore.magnitude), color=FORE, edgecolor="k", lw=0.3, zorder=4)
        ax.scatter([0], [0], marker="*", s=260, color=MAIN, edgecolor="k", lw=0.6, zorder=6)
        for rr, ls, lab in ((r3, (0, (5, 3)), "3 MPa"), (r10, (0, (1, 1.5)), "10 MPa")):
            ax.add_patch(Circle((0, 0), rr, fill=False, ec="0.25", lw=0.9, ls=ls, zorder=2))
            ax.text(0.1, -rr - 0.05, lab, fontsize=7, color="0.25", ha="left", va="bottom")
        ax.set_xlim(-6, 6)
        ax.set_ylim(5, -5)
        ax.set_aspect("equal")
        ax.set_xlabel(f"Along strike, toward {G.PLANES['USGS Mwb'][0]:.0f}° (km)")
        ax.set_ylabel("Down dip (km)")
        ax.set_title(title, fontsize=9)
        letter(ax, "ab"[i])
    hd = [Line2D([], [], marker="*", ls="", ms=13, mfc=MAIN, mec="k", label="Mainshock (relocated hypocenter)"),
          Line2D([], [], marker="o", ls="", ms=6, mfc=FORE, mec="k", label="Foreshocks"),
          Line2D([], [], color="0.25", ls=(0, (5, 3)), label="Crack radius of the USGS Mww moment, 3 MPa"),
          Line2D([], [], color="0.25", ls=(0, (1, 1.5)), label="The same, 10 MPa")]
    axs[0].legend(handles=hd, loc="lower center", bbox_to_anchor=(0.5, 1.09), ncol=2, fontsize=7)
    cb = fig.colorbar(sc, ax=axs, fraction=0.03, pad=0.04)
    cb.set_label("Days after the mainshock")
    out = Path(out_dir or work) / "redwoodvalley2026_fault_plane.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return out


def draw(run_dir=G.RUN_DIR, work=G.WORK, out_dir=None):
    return [map_section(run_dir, work, out_dir), fault_plane(run_dir, work, out_dir)]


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
