# Reproduce the sequential state-change test

PLAN.md, dataset.json and the hash manifests document the comparison. Recorded layer-20 activations come from the private, read-only capture check. The result bundle contains post-update state features, predictions, complete X evidence snapshots and timestamped Y, Z₂ and X receipts.

From the extracted archive root with Python, NumPy and Node.js available, run:

```sh
python rsma-mesh-d5/evaluate.py
python rsma-mesh-d5/audit_x.py
python rsma-mesh-d5/report.py
```

To recapture model activations, use the pinned Qwen model files in sibling directory qwen-preflight-model and the requirements listed by the preflight. Then run `python rsma-mesh-d5/collect.py`. Inference inputs and source provenance are in the capture record. The executable payload is the unchanged restored core with a local replay driver. No tuned model or September code is included.

Held-out layout cases share matched status updates by design. Seeds repeat those same layouts. Treat the three seed results as different realizations, not independent samples.
