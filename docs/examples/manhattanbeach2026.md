# Manhattan Beach 2026: offshore, and followed as it grew

The USGS ComCat events within 10 km of the Mw 5.01 earthquake of 28 November 2026 (ci41581136, 17:30:29 UTC), offshore
Los Angeles, from 30 days before it to 2.0 days after it.

This example is the other kind of case from the [benchmark](pinnacles2026.md):

- **A thrust under the sea.** Both nodal planes dip, and every station lies on land, on one side (azimuthal gap about
  125°).
- **Southern California:** the network's picks, the stations and the waveforms come from SCEDC, with SCSN's routine
  velocity model.
- **A sequence still going on.** The run was made 5.6 h after the mainshock (85 events), then extended with
  [`--augment`](../augment.md) to 14.3 h (116 events) and to 2.0 days (165 events).

It shows what the package resolves when the network is one-sided, how a growing sequence is followed, and whether the
aftershocks lie on one fault plane or two.

![Map with the moment tensors, and the section looking WNW along the strike of the NE-dipping nodal plane](../images/manhattanbeach2026.png)

*Left: map in km from the relocated hypocenter, with the moment tensors posted in ComCat. Right: the true-scale section
looking WNW along the strike of the NE-dipping USGS Mww nodal plane. The two nodal planes form an X through the
hypocenter; the beachballs are drawn as seen in the section, so their nodal lines run parallel to it.*

## In 3-D

<iframe src="../../interactive/manhattanbeach2026_3d.html" width="100%" height="680" style="border: 1px solid #ddd; border-radius: 4px;"
        title="manhattanbeach2026: interactive 3-D view of the relocated sequence" loading="lazy"></iframe>

*Interactive: the relocated sequence (snapshot C) with both nodal planes of the USGS Mww. Seen along their strike, the planes form an X through the hypocenter; the burst of 30 November sits apart, about 6 km away. Drag to rotate, scroll to zoom, double-click to reset. Hover over an event for its time,
magnitude and 95 % errors. Click a legend entry to hide or show it: **ComCat (the network's locations)** is hidden at
first; show it to compare the network's catalog with the relocation. True scale; depth below sea level; km from
ComCat's mainshock epicenter. [Open it full screen](../interactive/manhattanbeach2026_3d.html).*

## Settings

| | |
|---|---|
| data | SCEDC: SCSN's picks, the stations, the waveforms (`--data-service SCEDC`) |
| stations | the 89 that SCSN picked within 60 km (CI 60, CE 21, NP 8) |
| velocity model | SCSN's routine Hadley-Kanamori model, Vp/Vs 1.73, no station delays, from a CSV ([Velocity models](../velocity-models.md#a-layered-model-from-a-csv-file)) |
| snapshots | A: 85 events (5.6 h); B: 116 (14.3 h); C: 165 (2.0 days), each a frozen ComCat export |

## Results (snapshot C)

| | |
|---|---|
| P picks against SCSN's analyst picks (681 pairs) | median 0.022 s; 83.4 % within 0.1 s: 98.2 % where SCSN labels the onset impulsive, 72.7 % where it labels it emergent |
| S picks (599 pairs) | median 0.088 s; 53.3 % within 0.1 s |
| located | 165 of 165 by HYPOINVERSE (median RMS 0.35 s); 162 by HypoDD dt.ct; 159 by dt.cc |
| depth against SCSN's catalog | 4.1 km deeper (median 16.3 against 12.0 km); see below |
| focal mechanisms | none of quality A or B: first motions from one side do not resolve them; the mainshock's is 84° from the USGS Mww. Use the moment tensors |

## A burst of events away from the aftershocks

On 30 November, 40–43 h after the mainshock, seven events of M 1.4–2.5 occurred **6.2 km from the relocated
hypocenter**, about 5 km ENE of the mainshock and 1.4 km shallower, near the coast. The main aftershock cloud ends at
4.1 km. HypoDD relocated them in the same cluster as the rest, so their offset is measured. Whether the burst was
triggered by the mainshock or is independent needs a later snapshot.

## One fault plane or two?

The aftershocks lie close to the NE-dipping nodal plane (303/43): a median 0.26 km from it, against 0.83 km from the
SSW-dipping one. A single plane leaves them scattered by 260–340 m, more than their location errors, so the example
asks whether two planes describe them better. It splits them into two groups, fits a plane to each, and tests the
split against 500 synthetic clouds that are one noisy plane.

![The two-plane split: map, the planes edge-on along their intersection line, distances, poles, null test](../images/manhattanbeach2026_planes.png)

| | snapshot B (104 aftershocks) | snapshot C (152) | C without the burst (145) |
|---|---|---|---|
| plane A | 100/22 | 94/18 | 97/20 |
| plane B | 319/30 | 308/18 | 307/18 |
| RMS ratio, two planes / one (single-plane clouds) | 0.455 (0.535–0.616) | 0.382 (0.549–0.620) | 0.54 |
| stability (95 % of resamples) | 4° and 15° | 7° and 5° | 32° and 8° |
| angle between the planes | 49.5° | 34.6° | 37.2° |
| verdict | conjugate planes | several planes | one plane, or an unresolved volume |

**Reading.** In the first 14 hours the aftershocks split into two crossing planes, oriented like the two nodal planes
of the moment tensor but gentler, and the mainshock started on the NE-dipping one. With two days of aftershocks that
picture fades. The split still passes, but only because the burst anchors one group; without the burst, the main cloud
does not split. The later aftershocks fill the space between the two planes. What holds in every snapshot is a gently
dipping cloud close to the NE-dipping nodal plane, with the mainshock on it.

![The sequence on the NE-dipping nodal plane, seen face-on from the hanging wall, with time windows](../images/manhattanbeach2026_plane2.png)

*The sequence on the NE-dipping nodal plane, seen face-on from the hanging wall (along strike to the right is WNW, up
is up-dip). The dashed circle is the mainshock's crack size at 3 MPa, for scale; the windows below show the sequence
in time. 129 of the 152 aftershocks lie up-dip of the hypocenter.*

## What it shows about the package

- **Picks:** where the analysts call the onset impulsive, PhaseNet+ agrees with them closely (98 % within 0.1 s).
  Where they call it emergent, which here is most P and nearly all S picks, much less often.
- **Mechanisms from first motions are not resolved** when every station lies on one side. Use moment tensors.
- **Depths are about 4 km deeper than SCSN's** with the same model, because S picks are weighted like P picks; SCSN
  weights S at about a third. Compare relative positions.
- **`--augment` followed the sequence** three times without picking an event twice; the existing events' locations and
  cross-correlation data came out identical each time.

## Run it

```bash
./examples/manhattanbeach2026.sh                          # dry run: snapshot A, SCSN's picks, the 89 stations
CORES=2 ./examples/manhattanbeach2026.sh apply            # snapshot A (85 events)
CORES=2 ./examples/manhattanbeach2026.sh augment apply    # add snapshot B
CORES=6 ./examples/manhattanbeach2026.sh augment c apply  # add snapshot C: the reference run
python examples/manhattanbeach2026/check.py               # your numbers beside the reference values
python examples/manhattanbeach2026/figure.py              # the three figures
```

Run times of the reference run: 4 h 3 min, 5 h 24 min and 4 h 51 min. Needs network access to SCEDC and a lot of
disk: about 225 GB after snapshot A, most of it the cross-correlation cache, which grows with every augmentation
(316 GB after C). Delete the cache when you are done ([Outputs](../outputs.md#disk)).

**Download the relocated catalog:**
[`manhattanbeach2026_relocated.csv`](https://raw.githubusercontent.com/seismoseo/PocketQuake-global/main/examples/manhattanbeach2026/manhattanbeach2026_relocated.csv):
165 events (snapshot C), 159 relocated with cross-correlation; median 95 % errors 81 m east, 65 m north and 92 m in
depth.

Every input and file, with the full analysis: [`examples/manhattanbeach2026/`](https://github.com/seismoseo/PocketQuake-global/tree/main/examples/manhattanbeach2026).
