"""Verify the frozen hashes and replay D5 and D6 in an isolated workspace."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tempfile

import numpy as np

ROOT = Path(__file__).resolve().parent
SCORES = ('rsma-mesh-d5/results/scores.json', 'rsma-mesh-d5/results/x-audit.json',
          'rsma-mesh-d6/results/scores.json', 'RSMA_D5_Pickup_Eligibility_Audit.json')
FEATURES = ('rsma-mesh-d5/results/features.npz', 'rsma-mesh-d6/results/features.npz')
TRACES = ('rsma-mesh-d5/results/trace-evidence.jsonl.gz', 'rsma-mesh-d6/results/trace-evidence.jsonl.gz')


def digest(path, compressed=False):
    reader = gzip.open if compressed else open
    with reader(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def verified_manifest():
    spec = json.loads((ROOT / 'SHA256-MANIFEST.json').read_text())
    for name, checksum in spec.items():
        key = PurePosixPath(name)
        if key.is_absolute() or '..' in key.parts:
            raise ValueError(f'Invalid manifest path: {name}')
        if digest(ROOT / name) != checksum:
            raise ValueError(f'Frozen file mismatch: {name}')
    print(f'Passed hashes for {len(spec)} frozen files.', flush=True)
    return spec


def invoke(directory, script, output=None):
    args = [sys.executable, str(directory / script)]
    if output:
        with (directory / output).open('w') as stream:
            subprocess.run(args, cwd=directory, stdout=stream, check=True)
    else:
        subprocess.run(args, cwd=directory, check=True)


def compare(directory):
    for name in SCORES:
        if digest(ROOT / name) != digest(directory / name):
            raise RuntimeError(f'Canonical JSON changed: {name}')
        print(f'Passed byte-identical JSON: {name}', flush=True)
    for name in FEATURES:
        with np.load(ROOT / name, allow_pickle=False) as a, np.load(directory / name, allow_pickle=False) as b:
            if a.files != b.files or any(not np.array_equal(a[k], b[k]) for k in a.files):
                raise RuntimeError(f'Feature arrays changed: {name}')
        print(f'Passed exact feature arrays: {name}', flush=True)
    for name in TRACES:
        if digest(ROOT / name, compressed=True) != digest(directory / name, compressed=True):
            raise RuntimeError(f'Trace payload changed: {name}')
        print(f'Passed exact decompressed trace journal: {name}', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--hash-only', action='store_true')
    args = parser.parse_args()
    spec = verified_manifest()
    if args.hash_only:
        return
    with tempfile.TemporaryDirectory(prefix='rsma-d56-replay-') as temp:
        run = Path(temp)
        for name in spec:
            target = run / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, target)
        print('Replaying D5.', flush=True)
        invoke(run,'rsma-mesh-d5/evaluate.py')
        invoke(run,'rsma-mesh-d5/audit_x.py')
        print('Replaying D6.', flush=True)
        invoke(run,'rsma-mesh-d6/evaluate.py')
        invoke(run,'RSMA_D5_Pickup_Eligibility_Audit.py','RSMA_D5_Pickup_Eligibility_Audit.json')
        compare(run)


if __name__ == '__main__':
    main()
