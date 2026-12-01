# How it works

A run has four stages. The first three are PocketQuake-global's own: they turn a catalog into a station set, using
FDSN web services. The fourth hands the catalog, the stations and a waveform downloader to PocketQuake's relocation
pipeline.

```text
1. catalog    USGS ComCat (CSV export or query, UTC)                 -> <work>/event_catalog.csv
2. picks      the network's own phase picks for those events          -> <work>/network_picks.csv
              (FDSN event service)
3. stations   the stations the network picked, within a radius,       -> <work>/station_table/
              with a three-component sensor at >= 100 samples/s
4. run        waveforms (FDSN dataselect) -> picking (PhaseNet+) -> HYPOINVERSE -> HypoDD (catalog
              differences) -> cross-correlation -> HypoDD (cross-correlation) -> SKHASH -> bootstrap
              errors -> results notebook -> PDF summary
```

**Look before you download.** Stages 1–3 run even without `--apply`; they only query the data centre, and they are
reused on a rerun. Stage 4 runs only with `--apply`. Without it the command prints the cluster it would build.
`--stop-after stations` stops after stage 3, so you can check the station set first.

## 1. The catalog

The input is a list of earthquakes from USGS ComCat: either a CSV export (`--catalog-csv`) or a query by box and
time (`--usgs-box`, `--start`, `--end`, optional `--minmag`). Times are UTC.

The pipeline names each event's waveform folder by its origin second (`YYYYMMDDHHMMSS`). Two events in the same UTC
second would share a folder, so the smaller of the two is dropped and listed in `event_catalog.dropped.csv`.

`--largest N` keeps the N largest events, for a quick test. Details: [Catalogs and data centres](data.md).

## 2. The network's picks

The package asks the network that located the events for its phase picks, through the network's FDSN event service.
It uses only the picks of the network's preferred solution. The service is chosen from the ComCat ids: NCEDC for
Northern California (`nc`, `bk`), SCEDC for Southern California (`ci`); `--picks-service` names another.

These picks serve two purposes:

- **they choose the stations** (stage 3): a station is used only if the network itself picked it for these events;
- **they check the automatic picks**: every run compares PhaseNet+ with the network's analyst picks.

They are fetched one UTC day at a time and cached, so a rerun fetches only the missing days.

## 3. The stations

A station is used when:

- the network picked one of its sensors for the catalog's events;
- that sensor lies within `--radius-km` (60 km) of the catalog's centroid;
- it has three components at `--min-sps` (100 samples/s) or more.

Any sensor type counts: broadband, short-period, borehole or accelerometer. One sensor per station is kept, in the
order broadband, short-period, borehole, accelerometer. Vertical-only sensors are left out, because the picker needs
three components.

`station_table/sensors.csv` lists every picked sensor within the radius, with its verdict: used, or why not.
`inventory.xml` holds the response-level metadata of the used sensors, which the waveform step needs.

## 4. The run

### Waveforms

For every event and station, the window from 240 s before the origin to 360 s after it is downloaded from the FDSN
dataselect service (`--data-service`, default NCEDC). Each record is:

- **divided by its signed sensitivity**, so a channel wired with negative gain keeps the right polarity;
- **rotated to vertical, north and east** with the metadata's azimuth and dip, so borehole channels named 1/2/3,
  misoriented horizontals and downward-pointing verticals all come out as ground motion up, north and east;
- **written as SAC**, with station and event coordinates, at its own sampling rate.

Each event is built in a staging folder and moved in place when complete. A rerun skips finished events and redoes
interrupted ones.

### Picking

PhaseNet+ (through EQNet) picks P and S on every record and gives each P pick a first-motion polarity and an
amplitude. Records above 100 samples/s are low-pass filtered (zero phase) before they are resampled for the picker,
so no high-frequency energy folds onto the onsets.

### Absolute locations: HYPOINVERSE

HYPOINVERSE-2000 locates every event from the PhaseNet+ picks, in the velocity model you choose
([Velocity models](velocity-models.md)). Picks are weighted by the picker's probability.

### Relative relocation: HypoDD, twice

1. **From catalog differential times (dt.ct).** `ph2dt` pairs nearby events, and HypoDD relocates them from the
   differences of their pick times.
2. **From waveform cross-correlation (dt.cc).** Every pair of events is cross-correlated at every common station, on
   the GPU. P is measured on the vertical component, S on the horizontals. HypoDD then relocates the events from the
   catalog and cross-correlation differences together. This is the relocation the figures use.

**The onset window.** By default the cross-correlation uses ±0.5 s around the pick, filtered 5–20 Hz. Every pair
that includes an event of magnitude ≥ `--onset-mag` (2.0) is cross-correlated on the onset only: ±0.05 s, 1–40 Hz.
The larger events are then placed by where their rupture started, not by their longer, more complex waveforms. The
largest event is treated as the mainshock, and a second file without it is written (`dt.cc_0.7_combined_no_main`).
`--onset-mag none` turns this off.

### Focal mechanisms: SKHASH

SKHASH computes double-couple mechanisms from the PhaseNet+ polarities and S/P amplitude ratios, with takeoff angles
from the velocity model. It grades each mechanism A to D; an azimuthal gap over 90° always gives D.

### Error bars: the bootstrap

Each relocation is repeated on 1,000 resampled copies of its differential-time data, with the inversion held fixed.
The spread of each event over the copies gives its 95 % error in east, north and depth. These are relative errors:
they do not include velocity-model or station-geometry errors.

### The results notebook and the PDF summary

The pipeline writes an executed notebook, `03_results_<name>.ipynb`, and a beamer PDF summary of the run. See
[Outputs](outputs.md).

## Where results land

| what | where |
|---|---|
| stages 1–3: catalog, network picks, station table | `--work` (e.g. `work/<name>/`) |
| the cluster's source folder: waveforms, station files | `external/PocketQuake/external/korea-cluster-relocation/<Region>_cluster/` |
| the run: picks, HYPOINVERSE, HypoDD, SKHASH, the PDF summary | `external/PocketQuake/external/korea-cluster-relocation/pipeline/runs/<name>/` |
| the results notebook | `external/PocketQuake/external/korea-cluster-relocation/pipeline/notebooks/03_results_<name>.ipynb` |

`--name` is the cluster's name, a lower-case slug; `--region` is its display name, which also prefixes the source
folder.

!!! warning "A run writes inside the submodule"
    Keep the clone on a disk with room for it: the cross-correlation trace cache alone can take over 150 GB
    ([Installation](install.md#7-disk)).
