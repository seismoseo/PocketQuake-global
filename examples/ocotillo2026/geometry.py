"""Geometry for the Ocotillo 2026 example: positions from the relocated hypocenter of the ML 3.64, the three bursts,
the nodal planes of the ML 3.61, ML 3.64 and ML 3.77, plane coordinates, faulting style, and mechanisms drawn in map
view or in a vertical section.

Frame: east, north, down (km) from the relocated hypocenter (HypoDD dt.cc) of the ML 3.64 of 1 December 2026.
Plane coordinates of a plane (strike, dip) through a point: along = toward the strike, downdip = down the dip,
off = distance from the plane, positive on the hanging-wall side (toward the upward normal).
Relocations are matched to the catalog events by HypoDD's event id through the HYPOINVERSE phase file.
"""
from __future__ import annotations

import glob
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
KCR = REPO / "external" / "PocketQuake" / "external" / "korea-cluster-relocation"
NAME = "ocotillo2026a"
RUN_DIR = KCR / "pipeline" / "runs" / NAME
WORK = REPO / "work" / NAME
ML361 = "ci41580392"                     # ML 3.61, 2026-11-26 07:20:40 UTC
ML364 = "ci41584152"                     # ML 3.64, 2026-12-01 22:52:56 UTC, 5.6 days later: the origin of the frame
ML377 = "ci41584856"                     # ML 3.77, 2026-12-03 20:22:24 UTC, 1.9 days later: the largest event
BIG = {ML361: "ML 3.61", ML364: "ML 3.64", ML377: "ML 3.77"}
# SCSN's automatic first-motion solutions (ComCat, scsn_mechanisms.csv) of the three events: both nodal planes
PLANES = {"NE plane": (40.0, 89.0, -1.0), "NW plane": (130.0, 89.0, -179.0)}            # of the ML 3.64
ML361_PLANES = {"NE plane": (56.0, 84.0, -8.0), "NW plane": (147.0, 82.0, -174.0)}      # of the ML 3.61
ML377_PLANES = {"NE plane": (45.0, 84.0, -2.0), "NW plane": (135.0, 88.0, -174.0)}      # of the ML 3.77
SCSN_FM = PLANES["NE plane"]
SEED = 20261204
RELOC_COLS = ["id", "lat", "lon", "depth", "x", "y", "z", "ex", "ey", "ez", "yr", "mo", "dy", "hr", "mi",
              "sc", "mag", "nccp", "nccs", "nctp", "ncts", "rcc", "rct", "cid"]
# the three bursts, by catalog time (UTC): burst 1, 26-28 November (the ML 3.61 and the events around it); burst 2,
# the ML 3.64 until the ML 3.77; burst 3, the ML 3.77 and after. The rest (two events on 8 November, one on 1 December
# 3.5 km to the north-west) is 'other'
NOV = (pd.Timestamp("2026-11-26"), pd.Timestamp("2026-11-29"))
BURST2_START, BURST3_START = pd.Timestamp("2026-12-01 22:52:56"), pd.Timestamp("2026-12-03 20:22:24")
BURSTS = ("burst 1", "burst 2", "burst 3")
BURST_EVENT = {"burst 1": ML361, "burst 2": ML364, "burst 3": ML377}


# ---------------------------------------------------------------- run folders
def run_path(run_dir, kind):
    """A file or folder of a run, in the pipeline's layout (1.HypoInv, 2.HypoDD, 3.FocalMech) or in an archived copy
    (hypoinverse, hypodd, focal_mechanism)."""
    run = Path(run_dir)
    alt = {"1.HypoInv": "hypoinverse", "2.HypoDD": "hypodd", "3.FocalMech": "focal_mechanism"}
    head, *rest = kind.split("/")
    for h in (head, alt.get(head, head)):
        p = run.joinpath(h, *rest)
        if glob.glob(str(p)):
            return Path(glob.glob(str(p))[0])
    raise FileNotFoundError(f"{kind} not found under {run}")


# ---------------------------------------------------------------- positions
def enu(lat, lon, dep, lat0, lon0):
    """East, north (km) from (lat0, lon0), and depth (km, down)."""
    return np.c_[(np.asarray(lon) - lon0) * 111.195 * np.cos(np.radians(lat0)),
                 (np.asarray(lat) - lat0) * 111.195, np.asarray(dep, float)]


def cuspid_map(run_dir, cat):
    """HypoDD event id (cuspid) -> ComCat id, through the HYPOINVERSE phase file."""
    from pqglobal.waveforms import event_id
    eid2src = dict(zip([event_id(t) for t in cat.time], cat.source_id))
    cusp, cur = {}, None
    for ln in open(run_path(run_dir, "1.HypoInv/PHS/*.phs")):
        if ln[:2] == "20" and len(ln.rstrip()) <= 40:
            cur = ln[:14]
        elif ln.startswith(" " * 66):
            cusp[int(ln.strip())] = eid2src[cur]
    return cusp


def reloc(run_dir, cat, branch="02.dt.cc"):
    """A HypoDD relocation, one row per event, with the ComCat id (event) and ComCat's origin time (time)."""
    r = pd.read_csv(run_path(run_dir, f"2.HypoDD/{branch}/hypoDD.reloc"), sep=r"\s+", header=None, names=RELOC_COLS)
    cusp = cuspid_map(run_dir, cat)
    r["event"] = [cusp[int(i)] for i in r.id]
    r["time"] = r.event.map(dict(zip(cat.source_id, pd.to_datetime(cat.time).dt.tz_localize(None)))).values
    return r


def burst(t):
    """'burst 1' (26-28 November), 'burst 2' (the ML 3.64 until the ML 3.77), 'burst 3' (the ML 3.77 and after) or
    'other', by catalog time."""
    t = pd.Timestamp(t)
    return ("burst 3" if t >= BURST3_START else "burst 2" if t >= BURST2_START
            else "burst 1" if NOV[0] <= t < NOV[1] else "other")


def positions(run_dir=RUN_DIR, work=WORK):
    """The dt.cc relocation in km from the ML 3.64's relocated hypocenter, with catalog time and magnitude, the burst,
    days after the ML 3.64, the 95 % bootstrap errors (m), whether the event has cross-correlation data, and the
    coordinates on each of the ML 3.64's nodal planes."""
    work = Path(work)
    cat = pd.read_csv(work / "event_catalog.csv")
    cc = reloc(run_dir, cat)
    i = int(np.flatnonzero(cc.event.values == ML364)[0])
    X = enu(cc.lat, cc.lon, cc.depth, float(cc.lat[i]), float(cc.lon[i]))
    X -= X[i]
    c = cat.set_index("source_id")
    t0 = pd.Timestamp(c.loc[ML364, "time"]).tz_localize(None)
    d = pd.DataFrame(X, columns=["east", "north", "down"])
    d["event"], d["lat"], d["lon"], d["depth"] = cc.event.values, cc.lat.values, cc.lon.values, cc.depth.values
    d["time"] = cc.time.values
    d["days"] = (pd.to_datetime(d.time) - t0).dt.total_seconds() / 86400
    d["magnitude"] = c.loc[d.event, "magnitude"].values
    d["burst"] = [burst(t) for t in d.time]
    d["cc_data"] = (cc.nccp + cc.nccs).values > 0
    be = pd.read_csv(run_path(run_dir, "2.HypoDD/02.dt.cc/bootstrap_errors.csv"), comment="#")
    cusp = cuspid_map(run_dir, cat)
    be["event"] = [cusp[int(k)] for k in be.id]
    be = be.set_index("event")
    for k in ("ex95", "ey95", "ez95"):
        d[k] = [float(be.loc[e, k]) if e in be.index else np.nan for e in d.event]
    for name, sdr in PLANES.items():
        k = name.split()[0]
        d[f"{k}_along"], d[f"{k}_downdip"], d[f"{k}_off"] = on_plane(X, *sdr[:2])
    d.attrs["hypocenter"] = dict(lat=float(cc.lat[i]), lon=float(cc.lon[i]), depth_km=float(cc.depth[i]))
    return d


def bootstrap_positions(run_dir, cat):
    """The dt.cc bootstrap replicas: {ComCat id: array (replica, east/north/down) in km}. The pipeline stores each
    event's replicas in replica order, shifted by each replica's median offset from the solution (HypoDD's local
    frame, metres). Replicas pair up across events only when every event has the same number of them, which is
    checked here."""
    data = np.load(run_path(run_dir, "2.HypoDD/02.dt.cc/bootstrap_samples.npz"))["data"]
    cusp = cuspid_map(run_dir, cat)
    out = {}
    for k in np.unique(data[:, 0]):
        out[cusp[int(k)]] = data[data[:, 0] == k, 1:4] / 1e3
    n = {len(v) for v in out.values()}
    if len(n) != 1:
        raise ValueError(f"bootstrap replicas differ in number between events ({sorted(n)}): they cannot be paired")
    return out


# ---------------------------------------------------------------- planes
def plane_basis(strike, dip):
    """Unit vectors (east, north, down): along strike, down dip, and the upward normal (hanging-wall side)."""
    s, d = np.radians(strike), np.radians(dip)
    st = np.array([np.sin(s), np.cos(s), 0.0])
    dd = np.array([np.cos(d) * np.sin(s + np.pi / 2), np.cos(d) * np.cos(s + np.pi / 2), np.sin(d)])
    n = np.cross(st, dd)
    return st, dd, (-n if n[2] > 0 else n)


def on_plane(X, strike, dip):
    """(along, downdip, off) of points X (east, north, down) relative to a plane through the origin."""
    st, dd, n = plane_basis(strike, dip)
    X = np.asarray(X, float)
    return X @ st, X @ dd, X @ n


def plane_of(P):
    """Best plane through points (east, north, down): strike, dip (right-hand rule), upward normal."""
    c = P - P.mean(0)
    n = np.linalg.svd(c, full_matrices=False)[2][2]
    n = -n if n[2] > 0 else n
    dip = float(np.degrees(np.arccos(abs(n[2]))))
    return (float(np.degrees(np.arctan2(n[0], n[1]))) - 90) % 360, dip, n


def angle_between_planes(n1, n2):
    return float(np.degrees(np.arccos(min(1.0, abs(float(np.asarray(n1) @ np.asarray(n2)))))))


def qfaults(path=HERE / "usgs_qfaults.geojson"):
    """The USGS Quaternary fault traces: (is the Elsinore fault zone's Coyote Mountain section, array of lon, lat)."""
    import json
    out = []
    for f in json.load(open(path))["features"]:
        geo, p = f["geometry"], f["properties"]
        cm = p.get("fault_name") == "Elsinore fault zone" and "Coyote Mountain" in str(p.get("section_name"))
        for ln in (geo["coordinates"] if geo["type"] == "MultiLineString" else [geo["coordinates"]]):
            out.append((cm, np.array(ln)[:, :2]))
    return out


def nearest_trace(lat, lon):
    """The nearest point of the Coyote Mountain section's traces to (lat, lon): distance (km), its azimuth from
    (lat, lon) (deg), and the local strike of the trace there (deg, 0-180)."""
    kx = 111.195 * np.cos(np.radians(lat))
    best = None
    for cm, xy in qfaults():
        if not cm:
            continue
        P = np.c_[(xy[:, 0] - lon) * kx, (xy[:, 1] - lat) * 111.195]
        for a, b in zip(P[:-1], P[1:]):
            ab = b - a
            t = 0.0 if not ab.any() else float(np.clip(-(a @ ab) / (ab @ ab), 0, 1))
            q = a + t * ab
            d = float(np.hypot(*q))
            if best is None or d < best[0]:
                best = (d, float(np.degrees(np.arctan2(q[0], q[1])) % 360), float(np.degrees(np.arctan2(ab[0], ab[1])) % 180))
    return best


# ---------------------------------------------------------------- mechanisms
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


def style(sdr):
    """Faulting style from the P, T, B plunges (Frohlich 1992): strike-slip if B >= 60, normal if P >= 60, reverse if
    T >= 50, else oblique."""
    s, d, r = np.radians(sdr)
    n = np.array([-np.sin(d) * np.sin(s), np.sin(d) * np.cos(s), -np.cos(d)])
    u = np.array([np.cos(r) * np.cos(s) + np.cos(d) * np.sin(r) * np.sin(s),
                  np.cos(r) * np.sin(s) - np.cos(d) * np.sin(r) * np.cos(s), -np.sin(d) * np.sin(r)])
    pl = lambda v: float(np.degrees(np.arcsin(min(1.0, abs(v[2])))))
    p, t, b = pl((n - u) / np.sqrt(2)), pl((n + u) / np.sqrt(2)), pl(np.cross(n, u))
    return "strike-slip" if b >= 60 else "normal" if p >= 60 else "reverse" if t >= 50 else "oblique"


def dc_tensor_ned(sdr):
    """Unit double-couple moment tensor in (north, east, down), Aki & Richards."""
    s, d, r = np.radians(sdr)
    n = np.array([-np.sin(d) * np.sin(s), np.sin(d) * np.cos(s), -np.cos(d)])
    u = np.array([np.cos(r) * np.cos(s) + np.cos(d) * np.sin(r) * np.sin(s),
                  np.cos(r) * np.sin(s) - np.cos(d) * np.sin(r) * np.cos(s), -np.sin(d) * np.sin(r)])
    return np.outer(u, n) + np.outer(n, u)


def ned_to_use(M):
    """(north, east, down) tensor -> ObsPy's [mrr, mtt, mpp, mrt, mrp, mtp] (up, south, east)."""
    return [M[2, 2], M[0, 0], M[1, 1], M[0, 2], -M[1, 2], -M[0, 1]]


def section_view(sdr, right_az):
    """Beachball ([mrr, ...]) for a vertical section whose screen-right points to azimuth right_az and screen-up is up:
    the hemisphere behind the screen as the viewer sees it."""
    a = np.radians(right_az)
    right, up = np.array([np.cos(a), np.sin(a), 0.0]), np.array([0.0, 0.0, -1.0])
    R = np.vstack([up, right, np.cross(up, right)])
    return ned_to_use(R @ dc_tensor_ned(sdr) @ R.T)


def mechanisms(run_dir=RUN_DIR, work=WORK):
    """SKHASH's preferred mechanism per event, with the ComCat id and 'reliable' (quality A or B, one solution)."""
    from pqglobal.waveforms import event_id
    cat = pd.read_csv(Path(work) / "event_catalog.csv")
    fm = pd.read_csv(run_path(run_dir, "3.FocalMech/*/mechanisms.csv"), dtype={"event_id": str}).drop_duplicates("event_id")
    fm["event"] = fm.event_id.map(dict(zip([event_id(t) for t in cat.time], cat.source_id)))
    fm["reliable"] = fm.quality.isin(["A", "B"]) & ~fm.mult_solution_flag.astype(bool)
    return fm


def scsn_mechanisms(path=HERE / "scsn_mechanisms.csv"):
    """SCSN's automatic first-motion solutions posted in ComCat, indexed by ComCat id."""
    s = pd.read_csv(path)
    return s[s.np1_strike.notna()].drop_duplicates("event").set_index("event")
