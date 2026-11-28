# Locked reference directory

Float64 reference physics and the metric scripts. Every trajectory, whatever number format produced it,
is scored by these files in float64. They are locked: `MANIFEST.sha256` records their hashes, the files
are read-only, and `reproduce.sh` refuses to run if the check fails. Do not modify them to improve a
result. A genuine bug fix must be recorded in `CHANGELOG.md` with its reason, and all results regenerated.

| file | role |
|---|---|
| `lj_ref.py` | shifted-force Lennard-Jones: energy, forces, velocity Verlet, initial states (numpy, all pairs) |
| `emt_data.py` | ground-truth Cu data from ASE's built-in EMT potential (no downloads) |
| `mlp_ref.py` | float64 evaluation of the trained radial Behler-Parrinello MLIP |
| `metrics.py` | energy drift and fluctuation, instability, RDF, MSD/diffusion, RMS distances, force error |
