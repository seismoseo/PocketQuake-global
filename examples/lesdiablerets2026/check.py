"""The numbers of the Les Diablerets 2026 example from a finished run, beside the reference run (reference.json).

    python examples/lesdiablerets2026/check.py [--run-dir DIR] [--work DIR] [--write-catalog] [--write-reference]

Groups (this folder's README):
  picks_P, picks_S   PhaseNet+ against SED's manual picks: per event and station, SED's earliest P-type (Pg, P1, P, Pn,
                     PmP) or S-type pick, i.e. its first-arriving P or S, the arrival PhaseNet+ picks
  located            HYPOINVERSE, HypoDD dt.ct and dt.cc counts; dt.cc events with cross-correlation data; HYPOINVERSE
                     median RMS; dt.cc bootstrap 95 % half-widths (median); the solver each HypoDD step ended with; the
                     events HYPOINVERSE did not locate, and the located ones dt.cc did not relocate
  vs_sed             the dt.cc relocation against SED's catalog on the same events, depths below sea level: the centroid
                     offset (east, north, down; and horizontal), the median depths, and the centroid-removed median
                     differences
  plane              the plane fitted through the relocated events (strike and dip, 16-84 % over 1,000 event resamples),
                     the median distance of the events from it, and the same for SED's catalog; then the same through
                     the events with cross-correlation data only (this run, and SED's positions of the same events)
  ml354_planes       the ML 3.54's two nodal planes (SKHASH) through its hypocenter, against the events with
                     cross-correlation data: their median distance from each, and each plane's angle to the plane fitted
                     through them; for this run and for SED's catalog (the same events, through SED's ML 3.54)
  swarm              the events with cross-correlation data in four periods (geometry.PERIODS), on the ML 3.54's ENE
                     plane through its relocated hypocenter: range and median along it (m, toward its strike), median
                     distance off it (m, positive on its upper side); hours after the ML 3.54 of the first event more
                     than 250 m along it; the ML 3.54's own 95 % half-widths
  mechanisms         SKHASH; reliable = quality A or B with one solution; faulting style; the ML 3.54's own mechanism
--write-catalog writes this run's lesdiablerets2026_relocated.csv (one row per SED event).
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

CATALOG_COLUMNS = ["event", "time", "magnitude", "magnitude_type", "sed_latitude", "sed_longitude", "sed_depth_km",
                   "hypoinverse_time", "hypoinverse_latitude", "hypoinverse_longitude", "hypoinverse_depth_km",
                   "hypoinverse_rms_s", "dtct_time", "dtct_latitude", "dtct_longitude", "dtct_depth_km", "dtct_err95_east_m",
                   "dtct_err95_north_m", "dtct_err95_depth_m", "dtcc_time", "dtcc_latitude", "dtcc_longitude", "dtcc_depth_km",
                   "dtcc_err95_east_m", "dtcc_err95_north_m", "dtcc_err95_depth_m"]
P_TYPE, S_TYPE = ("P", "Pg", "P1", "Pn", "PmP"), ("S", "Sg", "S1", "Sn", "SmS")


def picks(run_dir, work):
    from pqglobal.waveforms import event_id
    cat = pd.read_csv(Path(work) / "event_catalog.csv")
    cat["eid"] = [event_id(t) for t in cat.time]
    p = pd.concat([pd.read_csv(f, dtype={"Event_ID": str, "Station": str})
                   for f in glob.glob(str(Path(run_dir) / "picks" / "*_picks.csv"))])
    p = p.merge(cat[["eid", "source_id"]], left_on="Event_ID", right_on="eid")
    n = pd.read_csv(Path(work) / "network_picks.csv", dtype={"station": str, "location": str}, keep_default_na=False)
    n = n[(n.evaluation_mode == "manual") & n.phase.isin(P_TYPE + S_TYPE)].copy()
    n["kind"] = np.where(n.phase.isin(P_TYPE), "P", "S")
    n = (n.assign(t=pd.to_datetime(n.time)).sort_values("t").groupby(["event_id", "network", "station", "kind"])
         .agg(t=("t", "first"), sed_phase=("phase", "first")).reset_index())
    m = p.assign(t=pd.to_datetime(p.Time)).merge(n, left_on=["source_id", "Network", "Station", "Phase"],
                                                  right_on=["event_id", "network", "station", "kind"], suffixes=("", "_sed"))
    m["ad"] = (m.t - m.t_sed).dt.total_seconds().abs().round(3)
    out = {}
    for ph in ("P", "S"):
        x = m[m.Phase == ph]
        out[f"picks_{ph}"] = dict(pairs=int(len(x)), events=int(x.source_id.nunique()),
                                  median_abs_s=round(float(x.ad.median()), 3),
                                  within_0p1=round(float((x.ad <= 0.1).mean()), 3),
                                  sed_phases={k: int(v) for k, v in x.sed_phase.value_counts().items()})
    return out


def solver(run_dir, branch):
    """The HypoDD solver a branch ended with: SVD, or LSQR after the SVD run hung or exceeded the binary's SVD size."""
    d = G.run_path(run_dir, f"2.HypoDD/{branch}")
    if not (d / "hypoDD.inp_svd_attempt").exists():
        return "SVD"
    return "LSQR (the SVD run hung)" if (d / "reloc_svd_attempt").exists() else "LSQR (SVD size limit)"


def compared(A, B):
    """A, B: (n, 3) east, north, depth below sea level (km), same events."""
    rel = (A - A.mean(0)) - (B - B.mean(0))
    off = A.mean(0) - B.mean(0)
    return dict(events=int(len(A)), centroid_offset_east_north_down_km=[round(float(v), 3) for v in off],
                centroid_offset_horizontal_km=round(float(np.hypot(off[0], off[1])), 3),
                median_depth_bsl_km=dict(this_run=round(float(np.median(A[:, 2])), 2), sed=round(float(np.median(B[:, 2])), 2)),
                centroid_removed_median_horizontal_m=int(round(float(np.median(np.hypot(rel[:, 0], rel[:, 1]))) * 1e3)),
                centroid_removed_median_vertical_m=int(round(float(np.median(np.abs(rel[:, 2]))) * 1e3)))


def plane_fit(P, rng):
    st, dp, n = G.plane_of(P)
    boot = [G.plane_of(P[rng.integers(0, len(P), len(P))]) for _ in range(1000)]
    strikes = np.array([b[0] for b in boot])
    strikes = (strikes - st + 90) % 180 - 90 + st                 # strikes near the fit's, modulo 180
    off = np.abs((P - P.mean(0)) @ n)
    return dict(events=int(len(P)), free_fit=[round(st, 1), round(dp, 1)],
                free_fit_strike_16_84=[round(float(v), 1) for v in np.percentile(strikes, [16, 84])],
                free_fit_dip_16_84=[round(float(v), 1) for v in np.percentile([b[1] for b in boot], [16, 84])],
                median_distance_m=int(round(float(np.median(off)) * 1e3)))


def compute(run_dir=G.RUN_DIR, work=G.WORK):
    from pipeline.core import sumio
    run, work = Path(run_dir), Path(work)
    cat = pd.read_csv(work / "event_catalog.csv")
    c = cat.set_index("source_id")
    res = picks(run, work)
    s = sumio.read_sum(str(G.run_path(run, "1.HypoInv/*/*.sum")))
    ct, cc = G.reloc(run, cat, "01.dt.ct"), G.reloc(run, cat, "02.dt.cc")
    b = pd.read_csv(G.run_path(run, "2.HypoDD/02.dt.cc/bootstrap_errors.csv"), comment="#")
    cusp = G.cuspid_map(run, cat)
    hyp = {cusp[int(i)] for i in s.id}
    res["located"] = dict(events=int(len(cat)), hypoinverse=int(len(s)), hypodd_dtct=int(len(ct)), hypodd_dtcc=int(len(cc)),
                          dtcc_fraction=round(len(cc) / len(cat), 3),
                          dtcc_with_cc_data=int(((cc.nccp + cc.nccs) > 0).sum()),
                          hypoinverse_median_rms_s=round(float(s.rms.median()), 3),
                          dtcc_err95_median_m=[int(round(float(b[k].median()))) for k in ("ex95", "ey95", "ez95")],
                          solver=dict(dtct=solver(run, "01.dt.ct"), dtcc=solver(run, "02.dt.cc")),
                          not_located=sorted(set(cat.source_id) - hyp),
                          not_relocated_dtcc=sorted(hyp - set(cc.event)))
    lat0, lon0 = float(c.loc[G.MAINSHOCK, "latitude"]), float(c.loc[G.MAINSHOCK, "longitude"])
    A = G.enu(cc.lat, cc.lon, cc.depth_bsl, lat0, lon0)
    B = G.enu(c.loc[cc.event, "latitude"], c.loc[cc.event, "longitude"], c.loc[cc.event, "depth"], lat0, lon0)
    res["vs_sed"] = compared(A, B)
    rng = np.random.default_rng(G.SEED)
    k_cc = ((cc.nccp + cc.nccs) > 0).values                  # the events tied by cross-correlation
    res["plane"] = dict(this_run=plane_fit(A, rng), sed=plane_fit(B, np.random.default_rng(G.SEED)),
                        this_run_cc_data=plane_fit(A[k_cc], np.random.default_rng(G.SEED)),
                        sed_same_events=plane_fit(B[k_cc], np.random.default_rng(G.SEED)))
    fm = G.mechanisms(run, work)
    if (fm.event == G.MAINSHOCK).any():                 # the events against the ML 3.54's two nodal planes
        planes = G.ml354_planes(run, work)
        i = int(np.flatnonzero(cc.event.values == G.MAINSHOCK)[0])
        res["ml354_planes"] = {"planes": {k: list(v) for k, v in planes.items()}}
        for who, P, keep in (("this_run", A, k_cc), ("sed", B, k_cc)):
            n_fit = G.plane_of(P[keep])[2]
            res["ml354_planes"][who] = {
                k: dict(median_distance_m=int(round(float(np.median(np.abs(G.on_plane((P - P[i])[keep], *sdr[:2])[2]))) * 1e3)),
                        angle_to_fitted_plane=round(G.angle_between_planes(G.plane_basis(*sdr[:2])[2], n_fit), 1))
                for k, sdr in planes.items()}
        res["ml354_planes"]["events"] = int(k_cc.sum())
        pos = G.positions(run, work)                    # the swarm in time, along the ENE plane through the ML 3.54
        h = pos.attrs["hypocenter"]
        q = pos[pos.cc_data & (pos.event != G.MAINSHOCK)].copy()
        X = np.c_[q.east, q.north, q.depth - h["depth_bsl_km"]]
        q["along"], _, q["off"] = [v * 1e3 for v in G.on_plane(X, *planes["ENE plane"][:2])]
        q["period"] = [G.period(t) for t in q.time]
        q["hours"] = (pd.to_datetime(q.time) - G.ML354_TIME).dt.total_seconds() / 3600
        res["swarm"] = {p: dict(events=int((q.period == p).sum()),
                                along_ene_m=[int(round(q.along[q.period == p].min())), int(round(q.along[q.period == p].max()))],
                                median_along_ene_m=int(round(q.along[q.period == p].median())),
                                median_off_ene_m=int(round(q.off[q.period == p].median())))
                        for p, *_ in G.PERIODS}
        far = q[q.along > 250].sort_values("time")
        res["swarm"]["first_beyond_250m_east_hours"] = round(float(far.hours.iloc[0]), 1) if len(far) else None
        res["swarm"]["ml354_err95_m"] = [int(round(float(v))) for v in pos.loc[pos.event == G.MAINSHOCK, ["ex95", "ey95", "ez95"]].iloc[0]]
    rel = fm[fm.reliable]
    styles = pd.Series([G.style((r.strike, r.dip, r.rake)) for r in rel.itertuples()]).value_counts()
    ms = fm[fm.event == G.MAINSHOCK]
    res["mechanisms"] = dict(events=int(len(fm)), reliable=int(len(rel)),
                             reliable_by_style={k: int(v) for k, v in styles.items()})
    if len(ms):
        r = ms.iloc[0]
        res["mechanisms"]["ml354"] = dict(skhash=[round(float(r.strike), 1), round(float(r.dip), 1), round(float(r.rake), 1)],
                                          quality=str(r.quality), polarities=int(r.num_p_pol) if "num_p_pol" in fm else None,
                                          one_solution=bool(not r.mult_solution_flag))
    return res


def relocated_catalog(run_dir=G.RUN_DIR, work=G.WORK):
    """One row per SED event: SED's solution, HYPOINVERSE's, and HypoDD's from catalog (dt.ct) and cross-correlation
    (dt.cc) differences with their bootstrap 95 % half-widths; blank where not located. Every depth is in km below sea
    level (the pipeline's depths minus G.DATUM_KM)."""
    from pipeline.core import sumio
    run, work = Path(run_dir), Path(work)
    cat = pd.read_csv(work / "event_catalog.csv")
    cusp = G.cuspid_map(run, cat)
    iso = lambda t: pd.Timestamp(t).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
    out = pd.DataFrame(dict(event=cat.source_id, time=[iso(pd.Timestamp(t).tz_localize(None)) for t in cat.time],
                            magnitude=cat.magnitude, magnitude_type=cat.mag_type, sed_latitude=cat.latitude,
                            sed_longitude=cat.longitude, sed_depth_km=cat.depth)).set_index("event")
    for r in sumio.read_sum(str(G.run_path(run, "1.HypoInv/*/*.sum"))).itertuples():
        out.loc[cusp[int(r.id)], ["hypoinverse_time", "hypoinverse_latitude", "hypoinverse_longitude", "hypoinverse_depth_km",
                                  "hypoinverse_rms_s"]] = [iso(str(r.time).replace("Z", "")), r.lat, r.lon,
                                                           r.depth - G.DATUM_KM, r.rms]
    for key, sub in (("dtct", "01.dt.ct"), ("dtcc", "02.dt.cc")):
        r = pd.read_csv(G.run_path(run, f"2.HypoDD/{sub}/hypoDD.reloc"), sep=r"\s+", header=None, names=G.RELOC_COLS)
        t = pd.to_datetime(dict(year=r.yr, month=r.mo, day=r.dy, hour=r.hr, minute=r.mi)) + pd.to_timedelta(r.sc, "s")
        be = pd.read_csv(G.run_path(run, f"2.HypoDD/{sub}/bootstrap_errors.csv"), comment="#").set_index("id")
        for i, row in r.iterrows():
            err = [be.loc[row.id, k] if row.id in be.index else np.nan for k in ("ex95", "ey95", "ez95")]
            out.loc[cusp[int(row.id)], [f"{key}_time", f"{key}_latitude", f"{key}_longitude", f"{key}_depth_km",
                                        f"{key}_err95_east_m", f"{key}_err95_north_m", f"{key}_err95_depth_m"]] = [
                iso(t[i]), row.lat, row.lon, row.depth - G.DATUM_KM, *err]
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
    ref = flat(json.load(open(ref_path))) if Path(ref_path).exists() else {}
    rows = [(k, v, ref.get(k), (ref.get(k) == v) if k in ref else None) for k, v in flat(res).items()]
    return pd.DataFrame(rows, columns=["quantity", "this run", "reference", "same"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", default=str(G.RUN_DIR))
    ap.add_argument("--work", default=str(G.WORK))
    ap.add_argument("--write-catalog", action="store_true", help="write this run's lesdiablerets2026_relocated.csv")
    ap.add_argument("--write-reference", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args()
    res = json.loads(json.dumps(compute(a.run_dir, a.work)))
    if a.write_reference:
        json.dump(res, open(HERE / "reference.json", "w"), indent=1)
    if a.write_catalog:
        relocated_catalog(a.run_dir, a.work).to_csv(HERE / "lesdiablerets2026_relocated.csv", index=False)
    pd.set_option("display.width", 200, "display.max_rows", 200, "display.max_colwidth", 60)
    print(table(res).to_string(index=False))


if __name__ == "__main__":
    main()
