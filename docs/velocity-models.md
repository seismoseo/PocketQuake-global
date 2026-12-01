# Velocity models

`--velmodel` sets the 1-D velocity model used by all three location programs: HYPOINVERSE (absolute locations), HypoDD
(relocation) and SKHASH (takeoff angles for the mechanisms). There are three kinds.

| `--velmodel` | what | used in |
|---|---|---|
| `con` | NCSN's Concord-Calaveras model, built in (Northern California) | San Ramon 2015 |
| `ncsn:<code>` | NCSN's own regional model, read from NCSN's HYPOINVERSE package, exactly as NCSN uses it | Pinnacles 2026 (`ncsn:gab`), Redwood Valley 2026 (`ncsn:maa`) |
| `layers.csv` | any layered model in a CSV file | Manhattan Beach 2026 (SCSN's Hadley-Kanamori model) |

!!! tip "Use the network's own model"
    Locations are easiest to compare with the network's catalog, and most likely to be right, when you use the model
    the network uses for that region. In Northern California that is NCSN's regional model (`ncsn:<code>`); in
    Southern California, SCSN's Hadley-Kanamori model (a CSV, below).

## Why at most 20 layers

HYPOINVERSE's layered models hold at most 20 layers, half-space included. Smooth (gradient) models, like NCSN's, are
therefore cut into constant-velocity layers for HypoDD and SKHASH. Each layer keeps the vertical travel time of the
part of the model it replaces, and the layers are placed where they matter most for first-arrival P times. For
NCSN's models the command prints the largest P-time error of the cut, measured against the smooth model for sources
1–15 km deep and distances up to 120 km.

## `con`: the Concord-Calaveras model

NCSN's CON model (Oppenheimer et al., 1993) is a gradient model: Vp 2.5 km/s at the surface, 4.7 at 2 km, 5.77 at
12 km, 6.12 at 24 km and 7.95 km/s below 26 km. It is cut into 20 layers: 5, 8, 5 and 1 in the four gradient
segments, plus the half-space (`--con-layers 5,8,5,1`). The cut differs from the gradient model by 8 ms (typical) and
28 ms (largest) in P travel time out to 120 km.

S velocities come from one Vp/Vs ratio, `--vpvs` (default 1.747). No station delays are used.

## `ncsn:<code>`: NCSN's own setup

NCSN locates Northern California earthquakes with a set of regional gradient models, each with station delays and its
own P-to-S relation. Its HYPOINVERSE package, published by NCEDC, holds them all, with a command file
(`multmod5a.hyp`) that says which model applies where. `--velmodel ncsn:<code>` reads model `<code>` from that file and
uses it exactly as NCSN does.

```bash
--velmodel ncsn:gab --ncsn-multmod work/ncsn_hypoinverse/multmod5a.hyp
```

The examples download NCSN's package once into `work/ncsn_hypoinverse/` and check it against its SHA-256:

```bash
curl -fsSL -o hypoinv-standalone.zip https://ncedc.org/pub/catalogs/ncsn/hypoinverse/hypoinv-standalone-20230210.zip
unzip hypoinv-standalone.zip -d work/ncsn_hypoinverse
```

### A region with two models across a fault

Along parts of the San Andreas fault NCSN uses two models: one for the stations on the Pacific side and an
*alternate* for the stations across the fault. `ncsn:gab` (Bear Valley) is the Gabilan model, with Diablo as the
alternate for the stations in NCSN's alternate list. PocketQuake-global gives:

- **HYPOINVERSE:** both models, their station delays, their P-to-S relations and the alternate-station list, read
  with NCSN's own commands (`CRT`, `DEL`, `PSM`, `ALT`);
- **HypoDD:** the slowness average of the two models, cut into at most 20 layers;
- **SKHASH:** takeoff angles traced through the average and through both models.

**Stations newer than NCSN's alternate list.** NCSN's list was last updated for stations installed up to spring 2013.
`--alternate-extra FILE` adds stations to it, one line per station in NCSN's format (`STA   NET  A`). In the
Pinnacles benchmark, ten stations east of the fault are newer than the list. With NCSN's list alone they get the
Pacific-side model: the median HYPOINVERSE RMS rises from 0.19 s to 0.28 s, and the relocated line moves 0.58 km to the
south-west, with the same shape.

### A region with one model

Elsewhere NCSN uses one model, e.g. `ncsn:maa` for the Maacama fault region (Redwood Valley). HYPOINVERSE then runs
NCSN's model in single-model mode, with its station delays and its P-to-S relation (for `maa`, S = 1.716 P + 0.557 s);
HypoDD and SKHASH get the model cut into layers. `--alternate-extra` does not apply.

### Vp/Vs

With `ncsn:` the default Vp/Vs for HypoDD is NCSN's own P-to-S ratio of the model; `--vpvs` overrides it.

## A layered model from a CSV file

```text
top_km,vp_km_s
0.0,5.5
5.5,6.3
16.0,6.7
32.0,7.8
```

This is SCSN's routine Hadley-Kanamori model (Hutton et al., 2010, Table 5), as the Manhattan Beach example uses it
(`examples/manhattanbeach2026/scsn_hk.csv`):

```bash
--velmodel examples/manhattanbeach2026/scsn_hk.csv --vpvs 1.73
```

- Columns `top_km` (depth of the layer's top) and `vp_km_s`; at most 20 rows; the last row is the half-space.
- S velocities come from `--vpvs` (default 1.747). No station delays are used.
- The model's name, as HYPOINVERSE's files are named, is the file name (up to 16 characters).

!!! note "Depths depend on the model and on how S is weighted"
    The pipeline weights S picks like P picks. In the Manhattan Beach example this puts the locations about 4 km
    deeper than SCSN's catalog with the same model; SCSN weights S at about a third of P. Relative positions are not
    affected. See [Known limitations](limitations.md).
