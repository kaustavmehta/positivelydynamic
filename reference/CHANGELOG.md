# Changes to locked reference files
(none since locking on 2026-11-28)

## 2026-11-29: supplementary check added outside the locked directory (locked files unchanged)
`scripts/analyze_mlip.py` / `scripts/min_distance_mlip.py` add a structural instability criterion for the MLIP runs: minimum pair
distance < 1.5 A ("atom fusion" into the model's short-range hole). It was added after a 30 ps run showed an anomalous RDF. The
energy-based criterion in `metrics.py` is unchanged and still applied; the run's instability time is the earlier of the two.
