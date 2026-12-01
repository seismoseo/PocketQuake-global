"""Offline tests of the relocated catalogs shipped with the examples. `pytest -q tests`."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

EX = Path(__file__).resolve().parents[1] / "examples"
COLUMNS = ["event", "time", "magnitude", "magnitude_type", "comcat_latitude", "comcat_longitude", "comcat_depth_km",
           "hypoinverse_time", "hypoinverse_latitude", "hypoinverse_longitude", "hypoinverse_depth_km", "hypoinverse_rms_s",
           "dtct_time", "dtct_latitude", "dtct_longitude", "dtct_depth_km", "dtct_err95_east_m", "dtct_err95_north_m",
           "dtct_err95_depth_m", "dtcc_time", "dtcc_latitude", "dtcc_longitude", "dtcc_depth_km", "dtcc_err95_east_m",
           "dtcc_err95_north_m", "dtcc_err95_depth_m"]


@pytest.mark.parametrize("name, catalog, counts", [
    ("pinnacles2026", "comcat_sequence.csv", (176, 176, 163, 172)),
    ("manhattanbeach2026", "comcat_sequence_b.csv", (116, 116, 112, 111)),
    ("redwoodvalley2026", "comcat_sequence.csv", (381, 380, 335, 359)),
])
def test_relocated_catalog(name, catalog, counts):
    f = pd.read_csv(EX / name / f"{name}_relocated.csv")
    c = pd.read_csv(EX / name / catalog)
    assert list(f.columns) == COLUMNS
    assert sorted(f.event) == sorted(c.id)                          # one row per ComCat event
    n = (len(f), f.hypoinverse_latitude.notna().sum(), f.dtct_latitude.notna().sum(), f.dtcc_latitude.notna().sum())
    assert n == counts
    # relocations stay near ComCat's epicenters (km) and carry their errors
    r = f.dropna(subset=["dtcc_latitude"])
    dx = (r.dtcc_longitude - r.comcat_longitude) * 111.195 * np.cos(np.radians(r.comcat_latitude))
    dy = (r.dtcc_latitude - r.comcat_latitude) * 111.195
    # errors are blank only where none of the bootstrap replicas relocated the event (Redwood Valley: 1 of 359)
    has_err = r[["dtcc_err95_east_m", "dtcc_err95_north_m", "dtcc_err95_depth_m"]].notna().all(axis=1)
    assert np.hypot(dx, dy).median() < 5 and has_err.mean() >= 0.99
