# Following a growing sequence

An aftershock sequence keeps going after your first run. `--augment` adds the events of a newer catalog to a finished
run, without downloading or picking the old events again.

```bash
pocketquake-global --name mysequence --region MySequence --work work/mysequence \
    --catalog-csv newer_comcat_export.csv <the options the run was built with> --augment          # dry run: lists the new events
pocketquake-global --name mysequence --region MySequence --work work/mysequence \
    --catalog-csv newer_comcat_export.csv <the options the run was built with> --augment --apply  # adds them
```

Pass the **same options** the run was built with (`--velmodel`, `--data-service`, `--radius-km`, `--onset-mag`, …);
only the catalog changes. The cluster keeps its name.

## What happens

| | what `--augment` does |
|---|---|
| the catalog | keeps the run's rows and adds the new events, matched by ComCat id, then by origin second |
| the new events | downloaded and picked |
| the existing events | keep their picks; their HYPOINVERSE solutions are checked against a copy taken before the augmentation |
| the network picks | fetched again for the days that have new events (a day's file holds the picks known when it was fetched) |
| the station set | stays the run's |
| the onset-window list | extended to the new events of magnitude ≥ `--onset-mag` |
| HYPOINVERSE, HypoDD (both), SKHASH, the bootstrap, the notebook, the PDF summary | re-run over all the events; the new results overwrite the old |

Without `--apply` the command only lists the new events. Before changing anything it keeps a copy of the catalog, the
network picks and the cluster settings, suffixed `.pre_augment_<time>`, in `--work`.

### Events ComCat changed

A newer export can differ from the old one in more than its new events:

- **an event deleted from ComCat** (e.g. a false automatic detection) stays in the run: an augmentation only adds.
  The command lists it;
- **an event with a revised location or magnitude** keeps the run's row; the command lists how many were revised;
- **a new largest event** changes the mainshock the cross-correlation treats separately; the command says so.

If deletions or revisions matter for your study, start a fresh run on the newer catalog instead.

### Cross-correlation pairs

When the onset-window list grows, the cross-correlation settings change, so every pair is cross-correlated again.
The pairs among the existing events come out the same; only the time is spent. When the list does not change,
PocketQuake's augmentation reuses the existing pairs and computes only those with a new event.

## An example: Manhattan Beach, three snapshots

The [Manhattan Beach example](examples/manhattanbeach2026.md) follows its sequence in three ComCat exports:

| snapshot | exported | events | how | run time |
|---|---|---:|---|---|
| A | 28 Nov 2026, 5.6 h after the mainshock | 85 | first run | 4 h 3 min |
| B | 29 Nov, 14.3 h after | 116 | `--augment` | 5 h 24 min |
| C | 1 Dec, 2.0 days after | 165 | `--augment` | 4 h 51 min |

At each step the existing events kept their picks, and their HYPOINVERSE solutions and cross-correlation data came out
identical. At C, ComCat had deleted one small automatic event of B; the run kept it.

The reading changed with the snapshots. On B the aftershocks split into two crossing planes; on C a burst of events
5 km away appeared, and the two-plane picture faded. A growing sequence is worth following.

```bash
./examples/manhattanbeach2026.sh augment            # snapshot B: dry run
./examples/manhattanbeach2026.sh augment apply      # snapshot B
./examples/manhattanbeach2026.sh augment c apply    # snapshot C
```

## Tips

- **Freeze every snapshot.** Keep each ComCat export unchanged, with its query, retrieval time and checksum.
- **The bootstrap dominates the time.** Its cost grows steeply with the number of events: at Manhattan Beach it took
  28 min for 85 events and 3 h 38 min for 116 (2 workers). More workers (`--cores`) help, within your memory.
- **Augmenting overwrites the previous results.** Copy what you want to keep (e.g. the run folder and the notebook)
  before you add events.
