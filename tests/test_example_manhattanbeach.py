"""Offline tests of the Manhattan Beach 2026 example: its frozen inputs and its geometry. `pytest -q tests`."""
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

EX = Path(__file__).resolve().parents[1] / "examples" / "manhattanbeach2026"
_spec = importlib.util.spec_from_file_location("mb_geometry", EX / "geometry.py")
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)


def test_frozen_inputs_match_their_request_records():
    for name in ("comcat_sequence", "comcat_sequence_b", "comcat_sequence_c", "moment_tensors"):
        req = json.load(open(EX / f"{name}.request.json"))
        assert hashlib.sha256((EX / f"{name}.csv").read_bytes()).hexdigest() == req["sha256"], name
    cat = pd.read_csv(EX / "comcat_sequence.csv")
    assert len(cat) == 85 and (cat.id == G.MAINSHOCK).sum() == 1
    b = pd.read_csv(EX / "comcat_sequence_b.csv")
    assert len(b) == 116 and set(cat.id) <= set(b.id)                      # snapshot B holds A (augmentation is additive)
    c = pd.read_csv(EX / "comcat_sequence_c.csv")
    assert len(c) == 164 and set(b.id) - set(c.id) == {"ci41582360"}       # ComCat deleted one event of B; the run keeps it
    m = pd.read_csv(EX / "moment_tensors.csv")
    assert len(m) == 11 and m.event.nunique() == 6 and set(m.event) <= set(c.id)


def test_plane_coordinates_round_trip_and_hanging_wall_sign():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(50, 3))
    for s, d, _ in (G.USGS_MWW_1, G.USGS_MWW_2):
        a, u, o = G.on_plane(X, s, d)
        assert np.allclose(G.from_plane(a, u, o, s, d), X)
        assert G.on_plane(np.array([[0.0, 0.0, -1.0]]), s, d)[2][0] > 0      # straight above: hanging wall
        assert G.on_plane(np.array([[0.0, 0.0, -1.0]]), s, d)[1][0] > 0      # and up-dip


def test_section_beachball_shows_the_plane_containing_the_view_at_its_dip():
    """Across a plane's strike, that plane contains the viewing direction: in the rotated frame it must be vertical,
    and its trace must run right and down at the plane's dip."""
    for s, d, r in (G.USGS_MWW_1, G.USGS_MWW_2):
        p1, p2 = G.planes_of_tensor(G.section_view((s, d, r), s + 90))
        vert = min((p1, p2), key=lambda p: abs(90 - p[1]))
        assert abs(vert[1] - 90) < 0.01
        err = abs(vert[0] % 180 - (90 + d) % 180)
        assert min(err, 180 - err) < 0.01
    # map view (right = east, up = north) gives back the posted planes
    mp = G.planes_of_tensor(G.ned_to_use(G.view_tensor(G.USGS_MWW_1, G.horiz_ned(90), G.horiz_ned(0))))
    assert min(G.kagan(mp[0], G.USGS_MWW_1), G.kagan(mp[1], G.USGS_MWW_1)) < 0.01


def test_moment_tensor_table_and_tensor_planes():
    m = pd.read_csv(EX / "moment_tensors.csv")
    mww = m[m.magnitude_type == "Mww"].iloc[0]
    t = G.planes_of_tensor([mww.mrr, mww.mtt, mww.mpp, mww.mrt, mww.mrp, mww.mtp])
    # the best double couple of USGS's own tensor is within a few degrees of its posted planes
    assert min(G.kagan(t[0], G.USGS_MWW_1), G.kagan(t[1], G.USGS_MWW_1)) < 5
    tm = m[(m.event == G.MAINSHOCK) & (m.source == "ci")].iloc[0]
    st, dp, rk = G.planes_of_tensor([tm.mrr, tm.mtt, tm.mpp, tm.mrt, tm.mrp, tm.mtp])[0]
    assert min(G.kagan((st, dp, rk), (95.0, 45.8, 61.6)), G.kagan((st, dp, rk), (312.9, 50.9, 116.1))) < 0.5
    assert round(float(G.crack_radius_km(5.01)), 2) == 1.82


_pspec = importlib.util.spec_from_file_location("mb_planes", EX / "planes.py")
import sys as _sys                                                          # noqa: E402
_sys.modules.setdefault("geometry", G)                                     # planes.py imports geometry
PL = importlib.util.module_from_spec(_pspec)
_pspec.loader.exec_module(PL)


def _cloud(rng, planes, n=60, noise=0.05):
    pts = []
    for (s, d), c in planes:
        st, up, nn = G.plane_basis(s, d)
        a, u = rng.uniform(-1.5, 1.5, n), rng.uniform(-1.0, 1.0, n)
        pts.append(np.asarray(c) + np.outer(a, st) + np.outer(u, up) + np.outer(rng.normal(0, noise, n), nn))
    return np.vstack(pts)


def test_plane_test_finds_two_crossing_planes_and_not_one():
    rng = np.random.default_rng(3)
    two = _cloud(rng, [((106, 48), (0, 0, 0)), ((303, 43), (0.3, 0.2, 0))])
    r = PL.plane_test(two, np.random.default_rng(1), nboot=20)[0]
    assert r["verdict"] == "conjugate planes" and r["rms_ratio"] < 0.5
    assert np.allclose(sorted(p["dip"] for p in r["two_planes"]), [43.21, 48.07], atol=3)   # 50 m of scatter
    a = r["two_planes"][0]["angle_to"]                                     # plane A: the one nearer USGS Mww plane 1
    assert a["plane 1 (106/48)"] < a["plane 2 (303/43)"]
    one = _cloud(rng, [((303, 43), (0, 0, 0))], n=120, noise=0.25)
    assert PL.plane_test(one, np.random.default_rng(1), nboot=20)[0]["verdict"] == "one plane (or an unresolved volume)"


def test_intersection_line_of_two_planes():
    fit = lambda s, d: (np.zeros(3), G.normal_of(s, d))
    L, x0 = PL.intersection((None, None, [fit(106.2, 48.07), fit(303.29, 43.21)]))
    tr, pl = PL.trend_plunge(L)
    assert np.allclose(x0, 0, atol=1e-9) and pl < 15 and (abs(tr - 117) < 15 or abs(tr - 297) < 15)
    assert L[0] >= 0                                                       # views look along the line toward the east
