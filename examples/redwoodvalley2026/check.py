"""The numbers of the Redwood Valley 2026 example from a finished run, beside the reference run (reference.json).

    python examples/redwoodvalley2026/check.py [--run-dir DIR] [--work DIR] [--write-catalog]

Groups (this folder's README):
  picks_P, picks_S   PhaseNet+ against NCSN's analyst picks (ComCat 'manual', same event, station and phase)
  located            HYPOINVERSE, HypoDD dt.ct and dt.cc counts; dt.cc bootstrap 95 % half-widths (median)
  vs_ncsn, vs_ldeo   the dt.cc relocation against NCSN's catalog (ComCat) and LDEO's real-time DD relocation
                     (ldeo_ddrt_sequence.txt; its DD solutions only): median offset and centroid-removed median
                     differences
  mainshock          SKHASH's mechanism against USGS Mww (Kagan angle)
  mechanisms         reliable = SKHASH quality A or B with one solution; against NCSN's automatic first-motion
                     mechanisms (ncsn_mechanisms.csv, preferred solution fm1); faulting style; near or off the fault
  fault_plane        which of the mainshock's NNW nodal planes (USGS Mww, Mwr, Mwb) has the most first-30-day
                     aftershocks within 0.5 km (within +-5 km of the hypocenter along strike and down dip); the free
                     plane fit; the near-fault events of that plane, their extent and their density near the hypocenter
  catalogs           the same events (in our dt.cc relocation and LDEO's DD) in NCSN's catalog, LDEO's and ours, each
                     from its own mainshock: free plane fit of the first-30-day aftershocks, and how tightly they
                     follow USGS Mwb's plane through that hypocenter (count within 0.5 km, robust width)
  maacama            in the vertical section across that plane's strike through the hypocenter: where the mapped
                     Maacama traces (usgs_qfaults.geojson) cross it, where each mainshock plane reaches the surface
                     (km from the hypocenter, + = toward the dip direction), and the dip that would reach the traces
--write-catalog writes this run's redwoodvalley2026_relocated.csv (one row per ComCat event).
"""
from __future__ import annotations

import argparse
import glob
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE))
import pqglobal                                        # noqa: F401,E402  (sets the PocketQuake paths)
import geometry as G                                   # noqa: E402

NEAR = 0.5
CATALOG_COLUMNS = ["event", "time", "magnitude", "magnitude_type", "comcat_latitude", "comcat_longitude", "comcat_depth_km",
                   "hypoinverse_time", "hypoinverse_latitude", "hypoinverse_longitude", "hypoinverse_depth_km",
                   "hypoinverse_rms_s", "dtct_time", "dtct_latitude", "dtct_longitude", "dtct_depth_km", "dtct_err95_east_m",
                   "dtct_err95_north_m", "dtct_err95_depth_m", "dtcc_time", "dtcc_latitude", "dtcc_longitude", "dtcc_depth_km",
                   "dtcc_err95_east_m", "dtcc_err95_north_m", "dtcc_err95_depth_m"]


read_ddrt = G.read_ddrt                                  # LDEO's DD solutions only (METH = HINV dropped)


def picks(run_dir, work):
    from pqglobal.waveforms import event_id
    cat = pd.read_csv(Path(work) / "event_catalog.csv")
    cat["eid"] = [event_id(t) for t in cat.time]
    p = pd.concat([pd.read_csv(f, dtype={"Event_ID": str, "Station": str})
                   for f in glob.glob(str(Path(run_dir) / "picks" / "*_picks.csv"))])
    p = p.merge(cat[["eid", "source_id"]], left_on="Event_ID", right_on="eid")
    n = pd.read_csv(Path(work) / "network_picks.csv", dtype={"station": str, "location": str}, keep_default_na=False)
    n = n[n.evaluation_mode == "manual"]
    n = (n.assign(t=pd.to_datetime(n.time)).sort_values("t").groupby(["event_id", "network", "station", "phase"])
         .agg(t=("t", "first"), onset=("onset", "first")).reset_index())
    m = p.assign(t=pd.to_datetime(p.Time)).merge(n, left_on=["source_id", "Network", "Station", "Phase"],
                                                  right_on=["event_id", "network", "station", "phase"], suffixes=("", "_ncsn"))
    m["ad"] = (m.t - m.t_ncsn).dt.total_seconds().abs().round(3)
    out = {}
    for ph in ("P", "S"):
        x = m[m.Phase == ph]
        out[f"picks_{ph}"] = dict(pairs=int(len(x)), median_abs_s=round(float(x.ad.median()), 3),
                                  within_0p1=round(float((x.ad <= 0.1).mean()), 3),
                                  **{f"{o}_within_0p1": round(float((x[x.onset == o].ad <= 0.1).mean()), 3)
                                     for o in ("impulsive", "emergent") if (x.onset == o).any()})
    return out


def compared(A, B):
    rel = (A - A.mean(0)) - (B - B.mean(0))
    return dict(events=int(len(A)), median_offset_east_north_down_km=[round(float(v), 3) for v in np.median(A - B, 0)],
                centroid_removed_median_horizontal_m=int(round(float(np.median(np.hypot(rel[:, 0], rel[:, 1]))) * 1e3)),
                centroid_removed_median_vertical_m=int(round(float(np.median(np.abs(rel[:, 2]))) * 1e3)))


def compute(run_dir=G.RUN_DIR, work=G.WORK):
    from pipeline.core import sumio
    run, work = Path(run_dir), Path(work)
    cat = pd.read_csv(work / "event_catalog.csv")
    res = picks(run, work)
    s = sumio.read_sum(str(G.run_path(run, "1.HypoInv/*/*.sum")))
    ct, cc = G.reloc(run, cat, "01.dt.ct"), G.reloc(run, cat, "02.dt.cc")
    b = pd.read_csv(G.run_path(run, "2.HypoDD/02.dt.cc/bootstrap_errors.csv"), comment="#")
    res["located"] = dict(events=int(len(cat)), hypoinverse=int(len(s)), hypodd_dtct=int(len(ct)), hypodd_dtcc=int(len(cc)),
                          hypoinverse_median_rms_s=round(float(s.rms.median()), 3),
                          dtcc_err95_median_m=[int(round(float(b[k].median()))) for k in ("ex95", "ey95", "ez95")])
    c = cat.set_index("source_id")
    lat0, lon0 = float(c.loc[G.MAINSHOCK, "latitude"]), float(c.loc[G.MAINSHOCK, "longitude"])
    A = G.enu(cc.lat, cc.lon, cc.depth, lat0, lon0)
    res["vs_ncsn"] = compared(A, G.enu(c.loc[cc.event, "latitude"], c.loc[cc.event, "longitude"], c.loc[cc.event, "depth"], lat0, lon0))
    rt = read_ddrt()
    k = cc.event.isin(rt.index).values
    res["vs_ldeo"] = compared(A[k], G.enu(rt.loc[cc.event[k], "lat"], rt.loc[cc.event[k], "lon"], rt.loc[cc.event[k], "depth"], lat0, lon0))
    # mechanisms
    fm = pd.read_csv(G.run_path(run, "3.FocalMech/*/mechanisms.csv"), dtype={"event_id": str})
    from pqglobal.waveforms import event_id
    eid2src = dict(zip([event_id(t) for t in cat.time], cat.source_id))
    fm = fm.drop_duplicates("event_id").copy()
    fm["event"] = fm.event_id.map(eid2src)
    ms = fm[fm.event == G.MAINSHOCK].iloc[0]
    res["mainshock"] = dict(skhash=[float(ms.strike), float(ms.dip), float(ms.rake)], quality=ms.quality,
                            polarities=int(ms.num_p_pol), kagan_to_usgs_mww_deg=round(G.kagan((ms.strike, ms.dip, ms.rake), G.USGS_MWW), 1))
    pos = G.positions(run, work)
    fm["reliable"] = fm.quality.isin(["A", "B"]) & ~fm.mult_solution_flag.astype(bool)
    rel = fm[fm.reliable & (fm.event != G.MAINSHOCK)].copy()
    rel["style"] = [G.style((r.strike, r.dip, r.rake)) for r in rel.itertuples()]
    rel["like_mainshock"] = [G.kagan((r.strike, r.dip, r.rake), G.USGS_MWW) <= 30 for r in rel.itertuples()]
    off = dict(zip(pos.event, pos.Mwb_off))
    rel["near"] = rel.event.map(lambda e: abs(off[e]) <= NEAR if e in off else np.nan)
    nc = pd.read_csv(HERE / "ncsn_mechanisms.csv")
    nc = nc[nc.np1_strike.notna() & nc.code.str.endswith("_fm1")].set_index("event")
    kg = [G.kagan((r.strike, r.dip, r.rake), tuple(nc.loc[r.event, ["np1_strike", "np1_dip", "np1_rake"]])) for r in rel.itertuples()
          if r.event in nc.index]
    res["mechanisms"] = dict(events=int(len(fm)), reliable=int(len(rel)), reliable_vs_ncsn_events=len(kg),
                             reliable_vs_ncsn_median_kagan_deg=round(float(np.median(kg)), 1),
                             reliable_by_style={k: int(v) for k, v in rel["style"].value_counts().items()},
                             reliable_like_mainshock=int(rel.like_mainshock.sum()),
                             reliable_near_fault=int((rel.near == True).sum()),           # noqa: E712
                             reliable_off_fault=int((rel.near == False).sum()))           # noqa: E712
    # the fault plane
    a30 = (pos.days > 0) & (pos.days <= 30)
    count = {}
    for name in G.PLANES:
        k = name.split()[-1]
        box = a30 & (pos[f"{k}_along"].abs() <= 5) & (pos[f"{k}_downdip"].abs() <= 5)
        count[name] = int((box & (pos[f"{k}_off"].abs() <= NEAR)).sum())
    guide = max(count, key=lambda n: (count[n], n == "USGS Mww"))
    st, dp, n = G.plane_of(pos.loc[a30, ["east", "north", "down"]].values)
    rng = np.random.default_rng(20261130)                 # the seed of the project analysis this example reproduces
    P = pos.loc[a30, ["east", "north", "down"]].values
    boot = [G.plane_of(P[rng.integers(0, len(P), len(P))]) for _ in range(1000)]
    k = guide.split()[-1]
    near = pos[pos[f"{k}_off"].abs() <= NEAR]                     # the mainshock included (it lies on the plane)
    aft = near[near.days > 0]
    r2 = np.hypot(aft[f"{k}_along"], aft[f"{k}_downdip"])
    d1 = aft[aft.days <= 1]
    res["fault_plane"] = dict(aftershocks_within_0p5km=count, guideline=guide, guideline_sdr=list(G.PLANES[guide]),
                              free_fit=[round(st, 1), round(dp, 1)],
                              free_fit_dip_16_84=[round(float(v), 1) for v in np.percentile([x[1] for x in boot], [16, 84])],
                              free_fit_angle_to_deg={nm: round(G.angle_between_planes(n, G.plane_basis(*sdr[:2])[2]), 1) for nm, sdr in G.PLANES.items()},
                              near_fault_events=int(len(near)),
                              extent_5_95_km=dict(along=[round(float(v), 2) for v in np.percentile(aft[f"{k}_along"], [5, 95])],
                                                  downdip=[round(float(v), 2) for v in np.percentile(aft[f"{k}_downdip"], [5, 95])]),
                              first_day_extent_5_95_km=dict(along=[round(float(v), 2) for v in np.percentile(d1[f"{k}_along"], [5, 95])],
                                                            downdip=[round(float(v), 2) for v in np.percentile(d1[f"{k}_downdip"], [5, 95])]),
                              density_within_1km_vs_ring=round(float(((r2 <= 1).sum() / np.pi) / (((r2 > 1) & (r2 <= 2)).sum() / (3 * np.pi))), 2))
    # the Maacama fault zone in the section across the guideline plane's strike, through the hypocenter
    h = pos.attrs["hypocenter"]
    toward = (G.PLANES[guide][0] + 90) % 360
    cross = G.trace_crossings(h, G.PLANES[guide][0], toward)
    surf = {nm: round(-h["depth_km"] / np.tan(np.radians(G.apparent_dip(sdr, toward))), 2)
            for nm, sdr in list(G.PLANES.items()) + [("NCSN first motions", G.NCSN_FM)]}
    res["maacama"] = dict(section_toward_deg=round(toward, 1), hypocenter_depth_km=round(h["depth_km"], 2),
                          trace_crossings_km=[round(v, 2) for v in cross],
                          plane_reaches_surface_km=surf,
                          dip_to_reach_traces_deg=[round(float(np.degrees(np.arctan(h["depth_km"] / abs(v)))), 1) for v in cross])
    res["catalogs"] = three_catalogs(run, work)
    return res


def three_catalogs(run_dir=G.RUN_DIR, work=G.WORK):
    """The same events in NCSN's catalog, LDEO's real-time DD and ours, each from its own mainshock hypocenter: the
    first-30-day aftershocks' free plane fit (dip 16-84 % from 1,000 resamples), and against USGS Mwb's plane through
    that hypocenter (within +-5 km along strike and down dip) the count within 0.5 km and the robust width across
    it (IQR / 1.349 of the distances)."""
    rng = np.random.default_rng(G.SEED)
    sdr = G.PLANES["USGS Mwb"]
    out = {}
    for name, d in G.catalogs(run_dir, work).items():
        P = d.loc[(d.days > 0) & (d.days <= 30), ["east", "north", "down"]].values
        st, dp, _ = G.plane_of(P)
        dips = [G.plane_of(P[rng.integers(0, len(P), len(P))])[1] for _ in range(1000)]
        al, dd, off = G.on_plane(P, *sdr[:2])
        box = (np.abs(al) <= 5) & (np.abs(dd) <= 5)
        q = np.percentile(off[box], [25, 75])
        out[name] = dict(events=int(len(d)), aftershocks_30d=int(len(P)), free_fit=[round(st, 1), round(dp, 1)],
                         free_fit_dip_16_84=[round(float(v), 1) for v in np.percentile(dips, [16, 84])],
                         mwb_within_0p5km=int((box & (np.abs(off) <= NEAR)).sum()),
                         mwb_width_m=int(round((q[1] - q[0]) / 1.349 * 1e3)))
    return out


def relocated_catalog(run_dir=G.RUN_DIR, work=G.WORK):
    """One row per catalog event: ComCat's solution, HYPOINVERSE's, and HypoDD's from catalog (dt.ct) and
    cross-correlation (dt.cc) differences with their bootstrap 95 % half-widths; blank where not located."""
    from pipeline.core import sumio
    run, work = Path(run_dir), Path(work)
    cat = pd.read_csv(work / "event_catalog.csv")
    cusp = G.cuspid_map(run, cat)
    iso = lambda t: pd.Timestamp(t).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
    out = pd.DataFrame(dict(event=cat.source_id, time=[iso(pd.Timestamp(t).tz_localize(None)) for t in cat.time],
                            magnitude=cat.magnitude, magnitude_type=cat.mag_type, comcat_latitude=cat.latitude,
                            comcat_longitude=cat.longitude, comcat_depth_km=cat.depth)).set_index("event")
    for r in sumio.read_sum(str(G.run_path(run, "1.HypoInv/*/*.sum"))).itertuples():
        out.loc[cusp[int(r.id)], ["hypoinverse_time", "hypoinverse_latitude", "hypoinverse_longitude", "hypoinverse_depth_km",
                                  "hypoinverse_rms_s"]] = [iso(str(r.time).replace("Z", "")), r.lat, r.lon, r.depth, r.rms]
    for key, sub in (("dtct", "01.dt.ct"), ("dtcc", "02.dt.cc")):
        r = pd.read_csv(G.run_path(run, f"2.HypoDD/{sub}/hypoDD.reloc"), sep=r"\s+", header=None, names=G.RELOC_COLS)
        t = pd.to_datetime(dict(year=r.yr, month=r.mo, day=r.dy, hour=r.hr, minute=r.mi)) + pd.to_timedelta(r.sc, "s")
        be = pd.read_csv(G.run_path(run, f"2.HypoDD/{sub}/bootstrap_errors.csv"), comment="#").set_index("id")
        for i, row in r.iterrows():
            err = [be.loc[row.id, k] if row.id in be.index else np.nan for k in ("ex95", "ey95", "ez95")]
            out.loc[cusp[int(row.id)], [f"{key}_time", f"{key}_latitude", f"{key}_longitude", f"{key}_depth_km",
                                        f"{key}_err95_east_m", f"{key}_err95_north_m", f"{key}_err95_depth_m"]] = [iso(t[i]), row.lat, row.lon, row.depth, *err]
    out = out.reset_index()[CATALOG_COLUMNS]
    for col in out.columns:
        if col.endswith(("latitude", "longitude")):
            out[col] = pd.to_numeric(out[col]).round(5)
        elif col.endswith(("depth_km", "rms_s")):
            out[col] = pd.to_numeric(out[col]).round(3)
        elif "err95" in col:
            out[col] = pd.to_numeric(out[col]).round(0).astype("Int64")
    return out


def flat(d, prefix=""):
    out = {}
    for k, v in d.items():
        if isinstance(v, dict):
            out.update(flat(v, f"{prefix}{k}."))
        else:
            out[f"{prefix}{k}"] = v
    return out


def table(res, ref_path=HERE / "reference.json"):
    """This run's numbers beside the reference run's; `same` where they agree."""
    ref = flat(json.load(open(ref_path)))
    rows = [dict(quantity=k, this_run=v, reference=ref.get(k), same=(v == ref.get(k))) for k, v in flat(res).items()]
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", default=str(G.RUN_DIR))
    ap.add_argument("--work", default=str(G.WORK))
    ap.add_argument("--write-catalog", action="store_true", help="write this run's redwoodvalley2026_relocated.csv")
    ap.add_argument("--write-reference", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args()
    res = compute(a.run_dir, a.work)
    if a.write_reference:
        json.dump(res, open(HERE / "reference.json", "w"), indent=1)
    if a.write_catalog:
        relocated_catalog(a.run_dir, a.work).to_csv(HERE / "redwoodvalley2026_relocated.csv", index=False)
    pd.set_option("display.width", 200, "display.max_rows", 200, "display.max_colwidth", 60)
    print(table(res).to_string(index=False))


if __name__ == "__main__":
    main()
