"""Deterministic, resumable experiment runner. Each job is a command line producing an
output directory; a job is skipped if its meta.json (or output file) already exists."""
import os, subprocess, sys, time
from multiprocessing import Pool

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

def _run(job):
    name, cmd, done_marker = job
    if os.path.exists(done_marker):
        return name, 0.0, 'cached'
    os.makedirs(os.path.dirname(os.path.join(ROOT, os.path.dirname(done_marker))), exist_ok=True)
    t = time.time()
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        return name, time.time() - t, 'FAILED: ' + r.stderr[-400:]
    return name, time.time() - t, 'ok'

def run_jobs(jobs, workers=None):
    workers = workers or int(os.environ.get('MDPOSIT_WORKERS', '3'))
    # longest-first scheduling for better packing (order does not affect results)
    jobs = sorted(jobs, key=lambda j: -j[3] if len(j) > 3 else 0)
    jobs = [j[:3] for j in jobs]
    with Pool(workers) as p:
        for name, dt, status in p.imap_unordered(_run, jobs):
            print(f'{status:8s} {dt:8.1f}s  {name}', flush=True)
