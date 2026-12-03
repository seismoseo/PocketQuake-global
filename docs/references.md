# References

## Methods and tools

- Klein, F. W. (2002). User's guide to HYPOINVERSE-2000. *U.S. Geological Survey Open-File Report* 02-171.
- Waldhauser, F., & Ellsworth, W. L. (2000). A double-difference earthquake location algorithm: method and application
  to the northern Hayward fault, California. *Bulletin of the Seismological Society of America*, 90(6), 1353–1368.
- Skoumal, R. J., Hardebeck, J. L., & Shearer, P. M. (2024). SKHASH: a Python package for computing earthquake focal
  mechanisms. *Seismological Research Letters*, 95(4), 2519–2526. <https://doi.org/10.1785/0220230329>
- Zhu, W., & Beroza, G. C. (2019). PhaseNet: a deep-neural-network-based seismic arrival-time picking method.
  *Geophysical Journal International*, 216(1), 261–273. PhaseNet+ comes with EQNet: <https://github.com/AI4EPS/EQNet>
- Beyreuther, M., et al. (2010). ObsPy: a Python toolbox for seismology. *Seismological Research Letters*, 81(3),
  530–533.

## Velocity models

- Oppenheimer, D. H., et al. (1993). U.S. Geological Survey Open-File Report 93-578 (NCSN's CON model, as NCEDC
  documents it).
- Hutton, K., Woessner, J., & Hauksson, E. (2010). Earthquake monitoring in southern California for seventy-seven years
  (1932–2008). *Bulletin of the Seismological Society of America*, 100(2), 423–446 (SCSN's Hadley-Kanamori model,
  Table 5).
- Bagagli, M., Molinari, I., Diehl, T., & Kissling, E. (2025). Local earthquake tomography of the Alpine region from 24
  years of data. *Geophysical Journal International*, 241, 454–473, doi:10.1093/gji/ggaf028 (the minimum 1-D P model
  of the Les Diablerets example; data: Zenodo, doi:10.5281/zenodo.14055284, CC BY 4.0).

## Reference catalogs used by the examples

- Waldhauser, F. (2009). Near-real-time double-difference event location using long-term seismic archives, with
  application to Northern California. *Bulletin of the Seismological Society of America*, 99(5), 2736–2748. (LDEO's
  real-time catalog, used for Pinnacles and Redwood Valley.)
- Waldhauser, F., & Schaff, D. P. (2008). Large-scale relocation of two decades of Northern California seismicity using
  cross-correlation and double-difference methods. *Journal of Geophysical Research*, 113, B08311. (NCAeqDD v202112.1,
  used for San Ramon.)

## Data

- Waveforms, stations and picks: the Northern California Earthquake Data Center (NCEDC, doi:10.7932/NCEDC) and the
  Southern California Earthquake Data Center (SCEDC, doi:10.7909/C3WD3xH1).
- Les Diablerets: the catalog and picks of the Swiss Seismological Service (SED) at ETH Zurich; waveforms and stations
  through EIDA (ETH, RESIF, INGV), from the Swiss Seismological Network (CH, doi:10.12686/sed/networks/ch) and the
  other networks listed in the example's station table.
- Catalogs and moment tensors: USGS ComCat.
- NCSN's HYPOINVERSE package: NCEDC.
- Fault traces: the USGS 2023 National Seismic Hazard Model fault sections and the USGS Quaternary fault database.

## Citing PocketQuake-global

Please cite the repository, <https://github.com/seismoseo/PocketQuake-global>, with its version, and the methods and
data above that your study uses.
