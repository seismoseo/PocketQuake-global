# Changelog

Versioning follows [Semantic Versioning](https://semver.org/). The single source of truth is
`pqglobal.__version__`; `pyproject.toml` reads it.

## Unreleased

- **`examples/ocotillo2026/` updated to snapshot B:** 49 events to 3 Dec 2026 23:25 UTC, added to snapshot A with
  `--augment` (`./examples/ocotillo2026.sh augment [apply]`, `comcat_sequence_b.csv`). The ML 3.77 of 3 December
  starts a third burst. `check.py`, `geometry.py` and `figure.py` handle three bursts and the ML 3.77's own nodal
  planes; `reference.json` holds 129 quantities. `scsn_mechanisms.csv` was retrieved again with snapshot B
  (30 events). The figures, the notebook, the relocated catalog, the README, the documentation page and the 3-D view
  show snapshot B. The augmentation solved its bootstrap replicas with LSQR (its SVD probe took over 30 s); re-solving
  120 dt.cc replicas with SVD widened the error bars by 3 % (horizontal) and 9 % (depth) and changed no result.
- **Catalogs in an FDSN event service's text format** (e.g. SED's, `format=text`) are read by `--catalog-csv`, as
  ComCat CSV exports are. Events with SED's ids (`smi:ch.ethz.sed/...`) take their picks from SED's event service
  (`ETH`); the catalog's magnitudes are named after its agency (SED's MLhc), not always ComCat's.
- **`--data-service eida-routing`:** stations and waveforms from each network's own EIDA data centre (ObsPy's
  RoutingClient). The EIDA federator answered "no data" for every Swiss (CH) waveform of 2026.
- **Fixed: a metadata gap no longer stops a whole event.** A sensor whose metadata have no channel epoch at the origin
  time (FR.VALLO on 22 Oct 2026) is left out of that event only and listed in its `FDSN.done.json`.
- **Fixed: a hung HypoDD SVD run now falls back to LSQR** (korea-cluster-relocation, through the PocketQuake
  submodule). HypoDD's SVD routine has no iteration cap and loops forever on a matrix holding NaN. An SVD iteration
  that runs longer than 300 s and 50 times the slowest earlier one (3600 s for the first) is stopped, and the step is
  run again with LSQR and adaptive damping, as when SVD exceeds its size limit. Runs that do not hang are unchanged.
  The check that reads the solver from `hypoDD.inp` now finds it in catalog-only (dt.ct) files too.
- **Fixed: a station of a one-letter network no longer stops the location** (korea-cluster-relocation, through
  the PocketQuake submodule). A one-letter network code (the Swiss school network S) moved the columns of its line
  in the HYPOINVERSE station file, so HYPOINVERSE read no station and located nothing; in the HypoDD files the
  station label had a blank inside. Both are now written to their columns. Runs with two-letter networks only are
  unchanged: their lines are byte-identical.
- **New example: `examples/lesdiablerets2026/`**, a swarm in the western Swiss Alps (47 SED events, ML 3.54 on
  22 Oct 2026): SED's catalog and manual picks, waveforms through EIDA's routing, Bagagli et al. (2025)'s minimum 1-D
  model for the Alps with its surface at the stations' median elevation (`velmodel.py`), and Vp/Vs from SED's picks.
  `reference.json` holds 86 quantities; five figures, the notebook, the relocated catalog, a documentation page and a
  3-D view.
- **README:** Les Diablerets is the example from outside California, with its own section beside Pinnacles and
  Manhattan Beach; the known limitations add stations high above sea level and the SVD hang. The documentation's
  home page lists all five examples (Les Diablerets and Ocotillo were missing) and the SED and EIDA sources.
- `docs/interactive/make_views.py`: the network's catalog layer can be named per example (SED's for Les Diablerets).
  The other views are unchanged.
- Documentation: FDSN text catalogs, SED's pick service and EIDA routing (`data.md`, `cli.md`); two known limitations
  (stations on the model's surface; HypoDD's SVD can hang).

- `examples/ocotillo2026/` revised to the form of the other examples. It is the same run as in the first version
  (#6): 26 events in two bursts after an ML 3.61 (26 Nov 2026) and an ML 3.64 (1 Dec 2026), SCEDC data, and SCSN's
  Hadley-Kanamori model as for Manhattan Beach. `check.py`, `geometry.py` and `figure.py` were rewritten as for
  Redwood Valley; `reference.json` holds 79 quantities. The distance between the two ML 3.6 events is measured within
  each bootstrap replica. The three figures, the notebook, the README, the documentation page and the 3-D view were
  redone. The first version's own tests and intermediate files were removed (depth controls, centroid replicas, the
  anatomy and plane summaries, ten figures). New inputs: SCSN's first-motion mechanisms and the USGS Quaternary faults
  (`scsn_mechanisms.csv` and `usgs_qfaults.geojson`, each with its `.request.json`). The root README links the Redwood
  Valley and Ocotillo examples under "More examples".
- `docs/interactive/make_views.py`: optional settings per example: labels for the events before and after the
  reference event, other events to mark, the smallest plane size, and a distance beyond which events are hidden at
  first. The Pinnacles, Manhattan Beach and Redwood Valley views are unchanged.
- **Interactive 3-D views** in the documentation: each example page (Pinnacles, Manhattan Beach, Redwood Valley) embeds
  a rotatable, true-scale view of its relocated sequence (Plotly): events colored by time and sized by magnitude, with
  their bootstrap errors on hover; the network's own locations as a switchable layer; the mainshock's moment-tensor
  planes and the mapped fault traces. `python docs/interactive/make_views.py` rebuilds them from the committed example
  files only.
- **Documentation site** for Read the Docs (MkDocs Material, as PocketQuake's): `mkdocs.yml`, `.readthedocs.yaml`,
  `requirements-docs.txt` and `docs/*.md`. It explains the package for readers who do not know PocketQuake: quickstart,
  installation, how a run works, catalogs and data centres, velocity models, `--augment`, outputs, S on T, every option,
  known limitations and troubleshooting; and the Pinnacles, Manhattan Beach and Redwood Valley examples (plus the San
  Ramon validation) with their figures, results and downloadable relocated catalogs. Build locally with
  `pip install -r requirements-docs.txt && mkdocs serve`.
- `examples/manhattanbeach2026/` follows the sequence to snapshot C (ComCat, 1 Dec 2026: 164 events to 2.0 days
  after the mainshock; 165 in the run, which keeps an event ComCat deleted later). `./examples/manhattanbeach2026.sh
  augment c [apply]` adds it after snapshot B. The reference values, the relocated catalog, the three figures, the
  notebook and the moment tensors (11 solutions, 6 events) are now those of snapshot C. The README's reading changes:
  a burst of 7 events 6.2 km from the hypocenter on 30 Nov flattens the dip test, and the two-plane split is no longer
  conjugate; without the burst (new `check.py` group `main_cloud`) the main cloud does not split. `planes.py` labels
  the planes in a fixed order (A: the one nearer USGS Mww plane 1) and looks along their intersection from the east;
  the figures note events beyond their frames and span two days.
- **Fixed: an event without a magnitude no longer stops the focal mechanisms** (PocketQuake 231d5ae,
  korea-cluster-relocation 2ab468a). SKHASH refused its whole input when one catalog event had a blank magnitude
  (Redwood Valley: ComCat nc75383741). Such events now get the 0.0 placeholder already used for events missing from
  the catalog. `examples/redwoodvalley2026.sh apply` now runs through; the mechanisms are those of the reference run.
- **NCSN regions with a single model.** `--velmodel ncsn:<code>` now also reads an NCSN model without an alternate
  across a fault (e.g. `ncsn:maa`, the Maacama fault region): HYPOINVERSE in single-model mode with the model's
  gradient file, station delays and P-to-S relation (`CRT 1`, `DEL 1`, `PSM 1`, intercept included); HypoDD and SKHASH
  as for `ncsn:gab`. Models with an alternate go through the unchanged two-model code (the Pinnacles benchmark's
  test passes as before). New offline test.
- `examples/redwoodvalley2026/`: the 2026 Redwood Valley sequence (381 events, Mw 5.59, NCSN's single Maacama model),
  with its relocated catalog and reference values. Known issue noted there: a ComCat event without a magnitude stops
  SKHASH (the fix belongs in the pipeline).
- `examples/redwoodvalley2026/` gains `check.py`, `geometry.py`, `figure.py` and the notebook
  `redwoodvalley2026.ipynb`, as for the other examples:
  - which of the mainshock's NNW planes the aftershocks follow (USGS Mwb's, 53° NE);
  - a map and the section across strike with the reliable mechanisms (map view and seen from the side);
  - the sequence on that plane;
  - where the planes reach the surface beside the mapped Maacama traces.

  Added inputs: NCSN's automatic mechanisms, LDEO's real-time relocations and the USGS Quaternary fault traces, each
  with its `.request.json`. Relocations are matched to the catalog by HypoDD's event id, not by origin time.
- `examples/redwoodvalley2026/`: the notebook now opens with every relocated event against NCSN's catalog
  (`redwoodvalley2026_overview.png`) and with LDEO's real-time DD catalog beside NCSN's and ours on the same events
  (`redwoodvalley2026_ldeo_ddrt.png`; `check.py` group `catalogs`). The map and section draw the mainshock as USGS
  Mwb, whose plane is the guideline, with all four of its solutions in map view and seen from the side. The LDEO
  comparison now leaves out the two events LDEO did not relocate (METH = HINV), as the Pinnacles comparison does:
  357 events, 127 m / 270 m (was 359, 129 m / 271 m).
- **Relocated catalogs to download.** `examples/pinnacles2026/pinnacles2026_relocated.csv` and
  `examples/manhattanbeach2026/manhattanbeach2026_relocated.csv` hold the reference runs' locations, one row per
  ComCat event: ComCat's solution, HYPOINVERSE's, and HypoDD's dt.ct and dt.cc relocations with bootstrap 95 %
  half-widths. `check.py --write-catalog` writes the same file from a run, and the group `relocated_catalog`
  compares the committed file with the run.
- `examples/manhattanbeach2026/` now follows the sequence with `--augment`. The run on snapshot A (85 events) is
  extended to snapshot B (116 events, to 14.3 h): `examples/manhattanbeach2026.sh augment [apply]`, with
  `comcat_sequence_b.csv`. The reference values, figures and notebook are now those of the augmented run.
- `examples/manhattanbeach2026/planes.py`: one fault plane or two. k-planes (k = 2, 200 starts), the stability and
  separation criteria, a null test against 500 single-plane clouds, and the planes' intersection line.
  - `check.py` gains the group `planes`.
  - `figure.py` draws `manhattanbeach2026_planes.png`, whose central panel shows both planes edge-on, looking along
    their intersection line.
  - The example's README explains the result and its limits: two crossing planes near the two nodal planes; a single
    bending fault is not excluded.
  - It reproduces the project analysis it comes from exactly.
- `moment_tensors.csv` adds the USGS Mwr of the M 3.95 and of the M 3.97 (posted later).
- `--augment`: adds the events of a newer catalog to a cluster this command built, with PocketQuake's own
  augmentation (`pocketquake.augment.augment_cluster`) and the FDSN fetcher. The run's catalog keeps its rows and
  gains the new events. The network picks of the days with new events are fetched again. The cluster module's
  onset-window list (and mainshock id) follows the merged catalog; the module must hold exactly the settings the
  given options produce, or the augment stops. Without `--apply` it lists the new events. First used on the
  Manhattan Beach sequence: 85 → 116 events. There, all 85 existing pick files, HYPOINVERSE solutions and
  dt.cc pair data came out identical. `cluster_settings()` factored out of the run; the normal path reproduces
  the Pinnacles and Manhattan Beach cluster settings byte for byte.
- PocketQuake pointer: c5813a8, on top of v1.18.2. It makes the augment check the cluster's own velocity models
  (before, it checked nothing for any non-Korean cluster), stop when it cannot check, and count reused pairs
  correctly.
- `examples/manhattanbeach2026/`: a second example beside the Pinnacles benchmark, the first from Southern
  California (SCEDC). It covers the 85 events of the November 2026 Manhattan Beach sequence, an offshore Mw 5.01
  thrust with every station on the land side. The folder holds:
  - the run script, with SCSN's routine model from a file;
  - the frozen catalog and the ComCat moment tensors;
  - `check.py` with reference values; it adds the dip test across each USGS nodal plane and the sequence on the
    fault plane;
  - `figure.py`: a map plus a section along strike with the beachballs drawn as seen in the section, and the
    face-on view of the fault plane through time;
  - an executed notebook.

  The main README gets a short section and two notes under Known limitations: absolute depth, and stations on
  one side. Offline tests: `tests/test_example_manhattanbeach.py`. No package code changes.

## 0.3.3 — 2026-11-29

Fixes found on the first Southern California run (SCEDC, Manhattan Beach sequence, 2026-11-29). Results from
NCEDC do not change: the Pinnacles benchmark's station set (42 stations, same sensors) and the SAC files of its
mainshock (117 files, byte for byte) come out identical.

- Waveforms: bulk dataselect lines ask for channel `HH*` instead of `HH?`. SCEDC's bulk dataselect answers
  "no data" to a `?` wildcard, so v0.3.2 downloaded nothing from SCEDC (0 of 89 sensors per event); the fix
  writes 87 of 89. Channel codes have three characters, so both forms select the same channels.
- Stations: SCEDC's station service answers "no data" (HTTP 204) for a whole bulk request when one of its
  stations is unknown to it. Such answers are now split in halves down to single lines (`pqglobal/fdsnbulk.py`)
  instead of being read as "none of these stations exist"; in the Manhattan Beach test one NSMP station unknown
  to SCEDC had removed 27 others, 12 of them picked stations within 60 km.
- `sensors.csv` lists picked stations whose station the service has no metadata for
  ("no station metadata at <service>"); they used to vanish without a line.
- PocketQuake pointer: v1.18.1 (734b8ed, the merge of PocketQuake#13): `--cores` now caps the location bootstrap
  as well as the cross-correlation (before, the bootstrap ran 10 HypoDD replicas at once whatever `--cores` said).
  Only the wall time changes.

## 0.3.2 — 2026-11-28

- `examples/pinnacles2026/rupture.py` and two notebook sections: the rupture of the Mw 4.98 mainshock from its
  aftershocks (the largest enclosed aftershock-free ellipse on their fault plane: 3.0 × 1.47 km), its stress drop
  as a uniform-stress-drop elliptical crack (Eshelby 1957; Madariaga 1977) with the NC moment tensor's moment
  (14.0 MPa), and the foreshocks' positions against the hypocenter and the ellipse with circular crack radii from
  their magnitudes at 3 MPa and at the mainshock's stress drop. The same method and numbers as the companion study.

## 0.3.1 — 2026-11-28

- `examples/pinnacles2026/pinnacles2026.ipynb`: the benchmark's numbers and both figures in one short
  notebook, committed as executed on the reference run.
- `check.py` and `figure.py` expose `compute()` / `table()` and `draw()` for it; as scripts they behave as before.

## 0.3.0 — 2026-11-28

**Benchmark: the November 2026 Pinnacles sequence** (`examples/pinnacles2026.sh`): the 176 USGS ComCat events
within 15 km of the Mw 4.98 mainshock of 20 Nov 2026 (1-27 November) on the creeping section of the San
Andreas fault, end to end, documented in `examples/pinnacles2026/README.md`, with `examples/pinnacles2026/check.py` (the benchmark numbers beside the reference values) and
`examples/pinnacles2026/figure.py` (the README figure). Inputs: the ComCat export as of 2026-11-27, the 10
east-side stations newer than NCSN's alternate list, the USGS NSHM23 fault trace; NCSN's HYPOINVERSE
package is downloaded from NCEDC and checked. Reference relocation: LDEO's real-time double-difference
catalog (Waldhauser 2009), its lines for the 176 events as of 2026-11-28, with
`examples/pinnacles2026/compare_ddrt.py` (offset, relative differences, width of the line, fault plane;
figure) and the same numbers in `check.py`.

**Added**
- `--velmodel ncsn:<code>` with `--ncsn-multmod` (NCSN's `multmod5a.hyp`) and `--alternate-extra`: NCSN's
  own setup for a region with two models across a fault (e.g. `ncsn:gab`, Bear Valley: Gabilan for the
  Pacific side, Diablo for the stations in the alternate list). HYPOINVERSE reads NCSN's gradient models,
  station delays, P-to-S ratios and alternate list exactly as NCSN does; HypoDD gets the slowness average of
  the two models in at most 20 layers; SKHASH traces takeoff angles through the average and both models.
- `--onset-mag` (default 2.0): every event pair that includes an event of at least this magnitude is
  cross-correlated on the onset only (+-0.05 s around the pick, 1-40 Hz, instead of +-0.5 s, 5-20 Hz), so
  the larger events are placed by where their rupture started; `none` turns it off.
- Offline tests for both.

**Changed**
- The onset window is on by default. Runs made with 0.2.0 or earlier (such as the San Ramon validation)
  did not use it; pass `--onset-mag none` to repeat them exactly. `examples/sanramon2015.sh` now does.
- README: install commands, the external tools PocketQuake-global needs (incl. `ncsn2pha`) and those it
  does not, editable install only, what the benchmark needs (GPU, about 170 GB of disk, network), where
  its results land, how to read `check.py`, references. Help text for every command-line option.
- `pyproject.toml`: SPDX license expression (setuptools >= 77), project URLs, classifiers.

**Depends on** PocketQuake v1.18.0 (pipeline: several HYPOINVERSE models per run, onset window for global
clusters, `XCORR_VRAM_FRACTION` / `XCORR_VRAM_CAP` for a shared GPU).

## 0.2.0 — 2026-11-22

- Forward `--s-on-t`, `--orientation-csv`, `--orientation-missing {error,zero,skip}`, and
  `--rotation-reference LAT,LON` to PocketQuake's orchestrator. A table enables S
  cross-correlation on T; the default remains S on the better of N/E, with P on Z.
- Document that orientation tables for FDSN inputs correct residual misorientation after
  metadata-based Z/N/E rotation, to avoid applying metadata orientation twice.
- Add offline CLI forwarding and reference-coordinate validation tests.

**Depends on** PocketQuake v1.17.0 for transverse-component processing.

## 0.1.0 — 2026-10-23

First release: PocketQuake's chain for any region with FDSN data.

**Added**
- `pqglobal.catalog`: USGS ComCat queries (box or circle, CSV format) and ComCat CSV files, written
  as the pipeline's UTC catalog; of two events in the same UTC second the smaller is dropped and
  listed.
- `pqglobal.network_picks`: the network's own picks for the catalog's events (preferred-origin
  arrivals from the FDSN event service, one request per day, cached per day).
- `pqglobal.stations`: the station rule (stations the network picked, within a radius, with a
  three-component sensor at >= 100 samples/s; one sensor per station), with `sensors.csv` giving
  each picked sensor's verdict and `inventory.xml` for the fetcher.
- `pqglobal.waveforms.FDSNFetcher`: event waveforms by FDSN dataselect (origin -240 s .. +360 s),
  signed-sensitivity correction, rotation to Z/N/E from the metadata, SAC in PocketQuake's event
  layout; finished events are skipped on a rerun.
- `pqglobal.velmodel`: gradient models cut into HYPOINVERSE's at most 20 layers, with the
  travel-time error against the gradient model; NCSN CON built in.
- `pqglobal.run` / `pocketquake-global`: catalog → picks → stations → PocketQuake's orchestrator,
  dry run by default; `--velmodel` is required (`con` or a CSV of layers).
- `examples/sanramon2015.sh`, offline tests.

**Depends on** PocketQuake v1.16.0 (submodule `external/PocketQuake`), whose pipeline is
korea-cluster-relocation d067985.

**Verified**: the 30 largest events of the 2015 San Ramon swarm, end to end (picks, HYPOINVERSE,
HypoDD dt.ct and dt.cc, SKHASH, bootstrap errors, notebook, PDF report). Against the NCSS analyst
picks: P 96 % / S 97 % found within 0.5 s at our stations. Against LDEO's NCAeqDD catalog: cluster
shape within 147 m horizontally and 123 m vertically (median), level with SeisComP's rtDD on the
same events (133 / 125 m).
