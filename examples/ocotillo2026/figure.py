"""Draw the Ocotillo example map and sections from the downloadable catalog."""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from geometry import AZIMUTH, CUTOFF, COL, REF, STAR, enu, panel_letters, size, style

HERE = Path(__file__).resolve().parent
REFERENCE, NOVEMBER = REF["Dec"], REF["Nov"]


def draw_catalog():
    style()
    cat = pd.read_csv(HERE / "ocotillo2026_relocated.csv")
    time = pd.to_datetime(cat.time, format="mixed", utc=True)
    ref = cat.loc[cat.event == REFERENCE].iloc[0]
    dec = time.loc[cat.event == REFERENCE].iloc[0]
    color = np.select([time < CUTOFF, time > dec], ["#999999", COL["Dec"]], default=COL["Nov"])
    rel = cat.dtcc_depth_km.notna()
    linked = cat.dtcc_p_observations + cat.dtcc_s_observations > 0

    def position(prefix):
        return enu(cat[f"{prefix}_longitude"], cat[f"{prefix}_latitude"], cat[f"{prefix}_depth_km"],
                   (ref.comcat_longitude, ref.comcat_latitude, 0.)).T

    def section(xyz, azimuth):
        if azimuth is None:
            return xyz[:2]
        theta = np.radians(azimuth)
        return xyz[0] * np.sin(theta) + xyz[1] * np.cos(theta), xyz[2]

    magnitude_area = size(cat.magnitude)
    a, b = position("dtcc"), position("comcat")
    fig, axes = plt.subplots(1, 3, figsize=(9.2, 4.0),
                             gridspec_kw={"width_ratios": [1.2, 1, 1]})
    fig.subplots_adjust(left=.077, right=.983, bottom=.142, top=.825, wspace=.4)
    for ax, azimuth in zip(axes, (None, AZIMUTH, AZIMUTH + 90)):
        keep = rel if azimuth is None else linked
        ref_rows = np.ones(len(cat), dtype=bool) if azimuth is None else linked
        x, y = section(a, azimuth)
        bx, by = section(b, azimuth)
        ax.scatter(bx[ref_rows], by[ref_rows], s=magnitude_area[ref_rows], facecolors="none",
                   edgecolors="0.6", lw=.65, label="ComCat", zorder=2)
        for name, col in [("Earlier context", "#999999"), ("November to December", COL["Nov"]), ("December after", COL["Dec"])]:
            mask = keep & (color == col) & ~cat.event.isin([NOVEMBER, REFERENCE])
            ax.scatter(x[mask], y[mask], s=magnitude_area[mask], c=col, edgecolors="black", lw=.35, label=name, zorder=3)
        for event, name, col in [(NOVEMBER, "Nov 26 ML 3.61", STAR["Nov"]), (REFERENCE, "Dec 1 ML 3.64", STAR["Dec"])]:
            mask = keep & cat.event.eq(event)
            ax.scatter(x[mask], y[mask], s=140, marker="*", c=col, edgecolors="black", lw=.5, label=name, zorder=4)
        ax.set_aspect("equal")
        if azimuth is None:
            ax.set(xlabel="East (km)", ylabel="North (km)")
            ax.set_title("All catalog events", loc="right")
        else:
            ax.set(xlabel=f"Toward {azimuth}° (km)", ylabel="Depth (km)",
                   xlim=(-.85, .85), ylim=(13.1, 9.3))
            ax.set_title("Along strike" if azimuth == AZIMUTH else "Across strike", loc="right")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(.52, .993),
               ncol=3, columnspacing=1.3, handletextpad=.5)
    panel_letters(fig, axes)
    return fig


if __name__ == "__main__":
    draw_catalog().savefig(HERE / "figures/relocation.png", dpi=220, bbox_inches="tight")
