# Emergence Lab reproducibility checkpoint: RSMA D5/D6

Proposed repository path: `experiments/rsma/EL-RSMA-D5-D6/`. Proposed version label: `rsma-d5-d6-2026-12-02`. Prepared for architect review. The original results and evidence remain byte-identical to the source archives.

D5 measures whether a read-only Resonant State Mesh can track the relevance of a status update across a change in the previously supplied goal. D6 forks the D5 checkpoints and compares oldest-eligible and newest-eligible pickup while holding native mechanics and eligibility rules fixed. The model receives no mesh feedback. The experiments do not adjudicate the causes of the LLM's token selection.

The top-level reports contain the findings, per-seed metrics and interpretation boundaries. [Claim dispositions](SIC_DISPOSITION.md) state what the checkpoint settles. The D5 and D6 folders retain the exact programs, held-out splits, saved inputs, score records, and compressed trace evidence. The eligibility audit reconstructs the selection opportunities from recorded receipts. The preflight folder identifies the native core and the exact upstream model revision used for capture. Original source archive hashes and manifests are in archive-receipts.

## Verify without the model

Reference environment: Python 3.12.16, NumPy 2.2.6, and Node.js 24.22.3 on Linux x86-64. The model weights are not included or needed. Once NumPy is installed, the verification requires no network connection.

```text
python -m pip install -r requirements-replay.txt
python verify_replay.py --hash-only
python verify_replay.py
```

The full verifier copies frozen files into a temporary directory. It regenerates D5, runs the X and pickup audits, regenerates D6, and checks byte-identical score JSON, exact feature arrays, and exact decompressed event journals. Original file hashes include compression headers. Replayed journals are compared after decompression because a new gzip header can carry a different timestamp.

Saved captures support software reproducibility of these fixture results. They are an intermediate measurement from a named checkpoint. Running the replay does not constitute fresh model capture, new held-out data, or independent scientific replication.
