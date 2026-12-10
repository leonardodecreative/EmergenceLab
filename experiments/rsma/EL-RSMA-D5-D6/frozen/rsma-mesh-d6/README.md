# D6 evidence replay

The included D5 metadata and features are the original replay anchors. The preserved D5 executable is imported without modifications. The local D6 replay driver regenerates matching checkpoint snapshots and changes only the pickup order after each fork. The run uses stored observations, so reinstalling or accessing the LLM is unnecessary.

From the archive root with Python, Node.js and NumPy:

```sh
python rsma-mesh-d6/evaluate.py
python rsma-mesh-d6/report.py
```

The output folder contains the frozen comparison scores, stage vectors and compressed baseline and follow-up event receipts. Original D5 data and native code are included because the verification checks them directly. Keep a clean copy of the result archive before rerunning.
