"""The numbers of a Manhattan Beach 2026 run (after `examples/manhattanbeach2026.sh apply`), beside the reference run:

  picks        PhaseNet+ against SCSN's analyst picks at the same station and phase (event-service picks with
               evaluation mode 'manual'): pairs, median |difference|, share within 0.1 s; the same share for the
               analyst picks SCSN labels impulsive and emergent
  located      events located by HYPOINVERSE and relocated by HypoDD (dt.ct, dt.cc); HYPOINVERSE median RMS
  depth        the dt.cc relocation against SCSN's catalog on the same events: median offset east, north, down;
               median depths
  mechanisms   SKHASH: events with a mechanism and of quality A or B; the mainshock's mechanism, quality, azimuthal
               gap, and its Kagan angles to the USGS Mww and SCSN moment tensors
  fault_plane  the dt.cc aftershocks in the vertical section across each USGS Mww nodal plane: the apparent dip of the
               line through them (+ = toward the plane's dip direction; 95 % range from 1,000 event resamples), their
               distances from the plane through the hypocenter; the free plane through them
  planes       one fault plane or two (planes.py): the single best plane, the best two-plane split (k-planes), its RMS
               ratio, stability, the angle between the planes and to the USGS Mww planes, the verdict; the null test
               against 500 single-plane clouds; the hypocenter's distance to each plane; their intersection line
  main_cloud   the same split without the aftershocks farther than 5 km from the hypocenter (snapshot C's remote
               burst): the events left out, and the split of the rest (reported, as in the project analysis)
  on_plane2    on USGS Mww plane 2 (303/43): the foreshocks (number, farthest from the hypocenter, up-dip of it);
               aftershocks up-dip of the hypocenter and within the mainshock's
               3-MPa crack radius; median distance from the hypocenter of the first 10 minutes and of the rest

    python examples/manhattanbeach2026/check.py [--run-dir ...] [--work ...]
"""
from __future__ import annotations

import argparse
import glob
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # the repository, when run as a script
sys.path.insert(0, str(Path(__file__).resolve().parent))      # geometry, also when imported
import pqglobal                                        # noqa: F401,E402  (sets the PocketQuake paths)
import geometry as G                                   # noqa: E402
import planes as PL                                    # noqa: E402

HERE = G.HERE
RUN_DIR, WORK = G.RUN_DIR, G.WORK
# snapshot A from an empty folder, then --augment to snapshot B (2026-11-29) and to snapshot C (2026-12-01); see README
REFERENCE = json.load(open(HERE / "reference.json")) if (HERE / "reference.json").is_file() else {}


def compute(run_dir=RUN_DIR, work=WORK):
    """The numbers of a finished run, as a dict of groups (picks_P, ..., on_plane2)."""
    run, work = Path(run_dir), Path(work)
    need = [work / "event_catalog.csv", work / "network_picks.csv", run / "picks",
            run / "2.HypoDD" / "01.dt.ct" / "hypoDD.reloc", run / "2.HypoDD" / "02.dt.cc" / "hypoDD.reloc",
            run / "2.HypoDD" / "02.dt.cc" / "bootstrap_errors.csv"]
    need += glob.glob(str(run / "1.HypoInv" / "*" / "*.sum"))[:1] or [run / "1.HypoInv/<model>/*.sum"]
    need += glob.glob(str(run / "3.FocalMech" / "*" / "mechanisms.csv"))[:1] or [run / "3.FocalMech/<model>/mechanisms.csv"]
    missing = [str(p) for p in need if not Path(p).exists()]
    if missing:
        raise FileNotFoundError("the run is not finished (run examples/manhattanbeach2026.sh apply first); missing:\n  "
                                + "\n  ".join(missing))
    from pqglobal.waveforms import event_id
    cat = pd.read_csv(work / "event_catalog.csv")
    cat["eid"] = [event_id(t) for t in cat.time]
    c = cat.set_index("source_id")
    res = {}
    # picks
    p = pd.concat([pd.read_csv(f, dtype={"Event_ID": str, "Station": str}) for f in glob.glob(str(run / "picks" / "*_picks.csv"))])
    p = p.merge(cat[["eid", "source_id"]], left_on="Event_ID", right_on="eid")
    n = pd.read_csv(work / "network_picks.csv", dtype={"station": str})
    n = n[n.evaluation_mode == "manual"]
    n = (n.assign(t=pd.to_datetime(n.time)).sort_values("t").groupby(["event_id", "network", "station", "phase"])
         .agg(t=("t", "first"), onset=("onset", "first")).reset_index())
    m = p.assign(t=pd.to_datetime(p.Time)).merge(n, left_on=["source_id", "Network", "Station", "Phase"],
                                                  right_on=["event_id", "network", "station", "phase"], suffixes=("", "_scsn"))
    d = (m.t - m.t_scsn).dt.total_seconds().abs().round(3)     # picks are on a 10-ms grid: no float edge at 0.1 s
    for ph in ("P", "S"):
        x = d[m.Phase == ph]
        res[f"picks_{ph}"] = dict(pairs=int(len(x)), median_abs_s=round(float(x.median()), 3),
                                  within_0p1=round(float((x <= 0.1).mean()), 3))
        for on in ("impulsive", "emergent"):              # SCSN's onset label of its analyst pick
            y = d[(m.Phase == ph) & (m.onset == on)]
            res[f"picks_{ph}"][f"{on}_pairs"] = int(len(y))
            res[f"picks_{ph}"][f"{on}_within_0p1"] = round(float((y <= 0.1).mean()), 3) if len(y) else None
    # locations
    from pipeline.core import sumio
    s = sumio.read_sum(glob.glob(str(run / "1.HypoInv" / "*" / "*.sum"))[0])
    ct = G.reloc(run / "2.HypoDD" / "01.dt.ct" / "hypoDD.reloc", cat)
    cc = G.reloc(run / "2.HypoDD" / "02.dt.cc" / "hypoDD.reloc", cat)
    res["located"] = dict(events=int(len(cat)), hypoinverse=int(len(s)), hypodd_dtct=int(len(ct)), hypodd_dtcc=int(len(cc)),
                          hypoinverse_median_rms_s=round(float(s.rms.median()), 3))
    # depth against SCSN's catalog (the same events, both from SCSN's mainshock epicenter)
    ms = c.loc[G.MAINSHOCK]
    A = G.enu(cc.lat, cc.lon, cc.depth, float(ms.latitude), float(ms.longitude))
    B = G.enu(c.loc[cc.event, "latitude"], c.loc[cc.event, "longitude"], c.loc[cc.event, "depth"], float(ms.latitude), float(ms.longitude))
    res["depth"] = dict(events=int(len(cc)), median_offset_from_scsn_east_north_down_km=[round(float(v), 2) for v in np.median(A - B, 0)],
                        median_depth_dtcc_km=round(float(np.median(A[:, 2])), 2), median_depth_scsn_km=round(float(np.median(B[:, 2])), 2))
    # mechanisms
    fm = pd.read_csv(glob.glob(str(run / "3.FocalMech" / "*" / "mechanisms.csv"))[0], dtype={"event_id": str})
    first = fm.drop_duplicates("event_id")              # SKHASH lists further solutions of an event below its first
    r = first[first.event_id == c.loc[G.MAINSHOCK, "eid"]].iloc[0]
    sdr = (float(r.strike), float(r.dip), float(r.rake))
    mt = pd.read_csv(HERE / "moment_tensors.csv")
    tm = mt[(mt.event == G.MAINSHOCK) & (mt.source == "ci")].iloc[0]
    tmts = G.planes_of_tensor([tm.mrr, tm.mtt, tm.mpp, tm.mrt, tm.mrp, tm.mtp])[0]
    res["mechanisms"] = dict(events=int(len(first)), quality_A_or_B=int(first.quality.isin(["A", "B"]).sum()),
                             mainshock=list(sdr), mainshock_quality=str(r.quality), mainshock_azimuthal_gap_deg=float(r.azimuthal_gap),
                             mainshock_kagan_to_usgs_mww_deg=round(G.kagan(sdr, G.USGS_MWW_1), 1),
                             mainshock_kagan_to_scsn_tmts_deg=round(G.kagan(sdr, tmts), 1))
    # the fault plane: the aftershocks against the two USGS Mww nodal planes
    pos = G.positions(run, work)
    aft = pos[pos.minutes > 0]
    X = aft[["east", "north", "down"]].values
    test = G.dip_test(X, np.random.default_rng(G.SEED))
    st, dp, nrm = G.plane_of(X)
    res["fault_plane"] = dict(aftershocks=int(len(aft)))
    for k, v in test.items():
        res["fault_plane"].update({f"{k.split(' (')[0].replace(' ', '')}_{q}": val for q, val in v.items()})
    res["fault_plane"].update(free_plane=[round(st, 1), round(dp, 1)],
                              free_plane_to_plane1_deg=round(G.angle_between_planes(nrm, G.normal_of(*G.USGS_MWW_1[:2])), 1),
                              free_plane_to_plane2_deg=round(G.angle_between_planes(nrm, G.normal_of(*G.USGS_MWW_2[:2])), 1))
    # one fault plane or two
    pr = PL.analyse(pos)[0]
    tp = pr["two_planes"]
    res["planes"] = dict(aftershocks=pr["n"], one_plane=pr["one_plane"], one_plane_rms_m=round(pr["one_plane_rms_km"] * 1000),
                         plane_A=[tp[0]["strike"], tp[0]["dip"], tp[0]["events"]], plane_B=[tp[1]["strike"], tp[1]["dip"], tp[1]["events"]],
                         rms_ratio=pr["rms_ratio"], normal_wobble_95pct_deg=[tp[0]["normal_wobble_95pct_deg"], tp[1]["normal_wobble_95pct_deg"]],
                         angle_between_deg=pr["angle_between_deg"],
                         A_B_to_nearest_mww_plane_deg=[min(tp[0]["angle_to"].values()), min(tp[1]["angle_to"].values())],
                         verdict=pr["verdict"], null_rms_ratio_5_50_95=pr["null_rms_ratio_5_50_95"], null_verdict=pr["null_verdict"],
                         median_distance_own_other_m=[round(v * 1000) for v in pr["median_distance_own_other_km"]],
                         hypocenter_distance_to_A_B_km=pr["hypocenter_distance_to_A_B_km"],
                         intersection_trend_plunge=pr["intersection_trend_plunge"],
                         intersection_distance_from_hypocenter_km=pr["intersection_distance_from_hypocenter_km"])
    mc, mp = PL.main_cloud(pos)
    mt2 = mp["two_planes"]
    res["main_cloud"] = dict(**mc, aftershocks=mp["n"], plane_A=[mt2[0]["strike"], mt2[0]["dip"], mt2[0]["events"]],
                             plane_B=[mt2[1]["strike"], mt2[1]["dip"], mt2[1]["events"]], rms_ratio=mp["rms_ratio"],
                             normal_wobble_95pct_deg=[mt2[0]["normal_wobble_95pct_deg"], mt2[1]["normal_wobble_95pct_deg"]],
                             angle_between_deg=mp["angle_between_deg"], verdict=mp["verdict"])
    # on plane 2
    r0 = float(G.crack_radius_km(c.loc[G.MAINSHOCK, "magnitude"]))
    dist = np.hypot(aft.plane2_along, aft.plane2_updip)
    early = aft.minutes <= 10
    fo = pos[pos.minutes < 0]
    res["on_plane2"] = dict(foreshocks=int(len(fo)), foreshocks_max_distance_km=round(float(np.hypot(fo.plane2_along, fo.plane2_updip).max()), 2),
                            foreshocks_updip=int((fo.plane2_updip > 0).sum()),
                            aftershocks_updip=int((aft.plane2_updip > 0).sum()), mainshock_crack_radius_3MPa_km=round(r0, 2),
                            within_crack_radius=int((dist <= r0).sum()), first_10_min=int(early.sum()),
                            first_10_min_median_distance_km=round(float(dist[early].median()), 2),
                            later_median_distance_km=round(float(dist[~early].median()), 2))
    res["relocated_catalog"] = catalog_check(relocated_catalog(run, work), HERE / "manhattanbeach2026_relocated.csv")
    return res


CATALOG_COLUMNS = ["event", "time", "magnitude", "magnitude_type",
                   "comcat_latitude", "comcat_longitude", "comcat_depth_km",
                   "hypoinverse_time", "hypoinverse_latitude", "hypoinverse_longitude", "hypoinverse_depth_km", "hypoinverse_rms_s",
                   "dtct_time", "dtct_latitude", "dtct_longitude", "dtct_depth_km", "dtct_err95_east_m", "dtct_err95_north_m",
                   "dtct_err95_depth_m",
                   "dtcc_time", "dtcc_latitude", "dtcc_longitude", "dtcc_depth_km", "dtcc_err95_east_m", "dtcc_err95_north_m",
                   "dtcc_err95_depth_m"]


def relocated_catalog(run_dir=RUN_DIR, work=WORK):
    """One row per catalog event: ComCat's solution, HYPOINVERSE's, and HypoDD's from catalog (dt.ct) and
    cross-correlation (dt.cc) differences with their bootstrap 95 % half-widths; blank where an event was not located.
    Solutions are matched to events by HypoDD's event id (cuspid) through the HYPOINVERSE phase file."""
    from pipeline.core import sumio
    from pqglobal.waveforms import event_id
    run, work = Path(run_dir), Path(work)
    cat = pd.read_csv(work / "event_catalog.csv")
    eid2src = dict(zip([event_id(t) for t in cat.time], cat.source_id))
    cusp, cur = {}, None
    for ln in open(glob.glob(str(run / "1.HypoInv" / "PHS" / "*.phs"))[0]):
        if ln[:2] == "20" and len(ln.rstrip()) <= 40:
            cur = ln[:14]
        elif ln.startswith(" " * 66):
            cusp[int(ln.strip())] = eid2src[cur]
    iso = lambda t: pd.Timestamp(t).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
    out = pd.DataFrame(dict(event=cat.source_id, time=[iso(pd.Timestamp(t).tz_localize(None)) for t in cat.time],
                            magnitude=cat.magnitude, magnitude_type=cat.mag_type, comcat_latitude=cat.latitude,
                            comcat_longitude=cat.longitude, comcat_depth_km=cat.depth)).set_index("event")
    s = sumio.read_sum(glob.glob(str(run / "1.HypoInv" / "*" / "*.sum"))[0])
    for r in s.itertuples():
        e = cusp[int(r.id)]
        out.loc[e, ["hypoinverse_time", "hypoinverse_latitude", "hypoinverse_longitude", "hypoinverse_depth_km",
                    "hypoinverse_rms_s"]] = [iso(str(r.time).replace("Z", "")), r.lat, r.lon, r.depth, r.rms]
    for key, sub in (("dtct", "01.dt.ct"), ("dtcc", "02.dt.cc")):
        r = pd.read_csv(run / "2.HypoDD" / sub / "hypoDD.reloc", sep=r"\s+", header=None, names=G.RELOC_COLS)
        t = pd.to_datetime(dict(year=r.yr, month=r.mo, day=r.dy, hour=r.hr, minute=r.mi)) + pd.to_timedelta(r.sc, "s")
        be = pd.read_csv(run / "2.HypoDD" / sub / "bootstrap_errors.csv", comment="#").set_index("id")
        for i, row in r.iterrows():
            e = cusp[int(row.id)]
            err = [be.loc[row.id, k] if row.id in be.index else np.nan for k in ("ex95", "ey95", "ez95")]
            out.loc[e, [f"{key}_time", f"{key}_latitude", f"{key}_longitude", f"{key}_depth_km",
                        f"{key}_err95_east_m", f"{key}_err95_north_m", f"{key}_err95_depth_m"]] = [iso(t[i]), row.lat, row.lon, row.depth, *err]
    out = out.reset_index()[CATALOG_COLUMNS]
    for c in out.columns:
        if c.endswith(("latitude", "longitude")):
            out[c] = pd.to_numeric(out[c]).round(5)
        elif c.endswith(("depth_km", "rms_s")):
            out[c] = pd.to_numeric(out[c]).round(3)
        elif "err95" in c:
            out[c] = pd.to_numeric(out[c]).round(0).astype("Int64")
    return out


def catalog_check(df, path):
    """The committed relocated catalog against this run's: rows, events relocated, largest dt.cc difference (m)."""
    res = dict(events=int(len(df)), hypoinverse=int(df.hypoinverse_latitude.notna().sum()),
               dtct=int(df.dtct_latitude.notna().sum()), dtcc=int(df.dtcc_latitude.notna().sum()))
    if Path(path).is_file():
        f = pd.read_csv(path).set_index("event")
        d = df.set_index("event").loc[f.index]
        dx = (d.dtcc_longitude - f.dtcc_longitude) * 111195 * np.cos(np.radians(f.dtcc_latitude))
        dy = (d.dtcc_latitude - f.dtcc_latitude) * 111195
        dz = (d.dtcc_depth_km - f.dtcc_depth_km) * 1000
        res.update(same_events_as_file=bool(set(f.index) == set(df.event)),
                   max_dtcc_difference_from_file_m=round(float(np.nanmax(np.sqrt(dx ** 2 + dy ** 2 + dz ** 2))), 1))
    return res


def table(res):
    """The numbers beside the reference values: one row per quantity."""
    rows = [(f"{k}.{q}", val, REFERENCE.get(k, {}).get(q, "")) for k, sub in res.items() for q, val in sub.items()]
    df = pd.DataFrame(rows, columns=["quantity", "this run", "reference"])
    df["same"] = [str(a) == str(b) for a, b in zip(df["this run"], df["reference"])]
    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", default=str(RUN_DIR))
    ap.add_argument("--work", default=str(WORK))
    ap.add_argument("--write-reference", action="store_true", help="store these values as the reference")
    ap.add_argument("--write-catalog", action="store_true", help="write this run's relocated catalog to manhattanbeach2026_relocated.csv")
    a = ap.parse_args()
    if not REFERENCE and not a.write_reference:
        print(f"note: no {HERE / 'reference.json'}; the reference column stays empty")
    if a.write_catalog:
        relocated_catalog(a.run_dir, a.work).to_csv(HERE / "manhattanbeach2026_relocated.csv", index=False)
        print("wrote", HERE / "manhattanbeach2026_relocated.csv")
    try:
        res = compute(a.run_dir, a.work)
    except FileNotFoundError as e:
        raise SystemExit(str(e))
    if a.write_reference:
        json.dump(res, open(HERE / "reference.json", "w"), indent=1)
    df = table(res)
    w = df.quantity.str.len().max()
    print(f"{'quantity':{w}}  {'this run':>24}  {'reference':>24}")
    for q, val, ref in zip(df.quantity, df["this run"], df.reference):
        print(f"{q:{w}}  {str(val):>24}  {str(ref):>24}")


if __name__ == "__main__":
    main()
