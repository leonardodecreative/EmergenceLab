"""Reconstruct and verify the frozen RSMA D5/D6 checkpoint."""
import base64
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
PROJECTION = 'rsma-mesh-d4/results/features.npz'


def main():
    with tempfile.TemporaryDirectory(prefix='rsma-d56-frozen-') as temporary:
        frozen = Path(temporary) / 'frozen'
        shutil.copytree(ROOT / 'frozen', frozen)
        projection = frozen / PROJECTION
        projection.parent.mkdir(parents=True, exist_ok=True)
        manifest = json.loads((frozen / 'SHA256-MANIFEST.json').read_text())
        parts = sorted((ROOT / 'transport').glob('projection-*.b64'))
        with projection.open('wb') as output:
            for part in parts:
                output.write(base64.b64decode(part.read_bytes().strip(), validate=True))
        with projection.open('rb') as source:
            if hashlib.file_digest(source, 'sha256').hexdigest() != manifest[PROJECTION]:
                raise ValueError('Reconstructed projection differs from the frozen manifest')
        subprocess.run(
            [sys.executable, str(frozen / 'verify_replay.py'), *sys.argv[1:]],
            cwd=frozen,
            check=True,
        )


if __name__ == '__main__':
    main()
