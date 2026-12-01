# S on the transverse component

By default the cross-correlation measures P on the vertical component and S on whichever horizontal, north or east,
correlates better. Two options change how S is measured.

## `--s-on-t`: S on the transverse component

```bash
pocketquake-global ... --s-on-t --apply
```

The north and east records are rotated into radial and transverse (R/T), and S differential times are measured on T
only; P stays on Z. The back azimuth is taken from each event to each station, or from one shared point with
`--rotation-reference LAT,LON`.

This compares the same physical component for every event pair, which matters when a station's horizontals change
orientation between events, or when S is mostly SH.

## `--orientation-csv`: sensors whose orientation changed

The FDSN waveforms are already rotated to north and east with each channel's metadata azimuth and dip
([How it works](how-it-works.md#waveforms)). If you know that some sensors were misoriented, and that the metadata does
not include it, give the **residual** misorientation of those exported north/east records in a table:

```bash
pocketquake-global --name sanramon2015_t --region SanRamon2015 --work work/sanramon2015 \
    --usgs-box 37.75,37.83,-122.01,-121.91 --start 2015-10-01 --end 2015-12-01 \
    --velmodel con --radius-km 60 --cores 2 \
    --orientation-csv residual_orientation.csv --orientation-missing error \
    --rotation-reference 37.79,-121.96 --apply
```

- `--orientation-csv` also turns on `--s-on-t`.
- Each sensor's correction is chosen by the event's UTC origin time, so a table can hold several epochs per sensor.
- The convention is `rotation angle = (back azimuth − misorientation) % 360`, in degrees.
- **Do not give the metadata azimuth again.** The records are already rotated with it; giving it again applies the
  same correction twice.

`--orientation-missing` sets what happens to a sensor epoch that the table does not cover:

| value | effect |
|---|---|
| `error` (default) | stop |
| `zero` | assume no residual misorientation |
| `skip` | leave out that sensor's R/T records and S measurements |

The table's columns, interval rules and repair options are documented in
[PocketQuake's orientation manual](https://github.com/seismoseo/PocketQuake/blob/v1.18.0/docs/orientation.md).

!!! tip "Compare settings in separate clusters"
    Use a new `--name` when you compare component or orientation settings, so the results stay apart. The settings
    are recorded with the run and checked before correlation pairs are reused.
