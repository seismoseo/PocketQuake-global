# Les Diablerets 2026: a swarm in the Swiss Alps

A swarm of small earthquakes near Les Diablerets in the western Swiss Alps, in autumn 2026. The catalog holds the 47
earthquakes of the Swiss Seismological Service (SED) within 3 km of the swarm's centroid from 1 September 2026, M −0.20
to 3.54. The largest is an MLhc 3.54 on 22 October 2026 (the ML 3.54 below).

What this example adds:

- **Data from outside the US.** It uses SED's own catalog (the FDSN text format of its event service) and SED's
  manual picks. Waveforms come from each network's own EIDA data centre (`--data-service eida-routing`).
- **Stations high above sea level.** They stand 0.37 to 4.35 km above sea level. The velocity model's surface is set
  at their median elevation, 1.2 km.
- **A published regional model:** Bagagli et al. (2025)'s minimum 1-D P model for the Alps, with Vp/Vs from SED's
  picks.
- **No published mechanism.** SED's event record of the ML 3.54 has none. The events' arrangement and this run's
  mechanisms are the evidence for the fault plane.

![Stations, and every event in SED's catalog and in this relocation](../images/lesdiablerets2026_overview.png)

*(a) The stations: white, the 62 whose waveforms were used; gray, the 15 of the restricted network 9S. (b) Every event
in SED's catalog (open) and in this relocation (blue). (c, d) True-scale sections through the ML 3.54's relocated
hypocenter, along the strikes of its two nodal planes; dashed, the model's surface.*

## In 3-D

<iframe src="../../interactive/lesdiablerets2026_3d.html" width="100%" height="680" style="border: 1px solid #ddd; border-radius: 4px;"
        title="lesdiablerets2026: interactive 3-D view of the relocated swarm" loading="lazy"></iframe>

*Interactive: the relocated swarm with the two nodal planes of this run's SKHASH mechanism of the ML 3.54, ENE (74/84)
and NNW (343/82). Seen from the west-south-west, along the ENE plane, the events line up on it. Drag to rotate, scroll
to zoom, double-click to reset. Hover over an event for its time, magnitude and 95 % errors. Click a legend entry to
hide or show it: **SED (the network's locations)** and the two relocated events farther than 1 km are hidden at
first. True scale; depth below sea level; km from SED's epicenter of the ML 3.54.
[Open it full screen](../interactive/lesdiablerets2026_3d.html).*

## Settings

| | |
|---|---|
| catalog | SED's, FDSN text format (`--catalog-csv` reads it); its event ids choose SED's pick service ([Catalogs](../data.md#an-fdsn-event-services-text-export-eg-seds)) |
| data | `--data-service eida-routing`: ETH, RESIF, INGV, each for its own networks ([The data service](../data.md#the-data-service)) |
| stations | the 77 SED picked within 60 km (three components, 100 samples/s or more); waveforms from 62. The 15 others belong to the temporary network 9S, whose data are restricted |
| velocity model | Bagagli et al. (2025), its surface at 1.2 km above sea level, from a CSV ([Velocity models](../velocity-models.md#a-layered-model-from-a-csv-file); [Known limitations](../limitations.md)) |
| Vp/Vs | 1.68, from SED's picks: 1.678 (95 %: 1.669–1.686) over 578 station-event pairs |
| onset window | pairs with an event of M ≥ 2 cross-correlated on the onset |

![The run's velocity model and Vp/Vs](../images/lesdiablerets2026_velmodel.png)

*(a) The P model below sea level: gray, as published; blue, the run's model from its surface at 1.2 km above sea
level; ticks, the station elevations. (b) SED's S times against its P times, each less its event's mean.*

## Results

- **Picks.** PhaseNet+ P picks against SED's manual picks: median 0.016 s, 95.5 % within 0.1 s over 489 pairs. S
  picks: median 0.027 s, 85.7 % within 0.1 s over 421 pairs.
- **Locations.**
  - HYPOINVERSE located 45 of the 47 events (median RMS 0.12 s). HypoDD dt.ct relocated 39, dt.cc 42, of which 39
    have cross-correlation data. The five left out are the four smallest events and the eighth smallest.
  - The dt.cc bootstrap's 95 % half-widths are 4, 5 and 22 m (median; east, north, depth).
  - Both HypoDD steps ended with LSQR after their SVD runs hung ([Known limitations](../limitations.md)).
- **Against SED's catalog.** The relocated centroid lies 0.80 km from SED's, at nearly the same depth: median 4.04 km
  below sea level, against 4.11 km. After removing each cloud's centroid, the same events differ by a median 167 m
  horizontally and 302 m vertically.
- **Mechanisms.** SKHASH solved 14 events. Seven are of quality A or B with a single solution: all strike-slip, within
  8–20° (Kagan) of the ML 3.54's 74.3/84.0/−171.7 (quality A, 54 polarities).

## The swarm and its fault plane

![The swarm close up](../images/lesdiablerets2026_swarm.png)

*The 39 events with cross-correlation data, in metres from the ML 3.54's relocated hypocenter, coloured by period.
(a) Map with the ML 3.54's two nodal planes. (b) The section across the ENE plane. (c) The distance along the ENE
plane against days after the ML 3.54. Bars: 95 % bootstrap errors.*

- **The events lie on a steep ENE-striking plane.**
  - The plane fitted through the 39 tied events is 256.6/78.0 (strike 254–259°, 16–84 %). The events lie a median
    21 m from it.
  - It strikes like the ML 3.54's ENE nodal plane (18° between them) and lies 85° from the NNW plane.
  - The events lie a median 38 m from the ENE plane through the ML 3.54, and 129 m from the NNW plane.
  - On the ENE plane, the ML 3.54's slip is right-lateral.
- **The swarm spread eastward after the ML 3.54.**
  - The seven events before it lie up to 116 m to its WSW (median 97 m).
  - In the first two days after it, the events reached 395 m to the ENE. The first one more than 250 m away came
    1.5 h after the ML 3.54.
  - From 24 October to 12 November the events reach both ends (152 m WSW to 389 m ENE). The five from 13 November lie
    from 166 m WSW to 112 m ENE.
- **SED's positions of the same events** give a plane of similar strike (267.0/79.4), with the events a median 91 m
  from it.

![The reliable mechanisms](../images/lesdiablerets2026_mechanisms.png)

*(a) Where the seven reliable mechanisms are, numbered by time. (b) The mechanisms, lower hemisphere, with their
Kagan angles to the ML 3.54's.*

## Run it

```bash
./examples/lesdiablerets2026.sh                  # dry run: catalog, SED's picks, the 77 stations, the plan
CORES=2 ./examples/lesdiablerets2026.sh apply     # download and the whole chain
python examples/lesdiablerets2026/check.py        # your numbers beside the reference values
python examples/lesdiablerets2026/figure.py       # the five figures
```

Needs a GPU that PyTorch can use, about 80 GB of disk (72 GB of it the cross-correlation cache) and network access to
SED's event service and the EIDA data centres. Run times of the reference run: picking 13 min; HypoDD dt.ct 5 min;
cross-correlation of 990 event pairs 17 min; HypoDD dt.cc 5 min; mechanisms 2.5 min; location bootstrap 3 min.

**Download the relocated catalog:**
[`lesdiablerets2026_relocated.csv`](https://raw.githubusercontent.com/seismoseo/PocketQuake-global/main/examples/lesdiablerets2026/lesdiablerets2026_relocated.csv):
47 events, 42 relocated by dt.cc, 39 of them with cross-correlation data; median 95 % errors 4 m east, 5 m north and
22 m in depth; every depth below sea level.

Every input and file, with the full analysis: [`examples/lesdiablerets2026/`](https://github.com/seismoseo/PocketQuake-global/tree/main/examples/lesdiablerets2026).
