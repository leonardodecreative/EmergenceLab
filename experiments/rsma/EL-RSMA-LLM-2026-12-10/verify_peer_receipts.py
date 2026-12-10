#!/usr/bin/env python3
"""Read-only archive and score verification; not a fresh model replay."""
import hashlib, json, sys, zipfile
from pathlib import Path
p=Path(sys.argv[1])
with zipfile.ZipFile(p) as z:
    assert z.testzip() is None
    entries=[line.split(None,1) for line in z.read('SHA256SUMS').decode().splitlines() if line.strip()]
    for digest,name in entries:
        assert hashlib.sha256(z.read(name.strip().lstrip('*'))).hexdigest()==digest, name
    load=lambda n:json.loads(z.read(n))
    targets={r['row']:r['correct'] for r in load('b14/separate_targets.json')}
    scores=load('evidence/scoreboard.json')['scoreboard']
    ledger=load('evidence/prediction_ledger.json')
    out={}
    for arm,rows in ledger.items():
        assert len(rows)==240 and [r['row'] for r in rows]==list(range(240))
        bits=[r['decoded'].strip()==targets[r['row']] for r in rows]
        assert all(b==r['correct'] and r['target']==targets[r['row']] for b,r in zip(bits,rows))
        actual=(sum(bits),sum(bits[i+j] and bits[i+j+3] for i in range(0,240,6) for j in (0,1)),sum(all(bits[i+j] for j in (0,1,3,4)) for i in range(0,240,6)))
        assert actual==tuple(scores[arm][k] for k in ('routes','closure_pairs','strict_layouts'))
        out[arm]=actual
    dependencies=load('evidence/source_integrity.json')
    matches={}
    for name,meta in dependencies.items():
        candidates=list(p.parent.glob(name))+list(p.parent.parent.glob(name))
        matches[name]=bool(candidates and hashlib.sha256(candidates[0].read_bytes()).hexdigest()==meta['sha256'])
    print(json.dumps({'archive_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'manifest_members_verified':len(entries),'scores_recomputed_from_tokens_and_targets':out,'source_archive_hash_matches_in_workspace':matches,'scope':'Saved evidence integrity and score arithmetic only; no fresh inference or raw tensor verification.'},indent=2))
