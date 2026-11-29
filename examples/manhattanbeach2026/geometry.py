"""Geometry for the Manhattan Beach 2026 example: positions from the relocated hypocenter, the USGS Mww nodal planes,
plane coordinates, the dip test across each plane, and moment tensors drawn in map view or in a vertical section.

Frame: east, north, down (km) from the mainshock's relocated hypocenter (HypoDD dt.cc).
Plane coordinates of a plane (strike, dip) through the hypocenter: along = toward the strike, updip = up the dip,
off = distance from the plane, positive on the hanging-wall side (above the plane). Seen from the hanging wall,
`along` points right and `updip` points up, and the rake is the angle from `along` toward `updip`.
"""
from __future__ import annotations

import glob
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
KCR = REPO / "external" / "PocketQuake" / "external" / "korea-cluster-relocation"
NAME = "manhattanbeach2026a"
RUN_DIR = KCR / "pipeline" / "runs" / NAME
WORK = REPO / "work" / NAME
MAINSHOCK = "ci41581136"
USGS_MWW_1 = (106.2, 48.07, 78.4)        # nodal plane 1, dips SSW
USGS_MWW_2 = (303.29, 43.21, 102.62)     # nodal plane 2, dips NE: the fault plane of this example (see README)
SEED, NBOOT = 20261129, 1000
STRESS_DROP = 3e6                        # Pa, for the crack sizes drawn in the figures
RELOC_COLS = ["id", "lat", "lon", "depth", "x", "y", "z", "ex", "ey", "ez", "yr", "mo", "dy", "hr", "mi",
              "sc", "mag", "nccp", "nccs", "nctp", "ncts", "rcc", "rct", "cid"]


# ---------------------------------------------------------------- positions
def enu(lat, lon, dep, lat0, lon0):
    """East, north (km) from (lat0, lon0), and depth (km, down)."""
    return np.c_[(np.asarray(lon) - lon0) * 111.195 * np.cos(np.radians(lat0)),
                 (np.asarray(lat) - lat0) * 111.195, np.asarray(dep, float)]


def reloc(path, cat):
    """A hypoDD.reloc file, matched to the catalog events by origin time (within 3 s)."""
    r = pd.read_csv(path, sep=r"\s+", header=None, names=RELOC_COLS)
    t = pd.to_datetime(dict(year=r.yr, month=r.mo, day=r.dy, hour=r.hr, minute=r.mi)) + pd.to_timedelta(r.sc, "s")
    ct = pd.to_datetime(cat.time).dt.tz_localize(None)
    k = np.abs(ct.values[None, :] - t.values[:, None]).argmin(1)
    ok = np.abs(ct.values[k] - t.values) < np.timedelta64(3, "s")
    r = r[ok].reset_index(drop=True)
    r["event"], r["time"] = cat.source_id.values[k[ok]], ct.values[k[ok]]
    return r


def positions(run_dir=RUN_DIR, work=WORK):
    """The dt.cc relocation in km from the relocated hypocenter, with catalog time and magnitude, minutes after the
    mainshock, the 95 % bootstrap errors (m) and the coordinates on both USGS Mww planes."""
    run, work = Path(run_dir), Path(work)
    cat = pd.read_csv(work / "event_catalog.csv")
    cc = reloc(run / "2.HypoDD" / "02.dt.cc" / "hypoDD.reloc", cat)
    i = int(np.flatnonzero(cc.event.values == MAINSHOCK)[0])
    X = enu(cc.lat, cc.lon, cc.depth, float(cc.lat[i]), float(cc.lon[i]))
    X -= X[i]
    c = cat.set_index("source_id")
    t0 = pd.Timestamp(c.loc[MAINSHOCK, "time"]).tz_localize(None)
    d = pd.DataFrame(X, columns=["east", "north", "down"])
    d["event"] = cc.event.values
    d["time"] = pd.to_datetime(c.loc[d.event, "time"]).dt.tz_localize(None).values
    d["minutes"] = (d.time - t0).dt.total_seconds() / 60
    d["magnitude"] = c.loc[d.event, "magnitude"].values
    d["ms"] = d.event == MAINSHOCK
    # bootstrap errors: HypoDD ids (cuspids) -> event, through the HYPOINVERSE phase file
    from pqglobal.waveforms import event_id
    eid2src = dict(zip([event_id(t) for t in cat.time], cat.source_id))
    cusp, cur = {}, None
    for ln in open(glob.glob(str(run / "1.HypoInv" / "PHS" / "*.phs"))[0]):
        if ln[:2] == "20" and len(ln.rstrip()) <= 40:
            cur = ln[:14]
        elif ln.startswith(" " * 66):
            cusp[int(ln.strip())] = cur
    be = pd.read_csv(run / "2.HypoDD" / "02.dt.cc" / "bootstrap_errors.csv", comment="#")
    be["event"] = [eid2src[cusp[int(k)]] for k in be.id]
    be = be.set_index("event")
    for k in ("ex95", "ey95", "ez95"):
        d[k] = [float(be.loc[e, k]) if e in be.index else np.nan for e in d.event]
    for key, (s, dp, _) in (("plane1", USGS_MWW_1), ("plane2", USGS_MWW_2)):
        d[f"{key}_along"], d[f"{key}_updip"], d[f"{key}_off"] = on_plane(X, s, dp)
    d["crack_radius_km"] = crack_radius_km(d.magnitude)
    d.attrs["hypocenter"] = dict(lat=float(cc.lat[i]), lon=float(cc.lon[i]), depth_km=float(cc.depth[i]))
    return d


# ---------------------------------------------------------------- planes
def normal_of(strike, dip):
    """Upward unit normal (east, north, down) of a plane."""
    s, d = np.radians(strike), np.radians(dip)
    return np.array([np.sin(d) * np.cos(s), -np.sin(d) * np.sin(s), -np.cos(d)])


def plane_basis(strike, dip):
    """Unit vectors (east, north, down) of a plane: strike, up-dip, normal toward the hanging wall (upward)."""
    s, d = np.radians(strike), np.radians(dip)
    st = np.array([np.sin(s), np.cos(s), 0.0])
    down_dip = np.array([np.cos(d) * np.sin(s + np.pi / 2), np.cos(d) * np.cos(s + np.pi / 2), np.sin(d)])
    return st, -down_dip, normal_of(strike, dip)


def on_plane(X, strike, dip):
    """(along, updip, off) of points X (east, north, down) relative to a plane through the origin."""
    st, up, n = plane_basis(strike, dip)
    X = np.asarray(X, float)
    return X @ st, X @ up, X @ n


def from_plane(a, u, o, strike, dip):
    st, up, n = plane_basis(strike, dip)
    return np.outer(a, st) + np.outer(u, up) + np.outer(o, n)


def angle_between_planes(n1, n2):
    return float(np.degrees(np.arccos(min(1.0, abs(float(np.asarray(n1) @ np.asarray(n2)))))))


def plane_of(P):
    """Best plane through points (east, north, down): strike, dip (right-hand rule), upward normal."""
    c = P - P.mean(0)
    n = np.linalg.svd(c, full_matrices=False)[2][2]
    n = -n if n[2] > 0 else n
    dip = float(np.degrees(np.arccos(abs(n[2]))))
    return (float(np.degrees(np.arctan2(n[0], n[1]))) - 90) % 360, dip, n


def section(X, strike):
    """(x toward the dip direction strike + 90, z down) of points X."""
    d = np.radians(strike + 90.0)
    return X[:, 0] * np.sin(d) + X[:, 1] * np.cos(d), X[:, 2]


def tls_dip(x, z):
    """Apparent dip (deg) of the total-least-squares line through (x, z); + = deeper toward +x."""
    v = np.linalg.svd(np.c_[x - x.mean(), z - z.mean()], full_matrices=False)[2][0]
    v = -v if v[0] < 0 else v
    return float(np.degrees(np.arctan2(v[1], v[0])))


def dip_test(X, rng):
    """For each USGS Mww plane, in the vertical section across its strike: the apparent dip of the line through the
    points (+ = toward the plane's own dip direction) with a 95 % range from NBOOT event resamples, the share of
    resamples dipping that way, and the points' distances from the plane through the hypocenter."""
    out = {}
    for name, (s, d, _) in (("plane 1 (106/48)", USGS_MWW_1), ("plane 2 (303/43)", USGS_MWW_2)):
        x, z = section(X, s)
        n = len(x)
        b = np.array([tls_dip(x[i], z[i]) for i in (rng.integers(0, n, n) for _ in range(NBOOT))])
        dist = on_plane(X, s, d)[2]
        out[name] = dict(apparent_dip=round(tls_dip(x, z), 1), dip_95pct=[round(float(v), 1) for v in np.percentile(b, [2.5, 97.5])],
                         share_same_direction=round(float((b > 0).mean()), 3),
                         median_distance_km=round(float(np.median(np.abs(dist))), 3),
                         within_0p5_km=int((np.abs(dist) <= 0.5).sum()), hanging_wall=int((dist > 0).sum()))
    return out


def crack_radius_km(mag, stress_drop=STRESS_DROP):
    """Radius of a circular crack (Eshelby 1957): r = (7 M0 / (16 stress drop))^(1/3), M0 = 10^(1.5 M + 9.1) N m."""
    m0 = 10 ** (1.5 * np.asarray(mag, float) + 9.1)
    return (7 * m0 / (16 * stress_drop)) ** (1 / 3) / 1000


# ---------------------------------------------------------------- moment tensors
def kagan(sdr1, sdr2):
    """Smallest rotation (deg) between two double couples (strike, dip, rake)."""
    def frame(s, d, r):
        s, d, r = np.radians([s, d, r])
        n = np.array([-np.sin(d) * np.sin(s), np.sin(d) * np.cos(s), -np.cos(d)])
        u = np.array([np.cos(r) * np.cos(s) + np.cos(d) * np.sin(r) * np.sin(s),
                      np.cos(r) * np.sin(s) - np.cos(d) * np.sin(r) * np.cos(s), -np.sin(d) * np.sin(r)])
        t, p = (n + u) / np.sqrt(2), (n - u) / np.sqrt(2)
        return np.c_[t, p, np.cross(t, p)]
    A, B = frame(*sdr1), frame(*sdr2)
    return min(float(np.degrees(np.arccos(np.clip((np.trace(A @ Q @ B.T) - 1) / 2, -1, 1))))
               for Q in (np.diag([1, 1, 1]), np.diag([1, -1, -1]), np.diag([-1, 1, -1]), np.diag([-1, -1, 1])))


def dc_tensor_ned(sdr):
    """Unit double-couple tensor (north, east, down) of (strike, dip, rake): M = n u^T + u n^T (Aki and Richards)."""
    s, d, r = np.radians(sdr)
    n = np.array([-np.sin(d) * np.sin(s), np.sin(d) * np.cos(s), -np.cos(d)])
    u = np.array([np.cos(r) * np.cos(s) + np.cos(d) * np.sin(r) * np.sin(s),
                  np.cos(r) * np.sin(s) - np.cos(d) * np.sin(r) * np.cos(s), -np.sin(d) * np.sin(r)])
    return np.outer(n, u) + np.outer(u, n)


def ned_to_use(M):
    """(north, east, down) tensor -> ObsPy's [mrr, mtt, mpp, mrt, mrp, mtp] (up, south, east)."""
    return [M[2, 2], M[0, 0], M[1, 1], M[0, 2], -M[1, 2], -M[0, 1]]


def horiz_ned(az):
    a = np.radians(az)
    return np.array([np.cos(a), np.sin(a), 0.0])


UP_NED = np.array([0.0, 0.0, -1.0])


def view_tensor(sdr, right_ned, up_ned):
    """The double couple in the frame of a view: screen up -> north', screen right -> east', away from the viewer ->
    down'. A lower-hemisphere beachball of the result, drawn with x = right and y = up, is the hemisphere behind the
    screen as the viewer sees it (right = east and up = north give the ordinary map-view beachball)."""
    right_ned, up_ned = np.asarray(right_ned, float), np.asarray(up_ned, float)
    R = np.vstack([up_ned, right_ned, np.cross(up_ned, right_ned)])     # north x east = down (right-handed N, E, D)
    return R @ dc_tensor_ned(sdr) @ R.T


def section_view(sdr, right_az):
    """Beachball ([mrr, ...]) for a vertical section whose screen-right points to azimuth right_az (y up)."""
    return ned_to_use(view_tensor(sdr, horiz_ned(right_az), UP_NED))


def planes_of_tensor(mt_use):
    """Both nodal planes (strike, dip, rake) of the best double couple of [mrr, mtt, mpp, mrt, mrp, mtp]."""
    from obspy.imaging.beachball import MomentTensor, aux_plane, mt2plane
    sc = max(abs(v) for v in mt_use)
    p = mt2plane(MomentTensor(*[v / sc for v in mt_use], 0))
    return (p.strike, p.dip, p.rake), tuple(aux_plane(p.strike, p.dip, p.rake))


PRIORITY = ["Mww", "Mwr", "Mw"]          # USGS Mww, then USGS Mwr, then SCSN's moment tensor (TMTS, type Mw)


def moment_tensors(pos, csv=HERE / "moment_tensors.csv"):
    """One moment tensor per event (USGS Mww, then USGS Mwr, then SCSN TMTS), its best double couple (the posted
    nodal plane 1, or computed from the tensor where none is posted), and the event's relocated position."""
    m = pd.read_csv(csv)
    m["rank"] = [PRIORITY.index(t) for t in m.magnitude_type]
    m = m.sort_values(["event", "rank"]).drop_duplicates("event").drop(columns="rank")
    rows = []
    for r in m.itertuples():
        if pd.notna(r.np1_strike):
            sdr = (r.np1_strike, r.np1_dip, r.np1_rake)
        else:
            sdr = tuple(round(v, 1) for v in planes_of_tensor([r.mrr, r.mtt, r.mpp, r.mrt, r.mrp, r.mtp])[0])
        p = pos[pos.event == r.event].iloc[0]
        rows.append(dict(event=r.event, source=r.source, solution=f"USGS {r.magnitude_type}" if r.source == "us" else "SCSN TMTS",
                         magnitude=float(p.magnitude), strike=float(sdr[0]), dip=float(sdr[1]),
                         rake=float(sdr[2]), kagan_to_mainshock_usgs_mww=round(kagan(sdr, USGS_MWW_1), 1),
                         east=p.east, north=p.north, down=p.down))
    return pd.DataFrame(rows).sort_values("magnitude", ascending=False).reset_index(drop=True)
