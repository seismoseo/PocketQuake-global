# Ocotillo 2026

Snapshot A takes in 26 events near Ocotillo, southern California, through December 2, 2026 at 10:51 UTC. The ML 3.64 event on December 1 followed an ML 3.61 event on November 26 at nearly the same epicenter. This example uses the Manhattan Beach SCEDC configuration on a smaller, well-surrounded sequence. [USGS event](https://earthquake.usgs.gov/earthquakes/eventpage/ci41584152/executive)

![The relocated core, burst sections and depth controls](../images/ocotillo2026.png)

The close-up shows 23 dt.cc events with waveform links from November 26 onward. The 13 November and seven December aftershocks overlap in map view. The December centroid is 0.11 km north-northeast and 0.27 km deeper. The depth gap stays 0.27–0.30 km across the phase and station distance controls. The two ML 3.6 hypocenters are 111 m apart in the default solution (36–177 m under the paired dt.cc bootstrap). Their epicenters stay within 80 m across the controls, and their depth order changes in the P-only reruns.

<iframe src="../../interactive/ocotillo2026_3d.html" width="100%" height="680" style="border: 1px solid #ddd; border-radius: 4px;"
        title="Ocotillo 2026 interactive relocated sequence" loading="lazy"></iframe>

Open the ComCat or other relocated events traces in the legend for the full catalog context. [Open the interactive view](../interactive/ocotillo2026_3d.html)

## Plane fit and focal mechanisms

![Relocated December events, offsets from the nodal planes, and updip comparison with the Elsinore trace](../images/ocotillo2026_planes.png)

A free orthogonal plane fitted to the seven December aftershocks strikes 24° and dips 89°, with a broad range of orientations under event resampling. By perpendicular distance, the seven events favor the 40° SCSN nodal plane over 130° (32 vs 162 m median). The SKHASH mechanism independently favors its 50° plane. The NE-striking planes imply nearly pure left-lateral motion, consistent with a possible cross-fault near the right-lateral Coyote Mountain section of the Elsinore fault. The mapped fault assignment remains unresolved. [USGS Coyote Mountain record](https://earthquake.usgs.gov/static/lfs/nshm/qfaults/Reports/126f.pdf)

![November and December SKHASH A/B single-solution beachballs tied to relocated hypocenters](../images/ocotillo2026_mechanisms.png)

The 17 SKHASH solutions are grades A or B and have a single preferred mechanism. Maps show the lower hemisphere and vertical sections look northwest toward the far hemisphere.

- [Executed notebook and run instructions](https://github.com/seismoseo/PocketQuake-global/tree/main/examples/ocotillo2026)
- [Download the relocated CSV](https://raw.githubusercontent.com/seismoseo/PocketQuake-global/main/examples/ocotillo2026/ocotillo2026_relocated.csv)
