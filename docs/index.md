# PocketQuake-global

**From an earthquake catalog anywhere to relocated hypocenters, focal mechanisms and a summary notebook.**

!!! info inline end "Version"
    **v0.3.3** &middot; [Changelog](https://github.com/seismoseo/PocketQuake-global/blob/main/CHANGELOG.md) &middot; [GitHub](https://github.com/seismoseo/PocketQuake-global)

Give PocketQuake-global a list of earthquakes, for example a USGS ComCat export of an aftershock sequence, or the
text export of another network's FDSN event service (such as the Swiss Seismological Service's). It then:

1. asks the seismic network that located those events for its own phase picks;
2. selects the stations the network picked, and downloads their waveforms from an FDSN data centre;
3. picks P and S arrivals again with a deep-learning picker (PhaseNet+);
4. locates every event (HYPOINVERSE), and relocates them relative to one another (HypoDD), first from catalog
   differential times and then from waveform cross-correlation;
5. computes first-motion focal mechanisms (SKHASH);
6. writes an executed results notebook and a PDF summary of the run.

One command does all of this. Nothing needs an account or a login: the stations, picks and waveforms come from
public FDSN web services through ObsPy.

![The 2026 Pinnacles sequence: the stations by velocity model, and NCSN's catalog against PocketQuake-global's relocation](images/pinnacles2026.png)

*The benchmark, the November 2026 Pinnacles sequence on the creeping San Andreas fault. Left: the 42 stations, by the
velocity model HYPOINVERSE uses for them. Middle and right: the network's catalog (open gray) and
PocketQuake-global's cross-correlation relocation (blue). The relocated events form a sharp line along the fault.*

## What you get

- **Relative locations at the scale of tens of metres.** In the Pinnacles benchmark, the scatter across the fault
  drops from 1.1 km in the network catalog to 0.15 km, and the mainshock moves onto its aftershock line.
- **Every result with its error.** Bootstrap resampling of the differential times gives each relocated event 95 %
  error bars in east, north and depth.
- **Checks against the network.** Your automatic picks are compared with the network's analyst picks, and your
  locations with its catalog.
- **A sequence followed as it grows.** `--augment` adds the events of a newer catalog to a finished run without
  picking the old ones again.
- **A downloadable catalog.** Each example ships its relocated catalog as one CSV with a row per event.

## The examples

<div class="grid cards" markdown>

- :material-map-marker-radius: **[Pinnacles 2026](examples/pinnacles2026.md)** — the benchmark

    ---

    176 events, Mw 4.98, creeping San Andreas fault. Northern California data; the network's own two-model velocity
    setup across the fault. Compared with an independent real-time double-difference catalog.

- :material-earth: **[Les Diablerets 2026](examples/lesdiablerets2026.md)** — outside California

    ---

    47 events of a swarm in the Swiss Alps, ML 3.54. The Swiss network's catalog and picks, waveforms from European
    (EIDA) data centres, a published Alpine model, and stations up to 4.35 km above sea level.

- :material-waves: **[Manhattan Beach 2026](examples/manhattanbeach2026.md)** — offshore, one-sided

    ---

    165 events, Mw 5.01 thrust under the sea, every station on land. Southern California data. Followed over two days
    with `--augment`; one fault plane or two?

- :material-image-filter-hdr: **[Redwood Valley 2026](examples/redwoodvalley2026.md)** — a long sequence

    ---

    381 events over five months, Mw 5.59 strike-slip beside the creeping Maacama fault. The network's single-model
    region; a fault plane that dips, not a vertical one.

- :material-vector-line: **[Ocotillo 2026](examples/ocotillo2026.md)** — three nearby bursts

    ---

    49 events in three bursts after an ML 3.61, an ML 3.64 and an ML 3.77 within 0.4 km of each other, beneath the
    Elsinore fault zone; the last burst added with `--augment`. Southern California data.

</div>

Each example page has an interactive 3-D view of the relocated sequence: rotate it, zoom in, and compare it with the
network's own catalog.

[All examples, side by side](examples/index.md){ .md-button }

## Get started

<div class="grid cards" markdown>

- :material-rocket-launch: **[Quickstart](quickstart.md)** — install, then run an example in two commands
- :material-cog: **[Installation](install.md)** — environment, GPU, the four external tools
- :material-sitemap: **[How it works](how-it-works.md)** — the stages, and where each result lands
- :material-console: **[Command reference](cli.md)** — every option of `pocketquake-global`

</div>

## Where the data come from

| | source |
|---|---|
| event list | USGS ComCat (a CSV export, or a query by box and time), or an FDSN event service's text export (e.g. SED's) |
| phase picks of the network | the network's FDSN event service: NCEDC for Northern California (`nc`, `bk` event ids), SCEDC for Southern California (`ci`), SED for Switzerland (`smi:ch.ethz.sed/...`), or one you name |
| stations, responses, waveforms | an FDSN station and dataselect service (default NCEDC; SCEDC for Southern California), or each network's own EIDA data centre in Europe (`eida-routing`) |
| velocity model | a built-in Northern California model, NCSN's own regional models, or any layered model in a CSV file |

The processing after the download is [PocketQuake](https://github.com/seismoseo/PocketQuake)'s relocation pipeline,
which PocketQuake-global includes as a submodule. You do not need to know PocketQuake to use this package; see
[PocketQuake and PocketQuake-global](pocketquake.md) for how the two relate.
