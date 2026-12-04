# PocketQuake-global

[![Docs](https://readthedocs.org/projects/pocketquake-global/badge/?version=latest)](https://pocketquake-global.readthedocs.io/)

![The November 2026 Pinnacles sequence: the stations by velocity model, and NCSN's catalog against PocketQuake-global's relocation, in map view and along the fault](docs/images/pinnacles2026.png)

*The benchmark: the November 2026 Pinnacles sequence (Mw 4.98, creeping section of the San Andreas
fault). Left: the 42 stations, by the model HYPOINVERSE uses for them, following NCSN: Gabilan for the
Pacific side, Diablo east of the fault. Middle and right: NCSN's catalog (open grey) and
PocketQuake-global's cross-correlation relocation (blue).*

From an earthquake catalog anywhere to relocated hypocenters, focal mechanisms and a summary
notebook. It runs the same chain as [PocketQuake](https://github.com/seismoseo/PocketQuake)
(PhaseNet+ picking → HYPOINVERSE → HypoDD with catalog and cross-correlation data → SKHASH →
results notebook and PDF report), but takes the stations, picks and waveforms from FDSN data
centres through ObsPy instead of the Korean KMA portal. It needs no NECIS account and no browser
automation.

```
USGS ComCat catalog, or an FDSN event service's text export (UTC)
  → the seismic network's own picks for those events        FDSN event service (e.g. NCEDC, SED)
  → the stations it picked, within a radius, that have a
    three-component sensor recording at >= 100 samples/s    FDSN station service
  → event waveforms, origin -240 s .. +360 s, rotated Z/N/E  FDSN dataselect
  → PocketQuake's orchestrator and relocation pipeline
```

PocketQuake (v1.18.1 or later) is a submodule, `external/PocketQuake`, and brings its pipeline
(`korea-cluster-relocation`) with it. PocketQuake-global only adds the FDSN stages and the
global settings.

**Status (v0.3.3).** Benchmark: the 176 events of the November 2026 Pinnacles sequence, end to
end ([Benchmark](#benchmark-the-2026-pinnacles-sequence)). A second example from Southern California
(SCEDC): the November 2026 Manhattan Beach sequence, an offshore thrust recorded from one side
([Second example](#second-example-the-2026-manhattan-beach-sequence)). Also validated on the 30 largest
events of the 2015 San Ramon swarm ([Validation](#validation-san-ramon-2015)). Outside California: the
October 2026 swarm at Les Diablerets in the Swiss Alps, with SED's catalog and picks and EIDA data
([Outside California](#outside-california-the-2026-les-diablerets-swarm-switzerland)).

## Install

```bash
git clone --recurse-submodules https://github.com/seismoseo/PocketQuake-global
cd PocketQuake-global
conda env create -f external/PocketQuake/environment.yml   # PocketQuake's environment, "pocketquake"
conda activate pocketquake
pip install -e .                 # editable: the package finds the pipeline in external/
cp .env.example .env             # then fill in the tool paths (3 below)
```

1. **Environment.** PocketQuake's environment provides ObsPy, the PhaseNet+ picker (EQNet, PyTorch)
   and the notebook tools. Skip the `necis-downloader` and Playwright lines in that file's header: they
   serve PocketQuake's Korean data portals, which PocketQuake-global does not use. Install
   PocketQuake-global in editable mode only; a regular `pip install .` copies the package away from
   its submodules, and `import pqglobal` then reports the submodule as missing.
2. **GPU.** The cross-correlation of all event pairs runs on the GPU through PyTorch, so PyTorch must
   support the card (for example a CUDA 12.8 build for an RTX Blackwell card). Without a usable GPU
   the pipeline falls back to the CPU: the same differential times, but days instead of an hour for
   the benchmark's 15,400 event pairs.
3. **External tools**, built as described in PocketQuake's
   [EXTERNAL_TOOLS.md](https://github.com/seismoseo/PocketQuake/blob/v1.18.0/docs/EXTERNAL_TOOLS.md):

   | tool | for | where |
   |---|---|---|
   | `hyp1.40` (HYPOINVERSE-2000) | absolute locations | on `PATH` |
   | `ph2dt`, `hypoDD`, `ncsn2pha` (HypoDD distribution) | relocation | on `PATH` |
   | EQNet with the PhaseNet+ weights | picking | `EQNET_DIR` in `.env` |
   | SKHASH | focal mechanisms | `SKHASH_DIR` in `.env` |

   PocketQuake's other tools (`mseed2sac`, `bsdtar`, the STP client, the KIGAM key) belong to its
   Korean data sources and are not needed. No data-centre account is needed either. The benchmark
   script also uses `curl`, `unzip` and `sha256sum` (or `shasum`).
4. **Optional.** PyGMT for the benchmark figures (`conda install -c conda-forge pygmt`); pytest for the
   offline tests (`pip install -e '.[test]'`, then `pytest -q tests`: no network, no seismic tools).

On a GPU shared with other jobs, limit the cross-correlation's GPU memory, e.g.
`XCORR_VRAM_FRACTION=0.1 XCORR_VRAM_CAP=0.15` (batches up to 10 % of the free memory, the process up
to 15 % of the card; the differential times do not depend on it).

## Benchmark: the 2026 Pinnacles sequence

The 176 USGS ComCat events within 15 km of the Mw 4.98 mainshock of 20 November 2026
(nc75468702), from 1 to 27 November 2026, on the creeping section of the San Andreas fault near
Pinnacles, California. NCEDC picks, stations and waveforms; NCSN's own Bear Valley velocity setup (two
models across the fault); pairs with an event of M ≥ 2 cross-correlated on the onset. Every input,
and every file of the benchmark, is described in [`examples/pinnacles2026/`](examples/pinnacles2026/README.md).
The relocated catalog of the reference run can be downloaded directly:
[`examples/pinnacles2026/pinnacles2026_relocated.csv`](examples/pinnacles2026/pinnacles2026_relocated.csv) (ComCat,
HYPOINVERSE, HypoDD dt.ct and dt.cc locations with bootstrap errors, one row per event).

**Before you run it**, you need:
- a GPU that PyTorch can use (the reference run: PyTorch 2.11 with CUDA 12.8 on an NVIDIA RTX PRO
  6000 Blackwell, shared with other jobs, with the memory limits of [Install](#install));
- about 170 GB free on the disk that holds the clone, because the pipeline writes inside the nested
  submodule `external/PocketQuake/external/korea-cluster-relocation/`: the trace cache takes 157 GB,
  the waveforms 5 GB and the run folder 5 GB;
- network access to NCEDC (FDSN services, and ncedc.org for NCSN's HYPOINVERSE package);
- about 3 h 40 min on the reference machine (Results table below).

```bash
./examples/pinnacles2026.sh                    # dry run: catalog, NCSN picks, the 42 stations, plan
CORES=6 ./examples/pinnacles2026.sh apply      # download and the whole chain (reference: 6 workers)
python examples/pinnacles2026/check.py         # the numbers below, beside the reference values
python examples/pinnacles2026/figure.py        # the figure at the top (PyGMT)
python examples/pinnacles2026/compare_ddrt.py  # the comparison with LDEO below (PyGMT)
```

Or, after the run, open [`examples/pinnacles2026/pinnacles2026.ipynb`](examples/pinnacles2026/pinnacles2026.ipynb)
from its folder: the numbers and both figures, and the rupture and the foreshocks below, in one notebook
(shown here as executed on the reference run).

**Where the results land.**
- `work/ncsn_hypoinverse/`: NCSN's HYPOINVERSE package, downloaded once and checked against its SHA-256.
- `work/pinnacles2026/`: the first three stages (`event_catalog.csv`, `network_picks.csv`,
  `station_table/`, where `sensors.csv` says why each picked sensor was used or not), and the figures
  of `figure.py` (`pinnacles2026.png`) and `compare_ddrt.py` (`ldeo_ddrt/`, with its numbers).
- In `external/PocketQuake/external/korea-cluster-relocation/`: `Pinnacles2026_cluster/` (waveforms and
  station files), `pipeline/runs/pinnacles2026/` (picks, `1.HypoInv/`, `2.HypoDD/`, `3.FocalMech/`, and
  the PDF report in `summary/`), and the results notebook in `pipeline/notebooks/`.

The images in this README are copies, in `docs/images/`, of the reference run's figures.

**Reading `check.py`.** One line per quantity: its value in your run and in the reference run
([`reference.json`](examples/pinnacles2026/reference.json)). `picks_P` and `picks_S` compare
PhaseNet+ with NCSN's analyst picks; `located` and `mechanisms` count events; `shape_dtcc` and
`shape_ncsn_catalog` describe the line of epicenters (in `mainshock_off_line_m`, positive is
south-west of the line, negative north-east); in `ldeo_ddrt`, a pair of values is
[PocketQuake-global, LDEO]. The reference values come from one run from an empty folder on the
reference machine. Another PyTorch build or GPU can change a few picks, and the numbers with them:
counts by a few events, medians by milliseconds, positions and widths by metres to tens of metres
(see [Known limitations](#known-limitations)).

| | PocketQuake-global v0.3.0 |
|---|---|
| stations | 42 within 60 km (21 accelerometers, 16 broadband, 5 short-period) |
| PhaseNet+ P picks against NCSN's analyst picks | median difference 0.01 s; 94 % within 0.1 s (258 pairs) |
| S picks | median 0.03 s; 91 % within 0.1 s (75 pairs) |
| located | 176 / 176 (HYPOINVERSE, median RMS 0.19 s); 163 (HypoDD dt.ct); 172 (HypoDD dt.cc) |
| focal mechanisms (SKHASH) | 175; 77 of quality A or B; the mainshock 17° (Kagan angle) from the NC moment tensor |
| run time (GPU) | 3 h 37 min end to end: waveform download ~30 min, picking 26 min, cross-correlation 61 min, bootstrap error bars for the notebook 74 min |

What the relocation adds, along the line of epicenters within 6 km of the mainshock:

| | NCSN catalog | PocketQuake-global (dt.cc) |
|---|---:|---:|
| scatter across the line (sd) | 1,124 m | 153 m |
| mainshock from the line | 1,964 m north-east | 3 m |
| aftershocks south-east of the mainshock | 83 % | 79 % |
| median distance south-west of the mapped fault trace | 2.16 km | 0.95 km |

The relocated sequence is a sharp line parallel to the fault, with the mainshock on it. NCSN's catalog puts
the mainshock about 2 km north-east of its own aftershock cloud.

**The rupture and the foreshocks** (notebook, `examples/pinnacles2026/rupture.py`). On the fault plane fitted to
the 154 aftershocks (136/84), they surround an area with none inside: the largest enclosed aftershock-free
ellipse is 3.0 km along strike × 1.47 km down dip, from the hypocenter (on its north-west edge) to 3 km
south-east. As a uniform-stress-drop elliptical crack with the NC moment tensor's moment, its stress drop is
14.0 MPa. Of the six foreshocks within 24 h, two (5.8 h before) lie about 7 km south-east, beyond the rupture;
the four of the last hour surround the hypocenter within 0.4 km, and the mainshock started between the two M 3
ones.

**Against an independent relocation: LDEO's real-time double-difference catalog.** LDEO relocates every NCSN
event in real time (Waldhauser 2009), from NCSN's picks and waveform cross-correlation, relative to the
events of its 1984–2021 base catalog. Its picks, stations, velocity model and reference events all differ
from PocketQuake-global's. The benchmark keeps LDEO's lines for its events as of 28 November 2026;
`compare_ddrt.py` makes the figure and the numbers below.

![The same events in NCSN's catalog, LDEO's real-time double-difference catalog and PocketQuake-global: maps and depth sections across the fault](docs/images/pinnacles2026_ldeo_ddrt.png)

| the same 169 events | NCSN catalog | LDEO real-time DD | PocketQuake-global |
|---|---:|---:|---:|
| width across the fault (IQR/1.349)¹ | 1,081 m | 160 m | 112 m |
| events more than 0.5 km off the line¹ | 92 of 156 | 11 of 155 | 1 of 157 |
| median distance south-west of the fault trace | 2.17 km | 0.51 km | 0.95 km |
| plane fitted to the 151 aftershocks (dip, 95 % range) | 308/69 (61–77°) | 312/83 (71–90°) | 136/84 (82–86°) |

¹ Events from 4 km north-west to 7 km south-east of the mainshock.

LDEO's events lie 518 m east, 75 m north and 399 m shallower than PocketQuake-global's (median); neither
position is ground truth. After removing that offset, the same events differ by a median of 63 m along
strike, 77 m across and 216 m in depth. PocketQuake-global's line is narrower, and its aftershocks resolve
the fault plane: 136/84, at 2.1° from the USGS Mww plane (135/82) and 11.3° from the NC moment
tensor plane (137/73), which dips less steeply. On that date LDEO had relocated 149 of the 152 events after the mainshock
from NCSN's first, preliminary solutions, among them all 11 events it puts more than 0.5 km off the line.
A later copy of LDEO's catalog may agree more closely.

**NCSN's alternate list.** NCSN's Bear Valley setup gives the Diablo model to the stations in its
alternate list (east of the fault), last updated for stations installed up to spring 2013. Ten of the
benchmark's stations are east of the fault and newer; `--alternate-extra` adds them. With NCSN's list
alone they get the Pacific-side model: the median HYPOINVERSE RMS is 0.28 s instead of 0.19 s, and the
relocated line lies 0.58 km farther south-west with the same shape (to 7 m).

## Second example: the 2026 Manhattan Beach sequence

The USGS ComCat events within 10 km of the Mw 5.01 mainshock of 28 November 2026 (ci41581136), offshore Los Angeles.
The run is made on the catalog 5.6 h after the mainshock (85 events), then extended with `--augment` to the
catalog 14.3 h after it (116 events) and to the catalog 2.0 days after it (165 events). The mainshock is a thrust under the sea, so both of its nodal planes dip and
every station lies on the land side. Picks, stations and waveforms come from SCEDC, and the locations use SCSN's
routine velocity model (Hadley-Kanamori, Vp/Vs 1.73).

It is not a benchmark. It shows what the package resolves when the network is one-sided, how a growing sequence is
followed with `--augment`, and whether the aftershocks lie on one fault plane or two. Every input and file is
described in [`examples/manhattanbeach2026/`](examples/manhattanbeach2026/README.md). Its relocated catalog (snapshot C) can be
downloaded directly:
[`examples/manhattanbeach2026/manhattanbeach2026_relocated.csv`](examples/manhattanbeach2026/manhattanbeach2026_relocated.csv).

```bash
./examples/manhattanbeach2026.sh                    # dry run: catalog, SCSN picks, the 89 stations, plan
CORES=2 ./examples/manhattanbeach2026.sh apply      # the whole chain on the first catalog (about 4 h)
CORES=2 ./examples/manhattanbeach2026.sh augment apply     # add the events of the later catalog (--augment)
CORES=6 ./examples/manhattanbeach2026.sh augment c apply   # and those of the catalog after it
python examples/manhattanbeach2026/check.py         # the numbers below, beside the reference values
python examples/manhattanbeach2026/figure.py        # the figures (matplotlib)
```

![Manhattan Beach 2026: map with the moment tensors, and the section looking WNW along the strike of the NE-dipping USGS Mww nodal plane](docs/images/manhattanbeach2026.png)

*Left: map in km from the relocated hypocenter, with the moment tensors posted in ComCat. Right: the true-scale
section looking WNW along the strike of the NE-dipping USGS Mww nodal plane. The two nodal planes form an X
through the hypocenter, and the beachballs are drawn as seen in the section, so their nodal lines run parallel
to it.*

| | reference run (165 events, to 2.0 days) |
|---|---|
| stations | 89 within 60 km (CI 60, CE 21, NP 8); azimuthal gap about 125° |
| P picks within 0.1 s of SCSN's analysts | 83.4 % (onsets SCSN labels impulsive: 98.2 %; emergent: 72.7 %) |
| relocated by HypoDD with cross-correlation | 159 of 165 |
| depths against SCSN's catalog | 4.1 km deeper (S picks weighted like P; see the example's README) |
| focal mechanisms (SKHASH) | none of quality A or B: first motions from one side do not resolve them; use the moment tensors |
| a burst away from the aftershocks | 7 events on 30 Nov, 40–43 h after the mainshock, 6.2 km from the hypocenter (about 5 km ENE, near the coast); the main cloud ends at 4.1 km |
| which USGS Mww nodal plane | the aftershocks lie close to plane 2 (303/43; median 0.26 km, against 0.83 km from plane 1); on the 14-hour catalog they deepened toward the NE (12°), on the 2-day one the burst flattens the line |
| one fault plane or two | on the 14-hour catalog, two crossing planes (100/22 and 319/30) near the two nodal planes; with two days of aftershocks the split is no longer conjugate (94/18 and 308/18), and without the burst the main cloud does not split |

![The two-plane split of the aftershocks: the planes edge-on along their intersection line](docs/images/manhattanbeach2026_planes.png)

*Panel b looks along the line where the two planes meet, so both are edge-on: each group of aftershocks lines up
along its own plane, and the planes cross in an X. On the 2-day catalog this split holds only with the burst; the
example's README gives the test, its result on each catalog, and its limits.*

## Outside California: the 2026 Les Diablerets swarm (Switzerland)

The 47 earthquakes of the Swiss Seismological Service (SED) within 3 km of a swarm near Les Diablerets in the western
Swiss Alps, from 1 September 2026 (M −0.20 to 3.54; the largest an MLhc 3.54 on 22 October 2026). No data come from a
US data centre:
- the catalog is SED's, in the text format of its FDSN event service;
- the picks are SED's manual picks;
- the stations and waveforms come from each network's own EIDA data centre (ETH, RESIF, INGV), through
  `--data-service eida-routing`.

The locations use the minimum 1-D P model of Bagagli et al. (2025) for the Alps, with Vp/Vs 1.68 measured from SED's
picks. The stations stand 0.37 to 4.35 km above sea level, and HYPOINVERSE, HypoDD and SKHASH put every station on
the model's surface, so the surface is set at their median elevation, 1.2 km above sea level. SED published no focal
mechanism for the ML 3.54, so the events' arrangement and this run's mechanisms are the evidence for the fault plane.
Every input and file is described in [`examples/lesdiablerets2026/`](examples/lesdiablerets2026/README.md). Its
relocated catalog can be downloaded directly:
[`examples/lesdiablerets2026/lesdiablerets2026_relocated.csv`](examples/lesdiablerets2026/lesdiablerets2026_relocated.csv).

```bash
./examples/lesdiablerets2026.sh                    # dry run: catalog, SED's picks, the 77 stations, plan
CORES=2 ./examples/lesdiablerets2026.sh apply      # download and the whole chain
python examples/lesdiablerets2026/check.py         # the numbers below, beside the reference values
python examples/lesdiablerets2026/figure.py        # the five figures (matplotlib)
```

![Les Diablerets 2026: the swarm close up, in map view, across the ML 3.54's ENE nodal plane, and along it in time](docs/images/lesdiablerets2026_swarm.png)

*The 39 events with cross-correlation data, in metres from the ML 3.54's relocated hypocenter, coloured by period.
(a) Map with the ML 3.54's two nodal planes. (b) The section across the ENE plane. (c) The distance along the ENE
plane against days after the ML 3.54. Bars: 95 % bootstrap errors.*

| | reference run (47 events) |
|---|---|
| stations | 62 within 60 km with waveforms; the 15 others SED picked belong to network 9S, whose data are restricted |
| P picks within 0.1 s of SED's analysts | 95.5 % (489 pairs; median 0.016 s). SED gives no onset quality |
| relocated by HypoDD with cross-correlation | 42 of 47, 39 of them with cross-correlation data; the four smallest events and the eighth smallest are left out |
| median 95 % errors (dt.cc; east, north, depth) | 4, 5, 22 m |
| against SED's catalog | centroid 0.80 km from SED's; median depth 4.04 km below sea level, against SED's 4.11 km |
| the fault plane | the 39 tied events lie a median 21 m from a plane fitted through them (256.6/78.0). It is 18° from the ML 3.54's ENE nodal plane (74/84/−172), on which the slip is right-lateral, and 85° from its NNW plane |
| the swarm in time | the seven events before the ML 3.54 lie up to 116 m to its WSW; in the two days after it the events reached 395 m to the ENE |
| focal mechanisms (SKHASH) | 14 events; 7 of quality A or B, all strike-slip, 8–20° (Kagan) from the ML 3.54's (quality A, 54 polarities) |
| HypoDD | both steps finished with LSQR after HypoDD's SVD hung ([Known limitations](#known-limitations)) |

## More examples

Two more Californian sequences are run the same way. Each has its own folder (the script, frozen inputs, reference
values, check script, figures, executed notebook and relocated catalog) and a page with an interactive 3-D view in
the [documentation](https://pocketquake-global.readthedocs.io/en/latest/examples/).

- **Redwood Valley 2026** ([`examples/redwoodvalley2026/`](examples/redwoodvalley2026/README.md)): 381 events over
  five months after the Mw 5.59 of 24 June 2026, located with NCSN's single Maacama model (`--velmodel ncsn:maa`).
  The aftershocks dip north-east beneath the creeping Maacama fault, not vertically.
- **Ocotillo 2026** ([`examples/ocotillo2026/`](examples/ocotillo2026/README.md)): 49 events in three bursts, each
  starting with an ML 3.6–3.8 earthquake (26 November, 1 and 3 December 2026), the last added with `--augment`; SCEDC
  data and SCSN's model, as for Manhattan Beach. Each burst lies deeper than the one before (by 198 m and 337 m), and
  the ML 3.64's aftershocks follow the north-east-striking plane of its first-motion solution; the ML 3.77's follow
  neither of its planes.

## Use

The examples are thin wrappers around `python -m pqglobal.run`. The San Ramon validation:

```bash
./examples/sanramon2015.sh                 # dry run: catalog, network picks, station set, plan
./examples/sanramon2015.sh apply           # + download and run the whole chain
LARGEST=30 ./examples/sanramon2015.sh apply   # the 30 largest events only
```

runs

```bash
python -m pqglobal.run --name sanramon2015 --region SanRamon2015 --work work/sanramon2015 \
    --usgs-box 37.75,37.83,-122.01,-121.91 --start 2015-10-01 --end 2015-12-01 \
    --velmodel con --radius-km 60 --cores 2 --onset-mag none [--stop-after stations] [--apply]
```

and the Pinnacles benchmark adds NCSN's two-model setup:

```bash
python -m pqglobal.run --name pinnacles2026 --region Pinnacles2026 --work work/pinnacles2026 \
    --catalog-csv examples/pinnacles2026/comcat_sequence.csv --radius-km 60 --cores 2 \
    --velmodel ncsn:gab --ncsn-multmod work/ncsn_hypoinverse/multmod5a.hyp \
    --alternate-extra examples/pinnacles2026/alternate_extra_newer_stations.txt [--apply]
```

and the Manhattan Beach example takes its data from SCEDC, with a velocity model from a file:

```bash
python -m pqglobal.run --name manhattanbeach2026a --region ManhattanBeach2026A --work work/manhattanbeach2026a \
    --catalog-csv examples/manhattanbeach2026/comcat_sequence.csv --data-service SCEDC --radius-km 60 \
    --velmodel examples/manhattanbeach2026/scsn_hk.csv --vpvs 1.73 --onset-mag 2.0 --cores 2 [--apply]
```

Stages 1–3 (catalog, picks, stations) write into `--work` and are reused on a rerun.
`--stop-after stations` lets you inspect `station_table/sensors.csv`, where every picked sensor in
the radius is listed with why it was used or not, before anything is downloaded. Without
`--apply` the command only prints the cluster it would build. `--largest N` keeps the N largest
events, for a quick test. Stations and waveforms come from `--data-service` (default NCEDC; for
Southern California events, `ci` ids, use SCEDC), picks from the network's own event service, chosen
from the event ids (`--picks-service` overrides it).

**Adding events to a run (`--augment`).** When the catalog grows (a sequence that is still going on),
pass the newer catalog with the options the cluster was built with, plus `--augment`:

```bash
python -m pqglobal.run --name manhattanbeach2026a --region ManhattanBeach2026A --work work/manhattanbeach2026a \
    --catalog-csv newer_comcat_export.csv --data-service SCEDC --radius-km 60 \
    --velmodel examples/manhattanbeach2026/scsn_hk.csv --vpvs 1.73 --onset-mag 2.0 --cores 2 --augment [--apply]
```

This is PocketQuake's own augmentation, as in the domestic version:
- only the new events are downloaded and picked; the existing events keep their picks;
- HYPOINVERSE, HypoDD, the mechanisms, the bootstrap, the notebook and the report are re-run over all events, and
  overwrite the previous results;
- the existing HYPOINVERSE solutions are checked against a pre-augment snapshot.

PocketQuake-global adds three things:
- **the catalog:** the run's rows are kept and the new events added, matched by ComCat id, then by origin second.
  Events ComCat has dropped or revised are listed;
- **the network picks:** those of the days with new events are fetched again;
- **the onset-window list:** extended to the new events of magnitude ≥ `--onset-mag`. That changes the
  cross-correlation settings, so all pairs are recomputed; the pairs of the existing events come out the same.

Without `--apply` it only lists the new events. The station set stays the cluster's.

Results land where PocketQuake puts them: the cluster source folder and
`pipeline/runs/<name>/` inside `external/PocketQuake/external/korea-cluster-relocation/`, the
notebook in its `pipeline/notebooks/`, and the PDF report in `pipeline/runs/<name>/summary/`.

### S cross-correlation on the transverse component

Add `--s-on-t` to rotate the downloaded N/E traces into R/T and measure S differential times on
T; P stays on Z. Without an orientation table this uses nominal geographic N/E. The default
without these options keeps the existing better-of-N/E S measurement.

For sensors with measured orientation changes, supply an epoch table with
`--orientation-csv PATH` (which also enables `--s-on-t`):

```bash
python -m pqglobal.run --name sanramon2015_t --region SanRamon2015 --work work/sanramon2015 \
    --usgs-box 37.75,37.83,-122.01,-121.91 --start 2015-10-01 --end 2015-12-01 \
    --velmodel con --radius-km 60 --cores 2 \
    --orientation-csv residual_orientation.csv --orientation-missing error \
    --rotation-reference 37.79,-121.96 --apply
```

FDSN waveforms have already been rotated into Z/N/E using each channel's metadata azimuth and
dip, with signed sensitivity removed. The optional table must describe the **residual
misorientation of those exported N/E traces**, in degrees, with the convention
`rotation angle = (back azimuth - misorientation) % 360`. Supplying the original sensor's
metadata azimuth again would apply the same correction twice.

`--orientation-missing error` stops when a table has no matching sensor epoch; `zero` assumes
0 degrees for unmatched epochs, and `skip` omits their R/T traces and S measurements. The
optional `--rotation-reference LAT,LON` uses one shared source point for every back azimuth;
the default uses each event's coordinates. Table schema, interval boundaries, repair options
and provenance are documented in [PocketQuake's orientation manual](https://github.com/seismoseo/PocketQuake/blob/v1.18.0/docs/orientation.md).
Use a new cluster name when comparing component or orientation settings so the results are
kept separately.

## Rules and settings

| | rule | why |
|---|---|---|
| catalog | USGS ComCat, UTC; of two events in the same UTC second the smaller is dropped (listed in `event_catalog.dropped.csv`) | the pipeline names an event's waveform folder by its origin second |
| stations | the stations the network itself picked for the catalog's events, within `--radius-km` (60) of the catalog centroid, whose picked sensor has three components at >= `--min-sps` (100); one sensor per station, in the order broadband, short-period, borehole, accelerometer | the same station set as the SeisComP San Ramon study; any sensor type; picks come from the FDSN event service of the network: NCEDC for `nc` event ids (tested), SCEDC for `ci` (tested from v0.3.3, Manhattan Beach 2026), or `--picks-service` |
| vertical-only sensors | left out | the picker needs three components |
| waveforms | origin -240 s .. +360 s (as PocketQuake's KMA data); each channel divided by its signed sensitivity; rotated to Z/N/E with the metadata's azimuth and dip | correct polarity and orientation for 1/2/3-named, downward-pointing and negative-gain channels |
| S cross-correlation | better of N/E by default; `--s-on-t` selects T, with optional time-dependent residual corrections from `--orientation-csv` | compares the same physical component across sensor orientation changes; P stays on Z |
| velocity model, two across a fault | `--velmodel ncsn:<code>` with `--ncsn-multmod` (NCSN's `multmod5a.hyp` from NCEDC's HYPOINVERSE package): the model `<code>` and its alternate, e.g. `ncsn:gab` (Bear Valley: Gabilan, and Diablo for the stations in NCSN's alternate list), with NCSN's station delays and P-to-S ratios, exactly as NCSN reads them; `--alternate-extra` adds stations to the alternate list. HypoDD uses the slowness average of the two models in at most 20 layers; SKHASH traces takeoff angles through the average and both models | locations follow the network's own model choices; NCSN's alternate list dates from 2013 |
| velocity model | `--velmodel con`: the NCSN Concord-Calaveras gradient model (Northern California) cut into 20 constant-velocity layers, 5/8/5/1 per gradient segment plus the half-space; or `--velmodel layers.csv` with columns `top_km,vp_km_s` (at most 20 rows, half-space last). One Vp/Vs (`--vpvs`, 1.747) for S | HYPOINVERSE takes at most 20 layers; the CON cut differs from the gradient model by 8 ms (typical) and 28 ms (largest) in P travel time out to 120 km |
| cross-correlation window | ±0.5 s around the pick, 5–20 Hz; every pair that includes an event of magnitude ≥ `--onset-mag` (2.0) on the onset only, ±0.05 s, 1–40 Hz (`none` turns it off); the largest event is the mainshock (leave-one-out file `dt.cc_0.7_combined_no_main`) | the larger events are placed by where their rupture started, not by their longer waveforms |
| everything after the download | PocketQuake's pipeline and settings, unchanged | one pipeline for Korea and elsewhere |

## Validation: San Ramon 2015

With v0.1.0 (CON velocity model, no onset window: `examples/sanramon2015.sh` passes `--onset-mag none`). The 30 largest
events (M 2.55–3.6) of the 2015 San Ramon swarm, against two independent
references: the NCSS analyst picks, and LDEO's double-difference catalog NCAeqDD v202112.1
(Waldhauser & Schaff), whose relative errors are about 13 m.

| | result |
|---|---|
| stations | 174 within 60 km (NC 99, NP 52, BK 21, PB 2; 145 accelerometers) |
| P picks at our stations | 96 % of the analyst picks found within 0.5 s, 88 % within 0.1 s; median 10 ms early |
| S picks at our stations | 97 % within 0.5 s, 83 % within 0.1 s |

Shape of the cluster against LDEO on the same 30 events: median difference after removing each
catalog's centroid, horizontal / vertical.

| solution | shape (m) | neighbour scale (m) |
|---|---:|---:|
| NCSS routine catalog (the input) | 276 / 626 | 397 / 936 |
| NCEDC double-difference catalog | 189 / 275 | 284 / 306 |
| SeisComP rtDD with cross-correlation (all 685 events, analyst picks) | 133 / 125 | 129 / 128 |
| **PocketQuake-global, cross-correlation (these 30 events, automatic picks)** | **147 / 123** | **145 / 124** |

## Known limitations

- **Absolute depth.** CON without station corrections puts the HYPOINVERSE locations about 2.6 km
  deeper than LDEO (rtDD showed the same with CON). The double-difference relocation brings the
  centroid to within 0.35 km of LDEO's depth. In the Manhattan Beach example (SCSN's model, S picks weighted
  like P picks) the locations are 4.1 km deeper than SCSN's catalog. Compare relative positions.
- **Stations on one side.** For an event offshore or at the edge of a network, SKHASH rates every mechanism D
  (azimuthal gap > 90°), and the first motions do not constrain the mechanism: in the Manhattan Beach example
  the mainshock's solution is 84° from the USGS moment tensor. Use moment tensors there.
- **Vertical-only stations are not used.** In San Ramon they carry 39 % of the analyst picks
  within 60 km.
- **The catalog-only HypoDD run (dt.ct)** uses PocketQuake's weighting, whose last iterations keep
  only event pairs less than 1 km apart. In the sparse 30-event test this detached three events,
  which then drifted; the cross-correlation relocation was not affected.
- **Cross-correlation of all event pairs** scales with the square of the number of events: about
  7 min for 30 events (2 min of it on the GPU, the rest reading the traces) and an estimated day
  of GPU time for 680.
- **Maps and tables** hide events whose 95 % bootstrap error exceeds 100 m (PocketQuake's rule).
- **Picks** can differ slightly between PyTorch versions; keep one environment for a cluster.
- **GPU or CPU.** Without a PyTorch that can use the GPU (for example a cu124 build on an RTX
  Blackwell card, or a sandbox that hides the GPU), the cross-correlation falls back to the CPU; the log
  then lacks the line `GPU xcorr: ACTIVE`. For 176 events (15,400 pairs) the CPU path takes days.
- **Disk.** The trace cache (`pipeline/runs/<name>/wf_interp_cache/`) grows with every rerun that
  changes the traces (157 GB for one pass of the benchmark, 176 events × 42 stations); delete it when the
  run is final.
- **Repeat a run in a new folder.** HYPOINVERSE's phase file is written from the pick times in the SAC
  headers, and the relocation step later re-references those headers to the new origin times. A second
  run in the same folder therefore writes about half of the picks 0.01 s differently (rounding): positions
  move by about 10 m and a few marginal mechanisms change quality. To repeat a run exactly, start from
  an empty run folder, waveforms included.
- **Recent events** may lack records that the data centre has not archived yet: the benchmark's last
  event (27 November, 8 h before the catalog export) had 21 fewer records in the first download.
- **Stations high above sea level.** HYPOINVERSE, HypoDD and SKHASH put every station on the velocity model's
  surface. In the Les Diablerets example the stations lie 0.37 to 4.35 km above sea level, and the surface is set at
  their median elevation, 1.2 km.
- **HypoDD's SVD can hang.** Its SVD routine has no iteration cap and loops forever on a matrix holding NaN. The
  pipeline stops an SVD iteration that runs longer than 300 s and 50 times the slowest earlier one, then solves the
  step with LSQR and adaptive damping (both steps of the Les Diablerets example).
- A catalog whose network serves no picks over FDSN has no station rule yet.

## References

Methods and tools:
- Klein, F. W. (2002). User's guide to HYPOINVERSE-2000. U.S. Geological Survey Open-File Report 02-171.
- Waldhauser, F., & Ellsworth, W. L. (2000). A double-difference earthquake location algorithm: method
  and application to the northern Hayward fault, California. *BSSA*, 90(6), 1353–1368.
- Skoumal, R. J., Hardebeck, J. L., & Shearer, P. M. (2024). SKHASH: a Python package for computing
  earthquake focal mechanisms. *SRL*, 95(4), 2519–2526. https://doi.org/10.1785/0220230329
- Zhu, W., & Beroza, G. C. (2019). PhaseNet: a deep-neural-network-based seismic arrival-time picking
  method. *GJI*, 216(1), 261–273. PhaseNet+ comes with EQNet: https://github.com/AI4EPS/EQNet

Reference catalogs of the benchmark and the validation:
- Waldhauser, F. (2009). Near-real-time double-difference event location using long-term seismic
  archives, with application to Northern California. *BSSA*, 99(5), 2736–2748. (LDEO's real-time
  catalog, NCAeqDDRT.v202201, copy of 2026-11-28.)
- Waldhauser, F., & Schaff, D. P. (2008). Large-scale relocation of two decades of Northern California
  seismicity using cross-correlation and double-difference methods. *JGR*, 113, B08311. (NCAeqDD
  v202112.1.)

Data: waveforms, stations and picks from the Northern California Earthquake Data Center (NCEDC,
doi:10.7932/NCEDC); the catalog from USGS ComCat; NCSN's HYPOINVERSE package from NCEDC; the fault
trace from the USGS 2023 National Seismic Hazard Model fault sections (query in
`examples/pinnacles2026/usgs_nshm23_san_andreas.request.json`).

## License

MIT, as PocketQuake.
