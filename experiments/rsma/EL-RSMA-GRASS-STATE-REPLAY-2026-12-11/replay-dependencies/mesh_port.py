"""Model-independent history: 24 quantized conversation features per input."""
import json, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SCHEMA="rsma-v2-conversation-24-v1"

def mesh(history,frames=False):
    p=subprocess.run(['/opt/homebrew/bin/node',str(ROOT/'mesh.cjs')],input=json.dumps(dict(history=history,frames=frames)),text=True,capture_output=True,timeout=45,check=True)
    return json.loads(p.stdout)
