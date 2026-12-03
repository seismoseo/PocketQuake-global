# Known limitations

**Absolute depth.** Relative positions are the strong part; absolute depths depend on the velocity model and on how
S picks are weighted.

- The pipeline weights S picks like P picks. In the Manhattan Beach example this puts the locations about 4 km deeper
  than SCSN's catalog with SCSN's own model; with S at SCSN's weight (about a third of P) the depths come within 1 km
  of SCSN's.
- With the CON model and no station corrections, HYPOINVERSE puts the San Ramon events about 2.6 km deeper than LDEO;
  the double-difference relocation brings the centroid to within 0.35 km.

**Stations sit on the model's surface.** HYPOINVERSE, HypoDD and SKHASH ignore the stations' elevations and put
every station on the velocity model's top surface; depths come out below that surface. Where stations stand high
and at different heights, as in the Alps (0.37 to 4.35 km above sea level in the
[Les Diablerets example](examples/lesdiablerets2026.md)), put the model's surface at the stations' median elevation
and subtract that height from the pipeline's depths to get depths below sea level. The spread of elevations about the
surface is not corrected.

**Stations on one side.** For an event offshore or at the edge of a network, SKHASH rates every mechanism D (azimuthal
gap over 90°), and first motions do not constrain the mechanism: in the Manhattan Beach example the mainshock's
solution is 84° from the USGS moment tensor. Use moment tensors there.

**Vertical-only stations are not used.** The picker needs three components. In San Ramon they carry 39 % of the
analyst picks within 60 km.

**A network without picks over FDSN.** Stations are chosen from the network's own picks. A catalog whose network
serves none has no station rule yet.

**The catalog-only relocation (dt.ct)** keeps, in its last iterations, only event pairs less than 1 km apart. In a
sparse set of 30 events this detached three events, which then drifted; the cross-correlation relocation was not
affected.

**Time grows with the square of the number of events.** The cross-correlation of all pairs takes about 7 min for 30
events, an hour for 176, 3.4 h for 381 (72,010 pairs), and an estimated day of GPU time for 680. The location
bootstrap grows faster still: 10.5 h for the 381 events of Redwood Valley.

**Maps and tables in the notebook hide events** whose 95 % bootstrap error exceeds 100 m. The files keep them.

**Picks depend slightly on the software.** Another PyTorch version or GPU can change a few picks, and the numbers with
them. Keep one environment for a cluster.

**GPU or CPU.** Without a PyTorch that can use the GPU, the cross-correlation runs on the CPU: the same results, but
days instead of an hour for a few hundred events. The log then lacks the line `GPU xcorr: ACTIVE`.

**Disk.** The cross-correlation trace cache grows with every rerun that changes the traces: 157 GB for one pass of the
Pinnacles benchmark (176 events, 42 stations). Delete it when a run is final ([Outputs](outputs.md#disk)).

**Repeat a run in a new folder.** HYPOINVERSE's phase file is written from the pick times in the SAC headers, and the
relocation step later re-references those headers to the new origin times. A second run in the same folder therefore
writes about half of the picks 0.01 s differently (rounding): positions move by about 10 m, and a few marginal
mechanisms change quality. To repeat a run exactly, start from an empty run folder, waveforms included.

**Recent events** may lack records the data centre has not archived yet ([Catalogs and data centres](data.md#the-waveforms)).

**Error bars from different solvers.** The bootstrap uses HypoDD's SVD solver, and switches to LSQR when SVD would
overflow or take too long (the log says so). When you compare the error bars of two runs, check that both used the
same solver.

**HypoDD's SVD can hang.** Its SVD routine has no iteration limit and never finishes on a matrix that holds NaN, e.g.
after an event is pushed above the model's surface. The pipeline stops an SVD iteration that runs longer than both
300 s and 50 times the slowest earlier one (3,600 s for the first), and solves that step again with LSQR and adaptive
damping; the log says so, and the SVD attempt is kept in `reloc_svd_attempt/`. In the Les Diablerets example both
dt.ct and dt.cc ended this way.
