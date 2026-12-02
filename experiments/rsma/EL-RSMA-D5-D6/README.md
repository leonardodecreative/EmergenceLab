# Emergence Lab RSMA D5/D6 reproducibility checkpoint

D5 tests whether a read-only observer can retain prior route context across a status update. D6 tests whether pickup order changes which qualified evidence reaches incorporation, using the same checkpoints.

- [D5 sequential results](frozen/RSMA_D5_Sequential_State_Change.md)
- [D6 pickup policy results](frozen/RSMA_D6_Oldest_vs_Newest_Pickup.md)
- [Frozen specification](frozen/README.md)
- [Frozen SHA-256 manifest](frozen/SHA256-MANIFEST.json)

## Replay without model weights

The checkpoint uses Python 3.12, NumPy 2.2.6, and Node.js 24. Install the pinned Python dependency once, then run the replay from this directory.

```sh
python -m pip install -r frozen/requirements-replay.txt
python replay.py
```

The GitHub copy stores the original D4 projection as smaller Base64 files. The replay reconstructs the projection in a temporary directory and checks it against the frozen manifest before launching the original verifier. That verifier checks all 49 frozen files, then reruns D5 and D6 and compares scores, features, and trace journals. Run `python replay.py --hash-only` to check the frozen files without rerunning the experiments.
