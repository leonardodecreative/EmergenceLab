#!/usr/bin/env python3
"""Verify public successor archives and pinned predecessors. Does not run inference."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
QWEN = HERE.parent / 'EL-RSMA-QWEN-DIAGNOSTICS-2026-12-04'

def digest(path):
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()

def need(ok, why):
    if not ok:
        raise ValueError(why)

def check_paths(manifest):
    result={}
    for line in manifest.read_text().splitlines():
        d, name = line.split(maxsplit=1)
        name = name.removeprefix('*')
        need(digest(manifest.parent/name) == d, f'digest mismatch: {name}')
        result[Path(name).name] = d
    return result

staged = check_paths(HERE/'SHA256SUMS')
previous = check_paths(QWEN/'SHA256SUMS')
inputs = check_paths(HERE/'capture-inputs'/'SHA256SUMS')
with tempfile.TemporaryDirectory(prefix='rsma-public-check-') as tmp:
    root=Path(tmp)
    for target in [*QWEN.glob('*.zip'), *(HERE/'archives').glob('*.zip')]:
        need(not (root/target.name).exists(), f'duplicate dependency: {target.name}')
        (root/target.name).symlink_to(target)
    refit = root / 'RSMA_Theta_Peer_Coupled_Adapter_Qualification_Evidence.zip'
    scores = json.loads(subprocess.check_output([sys.executable, str(HERE/'verify_peer_receipts.py'), str(refit)]))
    need(all(scores['source_archive_hash_matches_in_workspace'].values()), 'Missing or mismatched refit dependency')
    with zipfile.ZipFile(root/'EL-RSMA-B14_R0_Evidence.zip') as z:
        pins = json.loads(z.read('archive_pins.json'))
    for name, pin in pins.items():
        path = root/name
        need(digest(path)==pin['sha256'], f'B14 archive SHA mismatch: {name}')
        with zipfile.ZipFile(path) as z:
            for member, sha in pin['members'].items():
                need(hashlib.sha256(z.read(member)).hexdigest()==sha, f'B14 member SHA mismatch: {name}:{member}')
    with zipfile.ZipFile(root/'EL-RSMA-B13_R0_Evidence.zip') as z:
        for line in z.read('archive_hashes.txt').decode().splitlines():
            if not line.strip():
                continue
            m = re.search(r'([0-9a-f]{64})',line)
            f = re.search(r'[A-Za-z0-9._-]+\.zip',line)
            need(m is not None and f is not None, f'unrecognized B13 pin: {line}')
            need(digest(root/f[0])==m[0], f'B13 archive SHA mismatch: {f[0]}')
print(json.dumps(dict(successor_archives=staged,qwen_predecessor_archives=previous,capture_input_hashes=inputs,
                      refit_receipts=scores,scope='Public bytes and recorded score arithmetic; no model execution.'),indent=2))
