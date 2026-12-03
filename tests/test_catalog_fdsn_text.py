"""Offline tests: catalogs in an FDSN event service's text format (SED's), and the pick service chosen from their ids.
`pytest -q tests`."""
import io

import pandas as pd

import pqglobal  # noqa: F401  (sets the PocketQuake paths)
from pqglobal import catalog as catmod
from pqglobal import network_picks

# Three lines as SED's service (eida.ethz.ch, format=text) returns them; the last two share a UTC second.
SED_TEXT = """#EventID|Time|Latitude|Longitude|Depth/km|Author|Catalog|Contributor|ContributorID|MagType|Magnitude|MagAuthor|EventLocationName|EventType
smi:ch.ethz.sed/sc25a/Event/2026uxrysn|2026-10-22T08:45:29.689937|46.293|7.176|5.318|toni@sc25ag||SED|smi:ch.ethz.sed/sc25a/Event/2026uxrysn|MLhc|3.544|toni@sc25ag|Les Diablerets VD|earthquake
smi:ch.ethz.sed/sc25a/Event/2026uxsaaa|2026-10-22T09:00:01.100000|46.291|7.175|4.9|toni@sc25ag||SED|smi:ch.ethz.sed/sc25a/Event/2026uxsaaa|MLhc|0.9|toni@sc25ag|Les Diablerets VD|earthquake
smi:ch.ethz.sed/sc25a/Event/2026uxsaab|2026-10-22T09:00:01.900000|46.292|7.177|5.1|toni@sc25ag||SED|smi:ch.ethz.sed/sc25a/Event/2026uxsaab|MLhc|1.4|toni@sc25ag|Les Diablerets VD|earthquake
"""


def _write(tmp_path, text, name="cat.txt"):
    f = tmp_path / name
    f.write_text(text)
    return str(f)


def test_fdsn_text_catalog_is_read(tmp_path):
    df = catmod.read_catalog_file(_write(tmp_path, SED_TEXT))
    assert list(df.columns) == catmod.COLUMNS
    assert len(df) == 3
    r = df.iloc[0]
    assert r.source_id == "smi:ch.ethz.sed/sc25a/Event/2026uxrysn"
    assert r.time.startswith("2026-10-22T08:45:29.68") and r.time.endswith("Z")       # UTC
    assert (r.latitude, r.longitude, r.depth, r.magnitude, r.mag_type) == (46.293, 7.176, 5.318, 3.544, "MLhc")


def test_same_second_rule_applies_to_fdsn_text(tmp_path):
    df = catmod.read_catalog_file(_write(tmp_path, SED_TEXT))
    out = tmp_path / "event_catalog.csv"
    assert catmod.write(df, str(out)) == {"kept": 2, "dropped": 1}
    kept = pd.read_csv(out)
    assert "smi:ch.ethz.sed/sc25a/Event/2026uxsaab" in set(kept.source_id)           # the larger of the pair


def test_comcat_csv_still_read(tmp_path):
    comcat = ("time,latitude,longitude,depth,mag,magType,id\n"
              "2026-11-20T06:49:16.340Z,36.6072,-121.2083,6.5,4.98,mw,nc75468702\n")
    df = catmod.read_catalog_file(_write(tmp_path, comcat, "comcat.csv"))
    assert df.iloc[0].source_id == "nc75468702" and df.iloc[0].magnitude == 4.98


def test_pick_service_from_ids():
    sed = pd.DataFrame({"source_id": ["smi:ch.ethz.sed/sc25a/Event/2026uxrysn", "smi:ch.ethz.sed/sc25a/Event/2026xhfzyz"]})
    assert network_picks.service_for(sed) == "ETH"
    assert network_picks.service_for(pd.DataFrame({"source_id": ["nc75468702", "nc75468710"]})) == "NCEDC"
    assert network_picks.service_for(pd.DataFrame({"source_id": ["ci41581136"]})) == "SCEDC"
    assert network_picks.service_for(pd.DataFrame({"source_id": ["smi:org.example/Event/1"]})) is None


def test_sed_ids_match_their_picks_by_the_whole_id():
    # SED ids end in letters: the id-number match falls back to the whole id, on both sides
    eid = "smi:ch.ethz.sed/sc25a/Event/2026uxrysn"
    assert network_picks._num(eid) == eid


def test_magnitude_label_names_the_catalog(tmp_path):
    from pqglobal import run
    sed = catmod.read_catalog_file(_write(tmp_path, SED_TEXT))
    assert run.magnitude_label(sed) == "SED magnitude (MLhc)"
    comcat = pd.DataFrame({"source_id": ["nc75468702"], "mag_type": ["mw"]})
    assert run.magnitude_label(comcat) == "USGS ComCat magnitude"


def test_routing_services_get_a_routing_client():
    from obspy.clients.fdsn import Client
    from obspy.clients.fdsn.routing.routing_client import BaseRoutingClient
    from pqglobal.fdsnbulk import client
    assert isinstance(client("eida-routing"), BaseRoutingClient)          # built without a network call
    assert not isinstance(client("eida-routing"), Client)
