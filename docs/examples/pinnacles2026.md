# Pinnacles 2026: the benchmark

The 176 USGS ComCat events within 15 km of the Mw 4.98 earthquake of 20 November 2026 (nc75468702, 06:49:16 UTC), on
the creeping section of the San Andreas fault near Pinnacles, California, from 1 to 27 November 2026.

This is PocketQuake-global's benchmark. The sequence lies on a well-mapped, near-vertical fault with stations on
both sides, and an independent high-precision relocation exists. Every stage can therefore be checked: the picks
against the network's analysts, the locations against the network's catalog, the fault trace and that independent
relocation.

![The stations by velocity model, and NCSN's catalog against PocketQuake-global's relocation](../images/pinnacles2026.png)

*Left: the 42 stations, by the model HYPOINVERSE uses for them, following NCSN: Gabilan for the Pacific side, Diablo
east of the fault. Middle and right: NCSN's catalog (open gray) and PocketQuake-global's cross-correlation relocation
(blue), in map view and along the fault.*

## In 3-D

<iframe src="../../interactive/pinnacles2026_3d.html" width="100%" height="680" style="border: 1px solid #ddd; border-radius: 4px;"
        title="pinnacles2026: interactive 3-D view of the relocated sequence" loading="lazy"></iframe>

*Interactive: the relocated sequence along the San Andreas fault, with the USGS Mww plane and the mapped fault trace at the surface. Seen nearly along the fault, the events form a thin, near-vertical band. Drag to rotate, scroll to zoom, double-click to reset. Hover over an event for its time,
magnitude and 95 % errors. Click a legend entry to hide or show it: **ComCat (the network's locations)** is hidden at
first; show it to compare the network's catalog with the relocation. True scale; depth below sea level; km from
ComCat's mainshock epicenter. [Open it full screen](../interactive/pinnacles2026_3d.html).*

## Settings

| | |
|---|---|
| data | NCEDC: NCSN's picks, the stations, the waveforms |
| stations | the 42 that NCSN picked within 60 km (21 accelerometers, 16 broadband, 5 short-period) |
| velocity model | NCSN's Bear Valley setup, `ncsn:gab`: Gabilan on the Pacific side, Diablo for the stations east of the fault, with NCSN's station delays and P-to-S ratios ([Velocity models](../velocity-models.md#a-region-with-two-models-across-a-fault)) |
| added stations | 10 stations east of the fault installed after NCSN's alternate list (2013), via `--alternate-extra` |
| onset window | pairs with an event of M ≥ 2 cross-correlated on the onset |

## Results

| | PocketQuake-global |
|---|---|
| P picks against NCSN's analyst picks | median 0.01 s; 94 % within 0.1 s (258 pairs) |
| S picks | median 0.03 s; 91 % within 0.1 s (75 pairs) |
| located | 176 of 176 by HYPOINVERSE (median RMS 0.19 s); 163 by HypoDD dt.ct; 172 by HypoDD dt.cc |
| focal mechanisms | 175; 77 of quality A or B; the mainshock 17° (Kagan angle) from the NC moment tensor |
| run time | 3 h 37 min end to end (6 workers): download about 30 min, picking 26 min, cross-correlation 61 min, bootstrap 74 min |

**What the relocation adds,** along the line of epicenters within 6 km of the mainshock:

| | NCSN catalog | PocketQuake-global (dt.cc) |
|---|---:|---:|
| scatter across the line (sd) | 1,124 m | 153 m |
| mainshock from the line | 1,964 m north-east | 3 m |
| aftershocks south-east of the mainshock | 83 % | 79 % |
| median distance south-west of the mapped fault trace | 2.16 km | 0.95 km |

The relocated sequence is a sharp line parallel to the fault, with the mainshock on it. The network's catalog puts the
mainshock about 2 km north-east of its own aftershock cloud.

## Against an independent relocation

LDEO relocates every NCSN event in real time (Waldhauser, 2009), from NCSN's picks and waveform cross-correlation,
relative to the events of its 1984–2021 base catalog. Its picks, stations, velocity model and reference events all
differ from PocketQuake-global's. The example keeps LDEO's lines for its events as of 28 November 2026.

![The same events in NCSN's catalog, LDEO's real-time DD catalog and PocketQuake-global](../images/pinnacles2026_ldeo_ddrt.png)

| the same 169 events | NCSN catalog | LDEO real-time DD | PocketQuake-global |
|---|---:|---:|---:|
| width across the fault (IQR/1.349)[^1] | 1,081 m | 160 m | 112 m |
| events more than 0.5 km off the line[^1] | 92 of 156 | 11 of 155 | 1 of 157 |
| median distance south-west of the fault trace | 2.17 km | 0.51 km | 0.95 km |
| plane fitted to the 151 aftershocks (dip, 95 % range) | 308/69 (61–77°) | 312/83 (71–90°) | 136/84 (82–86°) |

[^1]: Events from 4 km north-west to 7 km south-east of the mainshock.

- LDEO's events lie 518 m east, 75 m north and 399 m shallower than PocketQuake-global's (median); neither position is
  ground truth. After removing that offset, the same events differ by a median of 63 m along strike, 77 m across and
  216 m in depth.
- PocketQuake-global's line is narrower, and its aftershocks resolve the fault plane: 136/84, 2.1° from the USGS Mww
  plane (135/82).
- On that date LDEO had relocated 149 of the 152 events after the mainshock from NCSN's first, preliminary solutions,
  among them all 11 that it puts more than 0.5 km off the line.

## The rupture and the foreshocks

On the fault plane fitted to the 154 aftershocks (136/84), the aftershocks surround an area with none inside. The
largest enclosed aftershock-free ellipse is 3.0 km along strike by 1.47 km down dip, from the hypocenter, on its
north-west edge, to 3 km south-east. As an elliptical crack with the NC moment tensor's moment, its stress drop is
14.0 MPa.

Of the six foreshocks within 24 hours, two (5.8 h before) lie about 7 km south-east, beyond the rupture. The four of
the last hour surround the hypocenter within 0.4 km; the mainshock started between the two M 3 ones.

## The velocity model matters

NCSN's alternate list, which gives the Diablo model to stations east of the fault, was last updated in 2013. Without
the ten newer east-side stations added to it, those stations get the Pacific-side model, and their P picks arrive up
to 1.3 s late against it. The median HYPOINVERSE RMS then rises from 0.19 s to 0.28 s, and the relocated line moves
0.58 km to the south-west, with the same shape.

## Run it

```bash
./examples/pinnacles2026.sh                    # dry run: catalog, NCSN's picks, the 42 stations, the plan
CORES=6 ./examples/pinnacles2026.sh apply      # download and the whole chain
python examples/pinnacles2026/check.py         # your numbers beside the reference values
python examples/pinnacles2026/figure.py        # the figure at the top (PyGMT)
python examples/pinnacles2026/compare_ddrt.py  # the comparison with LDEO (PyGMT)
```

Needs about 170 GB of disk (157 GB of it the cross-correlation cache) and network access to NCEDC. The script
downloads NCSN's HYPOINVERSE package once and checks its SHA-256.

**Download the relocated catalog:**
[`pinnacles2026_relocated.csv`](https://raw.githubusercontent.com/seismoseo/PocketQuake-global/main/examples/pinnacles2026/pinnacles2026_relocated.csv):
176 events, 172 relocated with cross-correlation; median 95 % errors 9 m east, 8 m north and 21 m in depth.

Every input and file, with its provenance: [`examples/pinnacles2026/`](https://github.com/seismoseo/PocketQuake-global/tree/main/examples/pinnacles2026).
