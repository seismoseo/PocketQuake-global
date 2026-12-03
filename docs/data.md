# Catalogs and data centres

PocketQuake-global needs three things from outside: a list of events, the network's own picks for them, and the
stations' metadata and waveforms. All three come from public web services; no account is needed.

## The event list

### A ComCat CSV export

Search for your events on the [USGS earthquake search page](https://earthquake.usgs.gov/earthquakes/search/) and
download the results as CSV, or ask ComCat's FDSN service directly, e.g.

```text
https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&latitude=36.5&longitude=-121.1&maxradiuskm=15&starttime=2026-11-01&endtime=2026-11-27&orderby=time-asc
```

Then pass the file with `--catalog-csv`. The columns used are `time`, `latitude`, `longitude`, `depth`, `mag`,
`magType` and `id` (ComCat's event id, e.g. `nc75468702`).

!!! tip "Freeze your catalog"
    ComCat changes: networks review events, revise magnitudes and delete false ones. Keep the CSV you ran with, with
    the query and the time you retrieved it. The examples keep each export unchanged, with a `.request.json` holding
    the query, the retrieval time and the file's SHA-256.

### An FDSN event service's text export (e.g. SED's)

Other agencies' FDSN event services give their catalogs in the FDSN text format (`format=text`): a header line
`#EventID|Time|Latitude|Longitude|Depth/km|Author|Catalog|Contributor|ContributorID|MagType|Magnitude|...`, then one
`|`-separated line per event. Pass such a file with `--catalog-csv` as well; the package recognizes it by its first
line. For example, the Swiss Seismological Service (SED):

```text
https://eida.ethz.ch/fdsnws/event/1/query?starttime=2026-09-01&latitude=46.2909&longitude=7.1762&maxradius=0.02698&eventtype=earthquake&format=text&orderby=time-asc
```

The event ids are the service's own (SED's: `smi:ch.ethz.sed/sc25a/Event/2026uxrysn`), and they choose the pick
service (below). Times are UTC. The [Les Diablerets example](examples/lesdiablerets2026.md) uses SED's.

### A query by box and time

```bash
--usgs-box 37.75,37.83,-122.01,-121.91 --start 2015-10-01 --end 2015-12-01 [--minmag 1.0]
```

`--usgs-box` is `lat_min,lat_max,lon_min,lon_max`. The raw ComCat answer is kept as `comcat_raw.csv` in `--work`.

### What the package does with it

- **Times are UTC**, as ComCat gives them.
- **Two events in the same UTC second:** the smaller one is dropped and written to `event_catalog.dropped.csv`. The
  pipeline names each event's folder by its origin second, so they would collide.
- **`--largest N`** keeps the N largest events, for a test subset.
- The result is `event_catalog.csv` in `--work`, with columns `time, latitude, longitude, depth, magnitude, mag_type,
  source_id`.

## The network's picks

The network that located the events also picked their P and S arrivals. PocketQuake-global fetches those picks
through the network's FDSN event service (`includearrivals=true`), keeping only the picks of the network's preferred
solution.

| ComCat id prefix | pick service | tested on |
|---|---|---|
| `nc`, `bk` (Northern California) | NCEDC | San Ramon 2015, Pinnacles 2026, Redwood Valley 2026 |
| `ci` (Southern California) | SCEDC | Manhattan Beach 2026 |
| `smi:ch.ethz.sed/` (SED's ids, from an FDSN text export) | ETH (SED's event service) | Les Diablerets 2026 |
| anything else | name one with `--picks-service` | — |

USGS ComCat itself serves no picks over FDSN, so a catalog's picks must come from the network that made it. Each pick
is matched to a catalog event by its id. Picks whose event id does not match fall back to the nearest origin within
2 s and 10 km.

The picks are fetched one UTC day at a time over the catalog's box, and cached per day in `picks_cache/`. The result
is `network_picks.csv`, with the phase, time, onset label (impulsive or emergent), polarity and evaluation mode
(manual or automatic) of each pick.

!!! warning "A network without picks over FDSN"
    The station rule below needs the network's picks. For a catalog whose network serves none, there is no station
    rule yet.

## The stations

### The rule

A station is used when the network picked one of its sensors for the catalog's events, that sensor lies within
`--radius-km` (default 60 km) of the catalog centroid, and it has three components at `--min-sps` (default 100
samples/s) or more.

- **Any sensor type:** broadband (`HH`), short-period (`EH`), borehole (`EP`, `DP`), accelerometer (`HN`, `HL`, …).
- **One sensor per station**, the first of: broadband, short-period, borehole, accelerometer; ties go to the sensor
  with more picks.
- **Vertical-only sensors are left out**, because PhaseNet+ needs three components.
- **Unpicked stations are left out.** The station set is the one the network itself used for these events.

### What it writes

`station_table/` in `--work`:

| file | what |
|---|---|
| `FDSN_station.csv` | network, code, latitude, longitude, elevation of the used stations |
| `sensors.csv` | every picked sensor within the radius, with its verdict: `used`, or why not (`vertical-only`, `two components`, `below 100 sps`, `no orientation`, `no metadata`, `other sensor of a used station`); and every picked sensor whose station the service has no metadata for |
| `inventory.xml` | response-level StationXML of the used sensors |

Read `sensors.csv` before a long run: `--stop-after stations`.

### The data service

Stations, responses and waveforms come from `--data-service`, an FDSN service name as ObsPy knows it. The default
is NCEDC; use SCEDC for Southern California. These two are tested; others should work the same way but have not
been tried. Requests go in bulk (40 sensors at a time, at most two at once), to be
gentle on the data centre.

For Europe, `--data-service eida-routing` asks each network's own EIDA data centre (ETH for the Swiss networks,
RESIF for the French, INGV for the Italian, ...) through ObsPy's routing client; `iris-federator` does the same
through IRIS's federator. The single EIDA federator (`EIDA`) answered "no data" for the Swiss networks' waveforms of
2026 (checked 4 December 2026) while ETH served them. Networks whose data are restricted (e.g. the temporary Swiss
network 9S) give no waveforms; the sensors without data are listed per event in `FDSN.done.json`. Tested on the
[Les Diablerets example](examples/lesdiablerets2026.md).

## The waveforms

For every event and every used sensor:

1. **The window:** from 240 s before the origin to 360 s after it (`--pre`, `--post`).
2. **A sensor whose metadata have no channel at the origin time** (a gap between two channel epochs) is left out of
   that event only, and listed in its `FDSN.done.json`.
3. **One gap-free stretch** shared by the three components (the one that covers the origin, else the longest); a
   sensor whose components share less than 30 s is skipped.
4. **Divided by the signed sensitivity** of each channel, so polarity is right even for negative-gain channels.
5. **Rotated to Z/N/E** with the metadata's azimuth and dip.
6. **Written as SAC** with station and event coordinates, at the native sampling rate.

`--fetch-workers` (2) events are downloaded at a time. A finished event is marked by `FDSN.done.json`, which also
lists the sensors without data; a rerun skips finished events.

!!! note "Very recent events"
    A data centre may not have archived every record of the last hours yet. In the Pinnacles benchmark, the last
    event (8 h before the catalog export) had 21 fewer records in the first download. For a sequence that is still
    going on, rerun later or follow it with [`--augment`](augment.md).
