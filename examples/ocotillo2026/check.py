"""The numbers of the Ocotillo 2026 example from a finished run, beside the reference run (reference.json).

    python examples/ocotillo2026/check.py [--run-dir DIR] [--work DIR] [--write-catalog]

Groups (this folder's README):
  picks_P, picks_S   PhaseNet+ against SCSN's analyst picks (ComCat 'manual', same event, station and phase)
  located            HYPOINVERSE, HypoDD dt.ct and dt.cc counts; dt.cc events with cross-correlation data; HYPOINVERSE
                     median RMS; dt.cc bootstrap 95 % half-widths (median)
  vs_scsn            the dt.cc relocation against SCSN's catalog (ComCat): median offset, and centroid-removed median
                     differences
  pairs              the three burst events, ML 3.61 (ci41580392), ML 3.64 (ci41584152) and ML 3.77 (ci41584856),
                     two at a time: days apart; their distance in the dt.cc relocation (3-D, horizontal, depth of the
                     later minus the earlier), with its 95 % range over the 1,000 bootstrap replicas; the same in SCSN's
                     catalog
  bursts             burst 1 (26-28 November), burst 2 (the ML 3.64 until the ML 3.77) and burst 3 (the ML 3.77 and
                     after), events with cross-correlation data: each burst's centroid minus the one before (east, north,
                     down; 95 % range of down over the replicas); the median distance of each burst's events from its
                     own burst event
  mechanisms         SKHASH; reliable = quality A or B with one solution; faulting style; against SCSN's automatic
                     first-motion solutions (scsn_mechanisms.csv); the three burst events' own mechanisms
  fault_plane        for each burst event, the events of its burst after it against that event's two SCSN nodal planes
                     through its relocated hypocenter: median distance from each plane; the free plane through them
                     (strike and dip 16-84 % from 1,000 event resamples) and its angle to each nodal plane
  elsinore           for the ML 3.64 and the ML 3.77, the mapped Coyote Mountain section of the Elsinore fault zone
                     (usgs_qfaults.geojson) nearest the relocated epicenter: distance (m), azimuth, local strike; the event's
                     relocated and SCSN depth; the trace's angle to each of the event's nodal planes
--write-catalog writes this run's ocotillo2026_relocated.csv (one row per ComCat event).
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

CATALOG_COLUMNS = ["event", "time", "magnitude", "magnitude_type", "comcat_latitude", "comcat_longitude", "comcat_depth_km",
                   "hypoinverse_time", "hypoinverse_latitude", "hypoinverse_longitude", "hypoinverse_depth_km",
                   "hypoinverse_rms_s", "dtct_time", "dtct_latitude", "dtct_longitude", "dtct_depth_km", "dtct_err95_east_m",
                   "dtct_err95_north_m", "dtct_err95_depth_m", "dtcc_time", "dtcc_latitude", "dtcc_longitude", "dtcc_depth_km",
                   "dtcc_err95_east_m", "dtcc_err95_north_m", "dtcc_err95_depth_m"]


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
                                                  right_on=["event_id", "network", "station", "phase"], suffixes=("", "_scsn"))
    m["ad"] = (m.t - m.t_scsn).dt.total_seconds().abs().round(3)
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


def pct(v, q=(2.5, 97.5), nd=3):
    return [round(float(x), nd) for x in np.percentile(v, q)]


def plane_group(pos, events, sdrs, center, rng):
    """The events against two nodal planes through `center` (east, north, down km): median distance (m) from each,
    the free plane (strike, dip; 16-84 % over event resamples) and its angle to each nodal plane."""
    P = pos.set_index("event").loc[events, ["east", "north", "down"]].values - np.asarray(center)
    st, dp, n = G.plane_of(P)
    boot = [G.plane_of(P[rng.integers(0, len(P), len(P))]) for _ in range(1000)]
    strikes = np.array([b[0] for b in boot])
    strikes = (strikes - st + 90) % 180 - 90 + st                 # strikes near the fit's, modulo 180
    return dict(events=int(len(P)),
                median_distance_m={nm: int(round(float(np.median(np.abs(G.on_plane(P, *sdr[:2])[2]))) * 1e3))
                                   for nm, sdr in sdrs.items()},
                free_fit=[round(st, 1), round(dp, 1)],
                free_fit_strike_16_84=[round(float(v), 1) for v in np.percentile(strikes, [16, 84])],
                free_fit_dip_16_84=[round(float(v), 1) for v in np.percentile([b[1] for b in boot], [16, 84])],
                free_fit_angle_to_deg={nm: round(G.angle_between_planes(n, G.plane_basis(*sdr[:2])[2]), 1)
                                       for nm, sdr in sdrs.items()})


def compute(run_dir=G.RUN_DIR, work=G.WORK):
    from pipeline.core import sumio
    run, work = Path(run_dir), Path(work)
    cat = pd.read_csv(work / "event_catalog.csv")
    c = cat.set_index("source_id")
    res = picks(run, work)
    s = sumio.read_sum(str(G.run_path(run, "1.HypoInv/*/*.sum")))
    ct, cc = G.reloc(run, cat, "01.dt.ct"), G.reloc(run, cat, "02.dt.cc")
    b = pd.read_csv(G.run_path(run, "2.HypoDD/02.dt.cc/bootstrap_errors.csv"), comment="#")
    res["located"] = dict(events=int(len(cat)), hypoinverse=int(len(s)), hypodd_dtct=int(len(ct)), hypodd_dtcc=int(len(cc)),
                          dtcc_with_cc_data=int(((cc.nccp + cc.nccs) > 0).sum()),
                          hypoinverse_median_rms_s=round(float(s.rms.median()), 3),
                          dtcc_err95_median_m=[int(round(float(b[k].median()))) for k in ("ex95", "ey95", "ez95")])
    lat0, lon0 = float(c.loc[G.ML364, "latitude"]), float(c.loc[G.ML364, "longitude"])
    A = G.enu(cc.lat, cc.lon, cc.depth, lat0, lon0)
    res["vs_scsn"] = compared(A, G.enu(c.loc[cc.event, "latitude"], c.loc[cc.event, "longitude"], c.loc[cc.event, "depth"], lat0, lon0))
    # the three burst events, two at a time
    pos = G.positions(run, work)
    p = pos.set_index("event")
    boot = G.bootstrap_positions(run, cat)
    xyz = lambda e: p.loc[e, ["east", "north", "down"]].values.astype(float)
    scsn = lambda e: G.enu(c.loc[e, "latitude"], c.loc[e, "longitude"], c.loc[e, "depth"], lat0, lon0)[0]
    t = lambda e: pd.Timestamp(c.loc[e, "time"])
    m95 = lambda v: [int(round(x * 1e3)) for x in np.percentile(v, [2.5, 97.5])]
    res["pairs"] = {}
    for key, e1, e2 in (("ml364_vs_ml361", G.ML361, G.ML364), ("ml377_vs_ml364", G.ML364, G.ML377),
                        ("ml377_vs_ml361", G.ML361, G.ML377)):
        d, bd, sc = xyz(e2) - xyz(e1), boot[e2] - boot[e1], scsn(e2) - scsn(e1)
        res["pairs"][key] = dict(days_apart=round((t(e2) - t(e1)).total_seconds() / 86400, 2),
                                 dtcc_distance_m=int(round(float(np.linalg.norm(d)) * 1e3)),
                                 dtcc_distance_95_m=m95(np.linalg.norm(bd, axis=1)),
                                 dtcc_horizontal_m=int(round(float(np.hypot(d[0], d[1])) * 1e3)),
                                 dtcc_horizontal_95_m=m95(np.hypot(bd[:, 0], bd[:, 1])),
                                 dtcc_later_deeper_m=int(round(float(d[2]) * 1e3)),
                                 dtcc_later_deeper_95_m=m95(bd[:, 2]),
                                 scsn_distance_m=int(round(float(np.linalg.norm(sc)) * 1e3)),
                                 scsn_horizontal_m=int(round(float(np.hypot(sc[0], sc[1])) * 1e3)),
                                 scsn_later_deeper_m=int(round(float(sc[2]) * 1e3)))
    # the three bursts
    lk = pos[pos.cc_data]
    sets = {b: lk[lk.burst == b] for b in G.BURSTS}
    cen = lambda df, B: np.mean([B[e] for e in df.event], axis=0)            # (replica, 3) centroid per replica
    ext = lambda df, e0: int(round(float(np.median(np.linalg.norm(df[["east", "north", "down"]].values - xyz(e0), axis=1))) * 1e3))
    res["bursts"] = dict(events={b: int(len(sets[b])) for b in G.BURSTS},
                         not_in_a_burst=sorted(pos[pos.burst == "other"].event),
                         without_cc_data=sorted(pos[~pos.cc_data].event))
    for b1, b2 in (("burst 1", "burst 2"), ("burst 2", "burst 3")):
        dd = sets[b2][["east", "north", "down"]].values.mean(0) - sets[b1][["east", "north", "down"]].values.mean(0)
        bdd = cen(sets[b2], boot) - cen(sets[b1], boot)
        res["bursts"][f"{b2.replace(' ', '')}_minus_{b1.replace(' ', '')}"] = dict(
            east_north_down_m=[int(round(v * 1e3)) for v in dd], deeper_95_m=m95(bdd[:, 2]),
            horizontal_m=int(round(float(np.hypot(dd[0], dd[1])) * 1e3)))
    res["bursts"]["median_distance_from_own_event_m"] = {
        b: ext(sets[b][sets[b].event != G.BURST_EVENT[b]], G.BURST_EVENT[b]) for b in G.BURSTS}
    # mechanisms
    fm = G.mechanisms(run, work)
    rel = fm[fm.reliable].copy()
    rel["style"] = [G.style((r.strike, r.dip, r.rake)) for r in rel.itertuples()]
    sm = G.scsn_mechanisms()
    sdr_s = lambda e: tuple(sm.loc[e, ["np1_strike", "np1_dip", "np1_rake"]])
    kg = [G.kagan((r.strike, r.dip, r.rake), sdr_s(r.event)) for r in rel.itertuples() if r.event in sm.index]
    one = lambda e: fm[fm.event == e].iloc[0]
    sdr_k = lambda e: (one(e).strike, one(e).dip, one(e).rake)
    big = {}
    for name, e in (("ml361", G.ML361), ("ml364", G.ML364), ("ml377", G.ML377)):
        r = one(e)
        big[name] = dict(skhash=[float(r.strike), float(r.dip), float(r.rake)], quality=r.quality, polarities=int(r.num_p_pol),
                         kagan_to_scsn_deg=round(G.kagan(sdr_k(e), sdr_s(e)), 1))
    pairs = (("ml364_vs_ml361", G.ML361, G.ML364), ("ml377_vs_ml364", G.ML364, G.ML377), ("ml377_vs_ml361", G.ML361, G.ML377))
    res["mechanisms"] = dict(events=int(len(fm)), reliable=int(len(rel)),
                             reliable_by_style={k: int(v) for k, v in rel["style"].value_counts().items()},
                             scsn_solutions=int(len(sm)), reliable_vs_scsn_events=len(kg),
                             reliable_vs_scsn_median_kagan_deg=round(float(np.median(kg)), 1), **big,
                             between_events_kagan_deg={k: dict(skhash=round(G.kagan(sdr_k(e1), sdr_k(e2)), 1),
                                                               scsn=round(G.kagan(sdr_s(e1), sdr_s(e2)), 1))
                                                       for k, e1, e2 in pairs})
    # the planes: each burst event's aftershocks within its burst, against its own two nodal planes
    rng = np.random.default_rng(G.SEED)
    after = lambda b: sets[b][sets[b].time > p.loc[G.BURST_EVENT[b], "time"]].event.tolist()
    res["fault_plane"] = {name: plane_group(pos, after(b), planes, xyz(G.BURST_EVENT[b]), rng)
                          for name, b, planes in (("ml361", "burst 1", G.ML361_PLANES), ("ml364", "burst 2", G.PLANES),
                                                  ("ml377", "burst 3", G.ML377_PLANES))}
    res["elsinore"] = {}
    for name, e, planes in (("ml364", G.ML364, G.PLANES), ("ml377", G.ML377, G.ML377_PLANES)):
        dist, az, strike = G.nearest_trace(float(p.loc[e, "lat"]), float(p.loc[e, "lon"]))
        res["elsinore"][name] = dict(nearest_trace_m=int(round(dist * 1e3)), nearest_trace_azimuth_deg=round(az, 1),
                                     trace_strike_deg=round(strike, 1), relocated_depth_km=round(float(p.loc[e, "depth"]), 2),
                                     scsn_depth_km=round(float(c.loc[e, "depth"]), 2),
                                     angle_to_plane_strike_deg={nm: round(abs((sdr[0] - strike + 90) % 180 - 90), 1)
                                                                for nm, sdr in planes.items()})
    return res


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
    ap.add_argument("--write-catalog", action="store_true", help="write this run's ocotillo2026_relocated.csv")
    ap.add_argument("--write-reference", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args()
    res = compute(a.run_dir, a.work)
    if a.write_reference:
        json.dump(res, open(HERE / "reference.json", "w"), indent=1)
    if a.write_catalog:
        relocated_catalog(a.run_dir, a.work).to_csv(HERE / "ocotillo2026_relocated.csv", index=False)
    pd.set_option("display.width", 200, "display.max_rows", 200, "display.max_colwidth", 60)
    print(table(res).to_string(index=False))


if __name__ == "__main__":
    main()
