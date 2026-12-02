"""Plot the waveform-linked Ocotillo core, using the committed snapshot A results.

Run from anywhere with python examples/ocotillo2026/geometry.py. Use --pdf for
vector copies in addition to the PNGs used by the notebook and documentation.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, MultipleLocator
from obspy.imaging.beachball import aux_plane, beach

HERE = Path(__file__).resolve().parent
REF = {"Nov": "ci41580392", "Dec": "ci41584152"}
COL = {"Nov": "#E69F00", "Dec": "#0072B2"}
STAR = {"Nov": COL["Nov"], "Dec": "#D55E00"}
NE, NW, FREE = "#009E73", "#CC79A7", "0.15"
DASH, DOT = (0, (5, 2.5)), (0, (1, 1.6))
MAP_X, MAP_Y = (-.24, .30), (-.22, .43)
SEC_X, SEC_Y = (-.25, .45), (-.39, .43)
ALONG = "Distance toward 40° (km)"
ACROSS = "Distance toward 130° (km)"
DEPTH = "Depth relative to Dec 1 (km)"
AZIMUTH = 40
COORDS = ["east", "north", "down"]
CUTOFF = pd.Timestamp("2026-11-26", tz="UTC")
CASES = {"dt.cc": "P + S", "P_only": "P only", "within_30km": "P + S ≤30 km", "P_within_30km": "P only ≤30 km"}


def unit(azimuth):
    r = np.radians(azimuth)
    return np.array([np.sin(r), np.cos(r)])


def enu(lon, lat, depth, origin):
    lon0, lat0, depth0 = origin
    return np.column_stack(((np.asarray(lon) - lon0) * 111.195 * np.cos(np.radians(lat0)),
                            (np.asarray(lat) - lat0) * 111.195, np.asarray(depth) - depth0))


def strike_dip(points):
    """Free orthogonal plane through the centroid, with depth positive down."""
    centered = points - points.mean(axis=0)
    _, singular, vectors = np.linalg.svd(centered, full_matrices=False)
    n = vectors[-1] if vectors[-1, 2] <= 0 else -vectors[-1]
    strike = (np.degrees(np.arctan2(n[0], n[1])) - 90) % 360
    return {"strike": float(strike), "axial_strike": float(strike % 180),
            "dip": float(np.degrees(np.arccos(np.clip(-n[2], 0, 1)))),
            "orthogonal_rms_m": float(1000 * singular[-1] / np.sqrt(len(points)))}


def plane_offset(points, strike, dip):
    """Signed perpendicular distances to a plane through the December reference."""
    r = np.radians(dip)
    return points[:, :2] @ unit(strike + 90) * np.sin(r) - points[:, 2] * np.cos(r)


def load_core():
    cat = pd.read_csv(HERE / "ocotillo2026_relocated.csv").set_index("event")
    cat["origin"] = pd.to_datetime(cat.time, utc=True, format="mixed")
    good = cat.dtcc_depth_km.notna() & (cat.dtcc_p_observations + cat.dtcc_s_observations > 0) & (cat.origin >= CUTOFF)
    core = cat.loc[good].sort_values("origin").copy()
    t_nov, t_dec = core.loc[list(REF.values()), "origin"]
    core["burst"] = np.where(core.origin < t_dec, "Nov", "Dec")
    core["role"] = np.select([core.index.isin(REF.values()), core.origin < t_nov],
                             ["reference", "precursor"], default="aftershock")
    lon, lat, dep = ("dtcc_" + key for key in ("longitude", "latitude", "depth_km"))
    origin = core.loc[REF["Dec"], [lon, lat, dep]].to_numpy(float)
    core[COORDS] = enu(core[lon], core[lat], core[dep], origin)
    core["toward_40"] = core[["east", "north"]].to_numpy() @ unit(AZIMUTH)
    core["toward_130"] = core[["east", "north"]].to_numpy() @ unit(AZIMUTH + 90)
    core["up"] = -core["down"]
    return core, origin


def get_mechanisms(core):
    solutions = pd.read_csv(HERE / "skhash_mechanisms.csv").drop_duplicates("event").set_index("event")
    single = solutions.mult_solution_flag.eq(False)
    well = solutions.loc[solutions.quality.isin(["A", "B"]) & single].join(
        core[["burst", "role", "origin", "east", "north", "toward_40", "up"]], how="inner").sort_values("origin")
    labels = {}
    for name, group in well.groupby("burst", sort=False):
        follow = 1
        for event, row in group.iterrows():
            if row.role == "precursor":
                labels[event] = name[0] + "P"
            elif row.role == "reference":
                labels[event] = name[0] + "0"
            else:
                labels[event] = name[0] + str(follow)
                follow += 1
    well["label"] = pd.Series(labels)
    return well


def summarize(core, well):
    a, b = [core[(core.burst == name) & (core.role == "aftershock")] for name in REF]
    nv, dc = [x[COORDS].to_numpy() for x in (a, b)]
    delta = dc.mean(axis=0) - nv.mean(axis=0)
    controls = pd.read_csv(HERE / "core_control_positions.csv")
    replicates = pd.read_csv(HERE / "core_centroid_replicas.csv")
    ranges = np.percentile(replicates.to_numpy(), [2.5, 97.5], axis=0).T
    anatomy = json.loads((HERE / "anatomy.json").read_text())
    case_delta = {"dt.cc": delta.tolist()}
    for case, group in controls.groupby("solution"):
        g = group.set_index("event")
        r = g.loc[REF["Dec"], ["longitude", "latitude", "depth_km"]].to_numpy(float)
        xyz = pd.DataFrame(enu(g.longitude, g.latitude, g.depth_km, r), index=g.index)
        case_delta[case] = (xyz.loc[b.index].mean() - xyz.loc[a.index].mean()).tolist()
    cm = {"November": strike_dip(nv), "December": strike_dip(dc), "Pooled": strike_dip(np.vstack([nv, dc]))}
    mechanism_nodal = {}
    for name, event in REF.items():
        s, d, rake = well.loc[event, ["strike", "dip", "rake"]].to_numpy(float)
        primary, aux = (s, d, rake), tuple(map(float, aux_plane(s, d, rake)))
        near = min((primary, aux), key=lambda x: abs((x[0] - AZIMUTH + 90) % 180 - 90))
        mechanism_nodal[name] = {"near_NE": list(near), "other": list(aux if near == primary else primary)}
    planes = {name: [float(np.median(abs(plane_offset(dc, *val[:2]))) * 1000) for val in (info["near_NE"], info["other"])]
              for name, info in mechanism_nodal.items() if name == "Dec"}
    return {"waveform_linked_core_events": len(core), "aftershocks": {"November": len(a), "December": len(b)},
            "well_constrained_mechanisms": {"total": len(well), **{k: int(v) for k, v in well.burst.value_counts().items()}},
            "aftershock_centroids_ENZ_km": {"November": nv.mean(axis=0).tolist(), "December": dc.mean(axis=0).tolist()},
            "centroid_separation_km": float(np.linalg.norm(delta)),
            "centroid_horizontal_separation_km": float(np.linalg.norm(delta[:2])),
            "centroid_bearing_deg": float(np.degrees(np.arctan2(delta[0], delta[1])) % 360),
            "centroids_Dec_minus_Nov_ENZ_km": case_delta, "centroid_gap_95pct_ENZ_km": ranges.tolist(),
            "anchor_depth_differences_km": {"dt.cc": anatomy["geometry"]["dtcc"]["east_north_down_km"][2],
                                          **{key: val["east_north_down_km"][2] for key, val in anatomy["anchor_pair_controls"].items()}},
            "anchor_depth_difference_95pct_km": anatomy["anchor_pair_bootstrap"]["dtcc"]["east_north_down_95pct_km"][2],
            "free_geometry": cm, "preferred_SKHASH_nodal_planes": mechanism_nodal,
            "December_median_distances_to_SKHASH_NE_and_other_m": planes["Dec"]}


def style():
    """Use the Helvetica, editable PDF text and frames of the preceding studies."""
    for font in (Path.home() / ".local/share/fonts/helvetica-family").glob("*.otf"):
        font_manager.fontManager.addfont(str(font))
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica", "Liberation Sans", "DejaVu Sans"],
        "font.size": 9, "axes.titlesize": 8.5, "axes.unicode_minus": False,
        "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
        "axes.linewidth": .8, "xtick.direction": "out", "ytick.direction": "out",
        "legend.framealpha": 1, "legend.facecolor": "white", "legend.edgecolor": ".6",
        "legend.fontsize": 7.2,
    })


def panel_letters(fig, axes):
    """Align panel letters with the left frame and the title baseline."""
    fig.canvas.draw()
    to_figure = fig.transFigure.inverted()
    for letter, ax in zip("abcdef", axes):
        left, top = to_figure.transform((ax.bbox.x0, ax.bbox.y1 + 6 * fig.dpi / 72))
        fig.text(left, top, f"({letter})", va="baseline", fontsize=10, fontweight="bold")


def axis_core(ax, xlim, ylim, xlabel, ylabel):
    ax.set(xlim=xlim, ylim=ylim, xlabel=xlabel, ylabel=ylabel, aspect="equal")
    ax.xaxis.set_major_locator(MultipleLocator(.2))
    ax.yaxis.set_major_locator(MultipleLocator(.2))
    ax.axvline(0, lw=.45, color=".8", zorder=0)
    ax.axhline(0, lw=.45, color=".8", zorder=0)


def map_frame(ax, xlim=MAP_X, ylim=MAP_Y, scale_end=None):
    axis_core(ax, xlim, ylim, "East (km)", "North (km)")
    right, bottom = scale_end or (xlim[1] - .04, ylim[0] + .045)
    ax.plot([right - .2, right], [bottom, bottom], c="k", lw=1.35, solid_capstyle="butt")
    ax.text(right - .1, bottom + .013, "0.2 km", ha="center", va="bottom", fontsize=7)


def section_ends(ax, ends):
    for x, align, label in zip((.035, .965), ("left", "right"), ends):
        ax.text(x, .966, label, transform=ax.transAxes, ha=align, va="top",
                fontsize=8, fontweight="bold", zorder=24)


def size(magnitude):
    return 9 + 7 * np.clip(np.asarray(magnitude, float) - 1, 0, None) ** 2


def symbols(ax, data, x, y, muted=None):
    for name, group in data.groupby("burst", sort=False):
        after = group[group.role == "aftershock"].sort_values("magnitude", ascending=False)
        active = name != muted
        ax.scatter(after[x], after[y], s=size(after.magnitude), facecolor=COL[name] if active else "none",
                   edgecolor="k" if active else ".66", linewidth=.4 if active else .55,
                   zorder=6 if active else 2)
        pre = group[group.role == "precursor"]
        if active and len(pre):
            ax.scatter(pre[x], pre[y], marker="D", s=size(pre.magnitude)+4, color=COL["Nov"],
                       edgecolor="k", lw=.4, zorder=7)
        ref = group[group.role == "reference"]
        ax.scatter(ref[x], ref[y], s=135, marker="*", facecolor=STAR[name] if active else "none",
                   edgecolor="k" if active else ".55", lw=.55, zorder=8 if active else 3)


def symbol(label, marker, face="none", edge="k", ms=5):
    return Line2D([], [], label=label, marker=marker, ls="", ms=ms, mfc=face, mec=edge, mew=.55)


def burst_legend():
    return [symbol("November aftershocks", "o", COL["Nov"]), symbol("December aftershocks", "o", COL["Dec"]),
            symbol("Nov 26 ML 3.61", "*", STAR["Nov"], ms=10), symbol("Dec 1 ML 3.64", "*", STAR["Dec"], ms=10),
            symbol("November precursor", "D", COL["Nov"])]


def centroid(ax, group, x, y, color):
    center = group[[x, y]].mean().to_numpy()
    ax.scatter(*center, marker="P", s=39, facecolor="white", edgecolor=color, lw=1, zorder=10)
    return center


def centroid_connection(ax, centers):
    ax.annotate("", xy=centers[1], xytext=centers[0],
                arrowprops=dict(arrowstyle="->", color=".35", lw=.7, shrinkA=4.5, shrinkB=4.5),
                zorder=9)


def depth_difference(ax, report):
    for key, field, marker, color, dy, interval, label in [
        ("centroids_Dec_minus_Nov_ENZ_km", 2, "P", NE, -.12, report["centroid_gap_95pct_ENZ_km"][2], "Aftershock centroids"),
        ("anchor_depth_differences_km", None, "D", FREE, .12, report["anchor_depth_difference_95pct_km"], "ML 3.6 hypocenters"),
    ]:
        vals = report[key]
        x = [vals[case][field] if field is not None else vals[case] for case in CASES]
        y = np.arange(len(CASES)) + dy
        ax.scatter(x, y, s=33, marker=marker, color=color, edgecolor="k", linewidth=.35, label=label, zorder=3)
        ax.hlines(dy, *interval, color=color, linewidth=.8)
        ax.vlines(interval, dy-.065, dy+.065, color=color, linewidth=.8)
    ax.axvline(0, color=".65", lw=.6)
    ax.set(xlim=(-.36, .36), ylim=(4.66, -.55), xlabel="Depth difference (km)",
           yticks=np.arange(len(CASES)), yticklabels=list(CASES.values()))
    ax.xaxis.set_major_locator(MultipleLocator(.2))
    ax.tick_params(axis="y", labelsize=8)
    ax.legend(loc="lower left", borderpad=.45, handletextpad=.35, labelspacing=.25)
    ax.set_title("December minus November", loc="right")


def core_figure(core, report):
    fig, ax = plt.subplots(2, 3, figsize=(9.55, 7.0))
    fig.subplots_adjust(left=.084, right=.984, bottom=.072, top=.872, wspace=.36, hspace=.35)
    labels = (("east", "north", "Map"),
              ("toward_40", "down", "Along strike, looking NW"),
              ("toward_130", "down", "Across strike, looking NE"))
    groups = [core[(core.burst == name) & (core.role == "aftershock")] for name in REF]
    for i, (a, (x, y, heading)) in enumerate(zip(ax[0], labels)):
        if i == 0:
            map_frame(a)
        else:
            limits, xlabel, ends = (SEC_X, ALONG, ("SW", "NE")) if i == 1 else ((-.31, .31), ACROSS, ("NW", "SE"))
            axis_core(a, limits, SEC_Y[::-1], xlabel, DEPTH)
            section_ends(a, ends)
        a.set_title(heading, loc="right")
        symbols(a, core, x, y)
        centers = [centroid(a, g, x, y, COL[name]) for name, g in zip(REF, groups)]
        centroid_connection(a, centers)
    for a, name, full_name, group, other in zip(ax[1], REF, ["November", "December"], groups, ["Dec", "Nov"]):
        axis_core(a, SEC_X, SEC_Y[::-1], ALONG, DEPTH)
        section_ends(a, ("SW", "NE"))
        a.set_title(f"{full_name} ({len(group)} aftershocks)", loc="right")
        symbols(a, core, "toward_40", "down", muted=other)
        centroid(a, group, "toward_40", "down", COL[name])
    depth_difference(ax[1, 2], report)
    handles = burst_legend() + [symbol("Aftershock centroid", "P", "white", ".3"),
                               symbol("Other burst in (d, e)", "o", edge=".66")]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(.52, .987), ncol=4,
               columnspacing=1.35, handletextpad=.45, borderpad=.5)
    panel_letters(fig, ax.flat)
    return fig


def draw_strike(ax, xyz, strike, half, color, ls, label):
    ends = xyz[:2] + np.array([-half, half])[:, None] * unit(strike)
    ax.plot(*ends.T, c=color, ls=ls, lw=1.25, label=label, zorder=3)


def plane_figure(core, origin, report):
    f, axes = plt.subplots(1, 3, figsize=(10.6, 3.5), gridspec_kw={"width_ratios": [1, 1.20, 1.22]})
    f.subplots_adjust(left=.072, right=.985, bottom=.183, top=.877, wspace=.57)
    aft = core[(core.burst == "Dec") & (core.role == "aftershock")]
    xyz = aft[COORDS].to_numpy()
    a = axes[0]
    a.set_title("December hypocenters", loc="right")
    map_frame(a, (-.26, .32), (-.24, .46), scale_end=(.27, .413))
    for strike, color, ls, label in [(130, NW, DASH, "130°/89° SCSN"), (40, NE, "-", "40°/89° SCSN")]:
        draw_strike(a, np.zeros(3), strike, .32, color, ls, label)
    fit = report["free_geometry"]["December"]
    draw_strike(a, xyz.mean(axis=0), fit["strike"], .30, FREE, DOT, f"{fit['axial_strike']:.0f}°/{fit['dip']:.0f}° free fit")
    symbols(a, core[core.burst == "Dec"], "east", "north")
    a.legend(loc="upper left", borderpad=.35, labelspacing=.22)

    a = axes[1]
    a.set_title("Aftershock offsets from the two planes", loc="right")
    distances = [1000 * abs(plane_offset(xyz, strike, 89)) for strike in (40, 130)]
    y = np.arange(len(aft))
    a.hlines(y, np.minimum(*distances), np.maximum(*distances), color=".70", lw=.7)
    for dx, color, marker, name, line in zip(distances, (NE, NW), ("o", "s"), ("40°", "130°"), ("-", DASH)):
        med = np.median(dx)
        a.scatter(dx, y, c=color, edgecolor="k", linewidth=.35, marker=marker, s=20,
                  label=f"{name} (median {med:.0f} m)", zorder=4)
        a.axvline(med, color=color, lw=.85, ls=line, zorder=0)
    hours = (aft.origin - core.loc[REF["Dec"], "origin"]).dt.total_seconds().to_numpy() / 3600
    a.set(xlabel="Perpendicular distance (m)", yticks=y,
          yticklabels=[f"{h*60:.0f} min" if h < 1 else f"{h:.1f} h" for h in hours],
          ylim=(len(y)+1.60, -.60), xlim=(0, max(distances[1])+35), ylabel="Time after Dec 1 event")
    a.legend(loc="lower right", borderpad=.45, labelspacing=.25)

    a = axes[2]
    a.set_title("Updip projection and mapped trace", loc="right")
    map_frame(a, (-.57, .31), (-.23, .72), scale_end=(.26, .615))
    q = json.loads((HERE / "coyote_mountain_qfaults.geojson").read_text())
    for i, feature in enumerate(q["features"]):
        coords = np.asarray(feature["geometry"]["coordinates"], float)
        path = enu(coords[:, 0], coords[:, 1], np.zeros(len(coords)), origin)
        a.plot(path[:, 0], path[:, 1], color=".2", lw=1.15, zorder=3,
               label="Mapped Elsinore trace" if i == 0 else None)
    # Project the aftershock centroid up each plane, spanning the central 90% along strike.
    cp = xyz.mean(axis=0)
    for strike, color, ls in [(130, NW, DASH), (40, NE, "-")]:
        absolute_depth = origin[2] + cp[2]
        v = cp[:2] - absolute_depth / np.tan(np.radians(89)) * unit(strike + 90)
        reach = np.percentile((xyz[:, :2] - cp[:2]) @ unit(strike), [5, 95])
        projections = v + reach[:, None] * unit(strike)
        a.plot(*projections.T, lw=1.5, c=color, ls=ls, label=f"{strike}° projected", zorder=5)
    a.scatter([0], [0], marker="*", s=87, c=STAR["Dec"], edgecolor="k", lw=.55,
              label="Above Dec 1 hypocenter", zorder=7)
    a.legend(loc="upper left", borderpad=.35, labelspacing=.23)
    panel_letters(f, axes)
    return f


def section_view(sdr, right_az):
    """Rotate the double couple into the far hemisphere, as in Redwood Valley."""
    s, d, r = np.radians(sdr)
    normal = np.array([-np.sin(d) * np.sin(s), np.sin(d) * np.cos(s), -np.cos(d)])
    slip = np.array([np.cos(r) * np.cos(s) + np.cos(d) * np.sin(r) * np.sin(s),
                     np.cos(r) * np.sin(s) - np.cos(d) * np.sin(r) * np.cos(s), -np.sin(d) * np.sin(r)])
    moment = np.outer(slip, normal) + np.outer(normal, slip)
    a = np.radians(right_az)
    right, up = np.array([np.cos(a), np.sin(a), 0.]), np.array([0., 0., -1.])
    rotation = np.vstack([up, right, np.cross(up, right)])
    m = rotation @ moment @ rotation.T
    # Convert the rotated north/east/down basis to the convention used by ObsPy.
    return [m[2, 2], m[0, 0], m[1, 1], m[0, 2], -m[1, 2], -m[0, 1]]


def add_beachballs(ax, rows, x, y, margins, heights, facecolor, section=False):
    """Follow the Manhattan Beach map and section leaders to the relocated points."""
    rows = rows.sort_values(x)
    mid = len(rows) // 2
    for side, group in zip(margins, [rows.iloc[:mid], rows.iloc[mid:]]):
        for (_, row), by in zip(group.sort_values(y).iterrows(), np.linspace(*heights, len(group))):
            sdr = (row.strike, row.dip, row.rake)
            focal = section_view(sdr, AZIMUTH) if section else sdr
            w = .098 if row.role == "reference" else .074
            ax.plot([row[x], side], [row[y], by], c=".45", lw=.48, zorder=4)
            ax.add_collection(beach(focal, xy=(side, by), width=w, facecolor=facecolor,
                                    edgecolor="k", linewidth=.55, zorder=20))
            ax.text(side, by-w/2-.006, f"{row.label}  M {row.magnitude:.2f}", ha="center", va="top",
                    fontsize=6.5, bbox=dict(fc="white", ec="none", pad=.25), zorder=21)


def mechanism_figure(core, well):
    f, ax = plt.subplots(2, 2, figsize=(7.65, 7.6))
    f.subplots_adjust(left=.105, right=.976, bottom=.075, top=.877, wspace=.30, hspace=.32)
    for i, (name, full_name) in enumerate(zip(REF, ("November", "December"))):
        group = core[core.burst == name]
        rows = well[well.burst == name]
        map_ax, sec_ax = ax[:, i]
        map_frame(map_ax, (-.324, .40), (-.31, .46), scale_end=(.10, -.266))
        map_ax.set_title(f"{full_name} map ({len(rows)} mechanisms)", loc="right")
        symbols(map_ax, group, "east", "north")
        add_beachballs(map_ax, rows, "east", "north", (-.24, .31), (-.17, .37), COL[name])
        axis_core(sec_ax, (-.41, .61), (-.43, .41), ALONG, DEPTH)
        sec_ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{-value:.1f}" if value else "0.0"))
        section_ends(sec_ax, ("SW", "NE"))
        sec_ax.set_title(f"{full_name} section, looking NW", loc="right")
        symbols(sec_ax, group, "toward_40", "up")
        add_beachballs(sec_ax, rows, "toward_40", "up", (-.31, .50), (-.34, .30), COL[name], section=True)
    f.legend(handles=burst_legend(), loc="upper center", bbox_to_anchor=(.53, .987),
             ncol=3, columnspacing=1.2, handletextpad=.45, borderpad=.5)
    panel_letters(f, ax.flat)
    return f


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="Write vector PDF copies")
    args = parser.parse_args()
    style()
    core, origin = load_core()
    well = get_mechanisms(core)
    result = summarize(core, well)
    (HERE / "geometry_summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    fields = ["label", "burst", "role", "origin", "magnitude", "quality", "strike", "dip", "rake", "num_p_pol", "azimuthal_gap"]
    well[fields].to_csv(HERE / "core_mechanisms.csv")
    for name, figure in [
        ("core_geometry", core_figure(core, result)),
        ("plane_evidence", plane_figure(core, origin, result)),
        ("core_mechanisms", mechanism_figure(core, well)),
    ]:
        figure.savefig(HERE / "figures" / f"{name}.png", dpi=220, bbox_inches="tight")
        if args.pdf:
            figure.savefig(HERE / "figures" / f"{name}.pdf", bbox_inches="tight")
        plt.close(figure)
    return result


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
