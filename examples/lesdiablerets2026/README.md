# The Les Diablerets 2026 example

A swarm of small earthquakes near Les Diablerets in the western Swiss Alps, in autumn 2026. The catalog holds the 47
earthquakes of the Swiss Seismological Service (SED) within 3 km of the swarm's centroid from 1 September 2026, as
SED's event service gave them on 1 December 2026, M −0.20 to 3.54. The largest is an MLhc 3.54 on 22 October 2026 at
08:45:29 UTC (called the ML 3.54 below).

What this example adds beside the four Californian ones ([Pinnacles](../pinnacles2026/README.md),
[Manhattan Beach](../manhattanbeach2026/README.md), [Redwood Valley](../redwoodvalley2026/README.md),
[Ocotillo](../ocotillo2026/README.md)):
- **Data from outside the US.**
  - SED's own catalog, read in the FDSN text format of its event service.
  - SED's manual picks.
  - Waveforms from each network's own EIDA data centre (`--data-service eida-routing`): ETH for the Swiss networks,
    RESIF for the French and INGV for the Italian.
- **Stations high above sea level.** The 77 stations of the station table lie 0.37 to 4.35 km above sea level.
  HYPOINVERSE, HypoDD and SKHASH put every station on the velocity model's surface, so the surface is set at the
  stations' median elevation, 1.2 km above sea level (`velmodel.py`).
- **A published regional model.** It is the minimum 1-D P model of Bagagli et al. (2025) for the Alps, with Vp/Vs
  measured from SED's own picks.
- **No published mechanism.** SED's event record of the ML 3.54 has no focal mechanism and no moment tensor. This
  run's mechanisms, and the arrangement of the events, are the only evidence for the fault plane here.

## Run it

From the repository root, with the environment and tools of the main README's Install section:

```bash
./examples/lesdiablerets2026.sh                  # dry run: catalog, SED's picks, the 77 stations, the plan
python examples/lesdiablerets2026/velmodel.py     # the model's surface and Vp/Vs (already in this folder)
CORES=2 ./examples/lesdiablerets2026.sh apply     # download and the whole chain
python examples/lesdiablerets2026/check.py        # this run's numbers beside the reference values
python examples/lesdiablerets2026/figure.py       # the five figures, into work/lesdiablerets2026a/
```

Or open [`lesdiablerets2026.ipynb`](lesdiablerets2026.ipynb) from this folder: the same numbers and figures in one
notebook, through the same functions.

**Needs:**
- a GPU that PyTorch can use;
- network access to SED's event service (eida.ethz.ch) and to the EIDA data centres;
- about 80 GB of disk: 72 GB of cross-correlation trace cache and about 4 GB of waveforms, twice.

**Run times of the reference run** (6 cross-correlation workers):

| step | time |
|---|---|
| download | about 30 s per event, 2 events at a time (the reference download was restarted, so its total was not timed) |
| picking | 13 min |
| HypoDD dt.ct | 5 min, nearly all of it the 300 s that a hung SVD run is given before LSQR takes over (below) |
| cross-correlation (990 pairs, 62 stations) | 17 min |
| HypoDD dt.cc | 5 min, the same |
| mechanisms | 2.5 min |
| location bootstrap | 1 min (dt.ct) + 2 min (dt.cc) |

## The files

| file | what it is |
|---|---|
| [`../lesdiablerets2026.sh`](../lesdiablerets2026.sh) | the run: every setting of the example in one place |
| `sed_catalog.txt` (+ `.request.json`) | SED's catalog as its event service returned it on 1 Dec 2026 (FDSN text), unchanged |
| `bagagli2025_min1d.mod` (+ `.request.json`) | Bagagli et al. (2025)'s minimum 1-D P model, unchanged from its Zenodo archive (VELEST format, layer tops below sea level; CC BY 4.0) |
| `bagagli2025_datum.csv`, `vpvs_wadati.json` | written by `velmodel.py`: the model below its surface at 1.2 km above sea level, and Vp/Vs from SED's picks |
| `sed_2026uxrysn_event.request.json` | SED's full event record of the ML 3.54 (all origins and magnitudes): its query, SHA-256, and that it holds no focal mechanism and no moment tensor (the 215 kB record itself is not kept) |
| `lesdiablerets2026.ipynb` | the numbers and figures in one notebook (committed as executed on the reference run) |
| `lesdiablerets2026_relocated.csv` | **the relocated catalog** of the reference run, one row per SED event, every depth in km below sea level; the network's columns are `sed_latitude`, `sed_longitude`, `sed_depth_km` (otherwise as for Pinnacles) |
| `reference.json` | the reference values that `check.py` prints beside a run's own |
| `check.py` | the numbers of a run (and `--write-catalog`, the relocated catalog): picks against SED's manual picks, located events and the HypoDD solver used, locations against SED's catalog, the planes through the events, the ML 3.54's two nodal planes, the swarm in time, the mechanisms |
| `geometry.py` | positions from the ML 3.54's relocated hypocenter, depths below sea level, plane coordinates, the ML 3.54's two nodal planes, faulting style, Kagan angles, the four periods of the swarm |
| `velmodel.py` | the model's surface and Vp/Vs (above) |
| `figure.py` | the five figures: the velocity model; stations and every event; against SED's catalog; the swarm close up; the mechanisms |

Each `.request.json` records where its file came from (URL or record), when it was retrieved, and its SHA-256.

## Settings

| | |
|---|---|
| catalog | SED's, FDSN text format; its event ids choose SED's pick service (ETH) |
| data | `--data-service eida-routing`: each network from its own EIDA data centre |
| stations | the 77 SED picked within 60 km (three components, 100 samples/s or more); waveforms from 62 of them. The other 15 belong to the temporary network 9S, whose data are restricted |
| velocity model | Bagagli et al. (2025), surface 1.2 km above sea level, from a CSV ([Velocity models](../../docs/velocity-models.md#a-layered-model-from-a-csv-file)) |
| Vp/Vs | 1.68: SED's S times against its P times, one line with its own intercept per event, gives 1.678 (95 %: 1.669–1.686) over 578 station-event pairs of 46 events (`velmodel.py`) |
| onset window | pairs with an event of M ≥ 2 cross-correlated on the onset |

Depths from the pipeline are below the model's surface. Depth below sea level = pipeline depth − 1.2 km; `check.py`,
the figures and the relocated catalog give depths below sea level.

## Results of the reference run

- **Picks.** PhaseNet+ P picks against SED's manual picks (per event and station, SED's first P: Pg or P): median
  0.016 s, 95.5 % within 0.1 s, over 489 pairs of 45 events. S picks: median 0.027 s, 85.7 % within 0.1 s, over 421
  pairs. SED gives no onset quality, so impulsive and emergent onsets are not told apart.
- **Locations.**
  - HYPOINVERSE located 45 of the 47 events (median RMS 0.12 s). HypoDD dt.ct relocated 39, dt.cc 42, of which 39
    have cross-correlation data.
  - The five events dt.cc left out are the four smallest of the catalog (M −0.20 to 0.11) and the eighth smallest
    (M 0.25). HYPOINVERSE did not locate two of them, and placed the other three 9.4–14.7 km from SED's epicenters,
    near the model's surface, where HypoDD dropped them.
  - The dt.cc bootstrap's 95 % half-widths are 4, 5 and 22 m (median; east, north, depth).
  - **Both HypoDD steps ended with LSQR.** In each, HypoDD's SVD solver hung in its second iteration. The pipeline
    stops an SVD iteration that runs longer than 300 s and 50 times the slowest earlier one, then solves with LSQR
    and adaptive damping, as it does when SVD exceeds its size limit.
- **Against SED's catalog.** The relocated centroid lies 0.80 km from SED's (0.58 km west, 0.55 km south), at nearly
  the same depth: a median 4.04 km below sea level, against SED's 4.11 km. After removing each cloud's centroid, the
  same events differ by a median 167 m horizontally and 302 m vertically.
- **The swarm.**
  - The 39 events tied by cross-correlation lie within 467 m of the ML 3.54, along its ENE nodal plane, from 166 m
    west-south-west of it to 395 m east-north-east.
  - The seven events before the ML 3.54 lie up to 116 m to its WSW (median 97 m).
  - In the first two days after it, the events reached 395 m to the ENE. The first one more than 250 m away came 1.5 h
    after the ML 3.54.
  - From 24 October to 12 November the events reach both ends (152 m WSW to 389 m ENE). The five from 13 November lie
    from 166 m WSW to 112 m ENE.
  - The ML 3.54's own position is the least certain of the tied events: 95 % half-widths 64, 43 and 205 m (east,
    north, depth).
- **The fault plane.**
  - The plane fitted through the 39 tied events is 256.6/78.0 (strike 254–259°, 16–84 % over 1,000 resamples of the
    events). The events lie a median 21 m from it.
  - It strikes like the ML 3.54's ENE nodal plane (74/84/−172, SKHASH): the two planes are 18° apart, and the plane is
    85° from the NNW nodal plane (343/82/−6). The events lie a median 38 m from the ENE plane through the ML 3.54,
    against 129 m from the NNW plane.
  - On the ENE plane, the ML 3.54's slip is right-lateral strike-slip.
  - SED's positions of the same events give a plane of similar strike, 267.0/79.4 (strike 257–275°), with the events a
    median 91 m from it.
  - Through all 42 relocated events, the plane is not resolved (strike 276–395°). The three events without
    cross-correlation data lie 0.60–2.77 km from the ML 3.54, with 95 % half-widths of 221–1,520 m, and they decide
    that fit.
- **Mechanisms.**
  - SKHASH solved 14 events. Seven are of quality A or B with a single solution, all strike-slip, within 8–20°
    (Kagan) of the ML 3.54's.
  - The ML 3.54: 74.3/84.0/−171.7, quality A from 54 polarities.

**What this example does not settle:**
- the five smallest events left out (above): a quality screen of HYPOINVERSE's solutions, or SED's locations as
  HypoDD's starting points, might keep them; neither is part of the package;
- which plane slipped: the arrangement of the tied events points to the ENE plane, and the first motions alone cannot
  choose;
- a check of the mechanisms against another agency's: SED's event record has none;
- the stations' elevations: every station sits on the model's surface at 1.2 km above sea level, though they lie
  between 0.37 and 4.35 km.

![The run's velocity model and Vp/Vs](../../docs/images/lesdiablerets2026_velmodel.png)

**`lesdiablerets2026_velmodel.png`.** (a) Bagagli et al. (2025)'s minimum 1-D P model against depth below sea level:
gray, as published from sea level; blue, the run's model, from its surface at 1.2 km above sea level (vermilion line);
ticks, the station elevations. (b) SED's S times against its P times, each less its event's mean; the line's slope is
Vp/Vs.

![Stations, and every event in SED's catalog and in this relocation](../../docs/images/lesdiablerets2026_overview.png)

**`lesdiablerets2026_overview.png`.** (a) The stations: white, the 62 whose waveforms were used; gray, the 15 of
network 9S. (b) Every event in SED's catalog (open) and in this relocation (blue); symbol size grows with magnitude.
(c, d) True-scale sections through the ML 3.54's relocated hypocenter (star), along the strikes of its two nodal
planes, with every event; dashed, the model's surface.

![Against SED's catalog, each cloud less its centroid](../../docs/images/lesdiablerets2026_vs_sed.png)

**`lesdiablerets2026_vs_sed.png`.** The 42 events relocated by dt.cc, in SED's catalog (open gray) and in this run
(blue; open: the three relocated with catalog differential times only), each cloud less its own centroid and tied
event by event: (a) map; (b, c) sections along the strikes of the ML 3.54's ENE and NNW planes.

![The swarm close up](../../docs/images/lesdiablerets2026_swarm.png)

**`lesdiablerets2026_swarm.png`.** The 39 events with cross-correlation data, in metres from the ML 3.54's relocated
hypocenter, coloured by period. (a) Map with the ML 3.54's two nodal planes. (b) The section across the ENE plane,
which is the line through 0 at its dip. (c) The distance along the ENE plane against days after the ML 3.54. Bars: the
95 % bootstrap errors.

![The reliable mechanisms](../../docs/images/lesdiablerets2026_mechanisms.png)

**`lesdiablerets2026_mechanisms.png`.** (a) Where the seven reliable mechanisms are (numbered by time), over the events
with cross-correlation data and the ML 3.54's two nodal planes. (b) The mechanisms, lower hemisphere, with each one's
time, magnitude, quality, strike/dip/rake and Kagan angle to the ML 3.54's.
