# Outputs

A run gives you an executed results notebook, a PDF summary, and the files of every stage. Paths below are inside
`external/PocketQuake/external/korea-cluster-relocation/`; `<name>` is the cluster name (`--name`), `<Region>` its
display name (`--region`), `<model>` the velocity model's name.

## The results notebook

`pipeline/notebooks/03_results_<name>.ipynb`, written and executed at the end of the run. It shows:

- **Locations:** maps and depth sections of the HYPOINVERSE, dt.ct and dt.cc locations; the cumulative number of
  events and the rate; how the network grew.
- **Error bars:** the bootstrap 95 % errors of each relocated event.
- **Picks and polarities:** three-component records with the P and S picks and the first-motion polarity, and a
  P-aligned record section sorted by azimuth.
- **Waveform similarity:** for each group of linked events, a gather of their waveforms at a common station, and the
  cross-correlation matrix in time order and in hierarchical-clustering order.
- **Focal mechanisms:** beachballs around the cluster, and a table of both nodal planes.
- **Fault sections:** map view, sections along and across strike, and the view along dip, in a frame set by the
  best-fitting plane through the relocated events.
- **A 3-D view** with that plane, and a **time-lapse** of the sequence.

!!! note "Events with large errors are hidden"
    Maps and tables in the notebook leave out events whose 95 % bootstrap error exceeds 100 m. The files keep every
    event.

## The PDF summary

`pipeline/runs/<name>/summary/<name>_summary.pdf`: a beamer presentation of the run, made from the results on disk:

- an overview: events located and relocated, period, depth and magnitude ranges, median RMS and gap, mechanisms by
  quality;
- one slide each for the relocated epicenters, depth sections, the mechanism map, the best-quality beachball with its
  polarities and amplitude ratios, the cumulative seismicity, and the waveform similarity;
- a time-lapse of the sequence, as a key frame and as an animation (plays in Acrobat, Okular or pdfpc).

It is compiled with tectonic; if tectonic is missing, only the PDF is skipped.

## The run folder

`pipeline/runs/<name>/`:

| path | what |
|---|---|
| `picks/<event>_picks.csv` | PhaseNet+ picks of each event, with first-motion polarity and amplitude |
| `1.HypoInv/PHS/<Region>.phs` | the phase file HYPOINVERSE read |
| `1.HypoInv/<model>/<Region>.sum` | **the HYPOINVERSE locations**, one line per event (with `.arc`: residuals per station; `.prt`: the full log) |
| `2.HypoDD/01.dt.ct/hypoDD.reloc` | **the relocation from catalog differential times** |
| `2.HypoDD/02.dt.cc/hypoDD.reloc` | **the relocation with cross-correlation**, the one the figures use |
| `2.HypoDD/02.dt.cc/dt.cc_0.7_combined` | the cross-correlation differential times (and `_no_main`, without the mainshock) |
| `2.HypoDD/*/bootstrap_errors.csv` | the bootstrap 95 % half-widths (m) east, north and depth (`ex95`, `ey95`, `ez95`) of each relocated event |
| `3.FocalMech/<model>/mechanisms.csv` | the SKHASH mechanisms: strike, dip, rake, quality, number of polarities, azimuthal gap, misfit |
| `summary/` | the PDF summary, its figures and the time-lapse GIF |

`hypoDD.reloc` is HypoDD's standard format: id, latitude, longitude, depth (km), relative x, y, z and their errors (m),
origin time, magnitude, the numbers of catalog and cross-correlation data, residuals, and the cluster index. HypoDD's
own errors are known to be too small; use `bootstrap_errors.csv`.

The waveforms and station files are in `<Region>_cluster/`, and stages 1–3 in `--work`
([How it works](how-it-works.md#where-results-land)).

## A relocated catalog in one file

Each example ships its reference run as one CSV, one row per ComCat event, written by its `check.py
--write-catalog`. You can write the same file for your own run with the examples' code as a model.

| columns | what |
|---|---|
| `event`, `time`, `magnitude`, `magnitude_type` | ComCat's event id, origin time (UTC) and magnitude |
| `comcat_latitude`, `comcat_longitude`, `comcat_depth_km` | the network's location, as in ComCat |
| `hypoinverse_*` | the absolute location from PocketQuake-global's picks: time, latitude, longitude, depth, RMS |
| `dtct_*` | the relocation from catalog differential times, with bootstrap 95 % half-widths east, north and depth (m) |
| `dtcc_*` | the relocation with cross-correlation, with its half-widths |

A blank means the event was not located at that stage. Download them from the [examples](examples/index.md).

## Disk

The cross-correlation keeps a cache of interpolated traces in `pipeline/runs/<name>/wf_interp_cache/`. It is by far
the largest part of a run (157 GB for the Pinnacles benchmark), and it grows with every rerun that changes the traces,
for example after an [augmentation](augment.md). Delete it when the run is final:

```bash
rm -rf external/PocketQuake/external/korea-cluster-relocation/pipeline/runs/<name>/wf_interp_cache
```

A later rerun of the cross-correlation rebuilds it.
