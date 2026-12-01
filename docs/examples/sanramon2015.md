# San Ramon 2015: the validation

The 30 largest events (M 2.55–3.6) of the October–November 2015 San Ramon swarm, east of San Francisco Bay. The swarm
has two independent references: NCSN's analyst picks, and LDEO's double-difference catalog NCAeqDD v202112.1
(Waldhauser & Schaff, 2008), whose relative errors are about 13 m. It was run with v0.1.0, with the built-in CON model
and without the onset window.

## Settings

| | |
|---|---|
| catalog | ComCat query, box 37.75–37.83° N, 122.01–121.91° W, 1 October to 1 December 2015; the 30 largest events (`--largest 30`) |
| data | NCEDC |
| stations | 174 that the network picked within 60 km (NC 99, NP 52, BK 21, PB 2; 145 accelerometers) |
| velocity model | NCSN's Concord-Calaveras (`con`), Vp/Vs 1.747 |
| onset window | off (`--onset-mag none`) |

## Picks

At the stations used, PhaseNet+ found 96 % of the analysts' P picks within 0.5 s and 88 % within 0.1 s (median 10 ms
early), and 97 % of the S picks within 0.5 s, 83 % within 0.1 s.

## Shape of the cluster

The median difference from LDEO's catalog on the same 30 events, after removing each catalog's centroid, horizontal /
vertical:

| solution | shape (m) | neighbour scale (m) |
|---|---:|---:|
| NCSS routine catalog (the input) | 276 / 626 | 397 / 936 |
| NCEDC double-difference catalog | 189 / 275 | 284 / 306 |
| SeisComP rtDD with cross-correlation (all 685 events, analyst picks) | 133 / 125 | 129 / 128 |
| **PocketQuake-global, cross-correlation (these 30 events, automatic picks)** | **147 / 123** | **145 / 124** |

From 30 events and automatic picks, PocketQuake-global agrees with LDEO about as well as a real-time
double-difference system that used all 685 events and the analysts' picks.

## Run it

```bash
./examples/sanramon2015.sh                       # dry run: catalog, the network's picks, the stations, the plan
LARGEST=30 ./examples/sanramon2015.sh apply      # the 30 largest events
./examples/sanramon2015.sh apply                 # all 680 events (an estimated day of GPU time for the cross-correlation)
```

The script passes `--onset-mag none`, as validated; the default since v0.3.0 is 2.0.
