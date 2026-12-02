# Ocotillo 2026, snapshot A

The sequence 26 km northwest of Ocotillo, southern California, includes two nearby ML 3.6 earthquakes. The December 1 reference is ci41584152 (ML 3.64, 22:52:56.180 UTC). Snapshot A includes 26 earthquakes within 10 km from 30 days before the reference through December 2 at 10:51:20 UTC. It includes ci41580392 (ML 3.61, November 26) and seven December aftershocks. [USGS reference event](https://earthquake.usgs.gov/earthquakes/eventpage/ci41584152/executive) · [Executed notebook](ocotillo2026.ipynb) · [Relocated catalog](ocotillo2026_relocated.csv)

## Run

Use the same SCEDC setup as Manhattan Beach. The stations are picked by SCSN, within 60 km of the catalog centroid, with three components at ≥100 samples/s. The Hadley–Kanamori model uses Vp/Vs 1.73 and no station delays. The onset window is enabled for pairs involving M ≥2.0. [SCEDC](https://service.scedc.caltech.edu/) · [Velocity model](scsn_hk.csv)

~~~bash
./examples/ocotillo2026.sh
CORES=6 ./examples/ocotillo2026.sh apply
python examples/ocotillo2026/check.py
~~~

Use the installed PocketQuake-global environment and its recursive submodules. The first command lists the catalog and eligible sensors. The second downloads waveforms and runs PhaseNet+, HYPOINVERSE, HypoDD, SKHASH, and 1,000 bootstrap replicas per branch. The check compares a reproduced run to the commits recorded in the reference. Use the frozen option to inspect the published catalog without a pipeline run. [Reference measurements and software commits](reference.json)

~~~bash
python examples/ocotillo2026/check.py --frozen
~~~

## Relocated core

![Map and true-scale sections of the two waveform-linked bursts](figures/core_geometry.png)

The relocated close-up shows 23 waveform-linked events from November 26 onward. The catalog-only outlier and the earlier event remain in the full comparison. In dt.cc the December aftershock centroid is 0.11 km north-northeast and 0.27 km deeper than November's. The depth difference stays 0.27–0.30 km across the controls. The bootstrap interval is 0.256–0.286 km for these fixed sets of 13 and seven aftershocks. [Full catalog comparison](figures/relocation.png) · [Centroid and plane measurements](geometry_summary.json) · [Interactive view](../../docs/interactive/ocotillo2026_3d.html)

## Results

| Quantity | Snapshot A |
|---|---:|
| SCSN picked stations selected | 32 |
| HYPOINVERSE / dt.ct / dt.cc | 26 / 24 / 25 |
| dt.cc events with waveform links | 24 |
| P / S matched manual picks within 0.1 s | 90/93 / 121/165 |
| P / S median absolute time difference | 0.012 / 0.042 s |
| Median dt.cc 95% half widths, east / north / depth | 6 / 6 / 18 m |
| SKHASH preferred mechanisms | 25, including 18 A/B |

The ML 3.6 events are 111 m apart in dt.cc (95% bootstrap interval 36–177 m), with epicenters within 80 m across the phase and station distance controls. Their depth ordering changes with phase selection. Their quality A SKHASH mechanisms differ by a 12.4° Kagan angle. ComCat supplies automatic first-motion solutions and no waveform moment tensors for this window. [Anatomy values](anatomy.json) · [SKHASH mechanisms](skhash_mechanisms.csv) · [SCSN first motions](scsn_first_motions.csv)

Seven December aftershocks lie within 0.52 km of the reference hypocenter. Their free orthogonal plane strikes 24° and dips 89°, with considerable uncertainty from resampling the seven events. Median distances to the SCSN planes are 32 m for 40° and 162 m for 130°. The independent SKHASH solution also favors its NE-striking plane, at 50°/83°. Left-lateral slip on a steep NE cross-fault is geometrically plausible beside the right-lateral Coyote Mountain section of the Elsinore fault, with the connection and mapped assignment unresolved. The Manhattan Beach expansion test gives no evidence of growth in either burst. [Plane comparison](figures/plane_evidence.png) · [Fault-plane results](fault_plane.json) · [USGS Coyote Mountain record](https://earthquake.usgs.gov/static/lfs/nshm/qfaults/Reports/126f.pdf)

The focal mechanism plate shows all 17 quality A/B single SKHASH solutions in the waveform-linked core, in lower-hemisphere map and far-hemisphere section views. [Beachballs](figures/core_mechanisms.png) · [Event labels and solutions](core_mechanisms.csv)

A fixed-model HYPOINVERSE control gives median offsets from ComCat of +0.91 km with SCSN picks at equal P and S weights at all SCSN stations, and −0.05 km with one-quarter relative S weight. [Depth controls](depth_controls.csv)

The downloadable CSV includes all 26 events. Rows without a solution in a branch have blank location columns for that branch. The two extra dt.cc columns are the P and S waveform observation counts. [CSV column conventions](../../docs/outputs.md#a-relocated-catalog-in-one-file) · [Frozen ComCat query and hash](comcat_sequence.request.json)

Regenerate the core figures from the archived snapshot with `python examples/ocotillo2026/geometry.py`. Add `--pdf` for vector copies.
