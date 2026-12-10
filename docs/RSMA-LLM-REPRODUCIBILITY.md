# RSMA–LLM: research and reproducibility index

Emergence Lab — Robert J. S. Cebula

## Start here

This research investigates whether an external stateful adaptive mesh can influence a frozen language model during inference and carry history between independent calls. The original proof-of-concept objective was closed by the architect on December 10, 2026. The tested pipeline uses learned interfaces. It is not a claim of general intelligence, consciousness, autonomous continuous regulation, or universal advantage over conventional memory.

## Existing public evidence (immutable commit links)

1. [D5/D6 native replay checkpoint](https://github.com/leonardodecreative/EmergenceLab/tree/f9e6d5598b832f180ec795748b4adf08b69cf8f1/experiments/rsma/EL-RSMA-D5-D6): saved activations, frozen source, evidence, hashes and model-free replay instructions.
2. [December 3 system bridge](https://github.com/leonardodecreative/EmergenceLab/tree/c9bf0112cf040c6975a0ec3577548a0ba79c6c17/experiments/rsma/EL-RSMA-SYSTEM-BRIDGE-2026-12-03): exploratory synthetic component interaction, not pretrained model evidence. The initial README's archive-availability note predates the two ZIPs now present at this commit.
3. [December 4–5 Qwen diagnostics](https://github.com/leonardodecreative/EmergenceLab/tree/da884f183689123979e65a38abc460eb6e7666c9/experiments/rsma/EL-RSMA-QWEN-DIAGNOSTICS-2026-12-04): Game 3 separate-call history, active residual write-back, four-call capacity stress and matched funnel controls. The archive manifest and individual REPRODUCE.md files specify dependencies and controls.

### Reproduction sequence

- Start with D5/D6's `python replay.py --hash-only`, then `python replay.py` with the pinned Python 3.12, NumPy 2.2.6 and Node 24 runtime.
- Download the Qwen diagnostics archives and SHA256SUMS; verify the downloads with `sha256sum -c SHA256SUMS`. Extract Game 3 into `game3/`; run its model-free score replay. Extract the active and four-call bundles into sibling `writeback/` and `fourcall/` directories. Follow their exact REPRODUCE.md files. Obtain Qwen2.5-1.5B-Instruct at revision `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`; verify model file hashes. Use native x86-64 Linux CPU BF16, Python 3.12, torch 2.7.1+cpu, transformers 4.53.3, NumPy 2.2.6 and Node 24.22.3 for the archived Qwen runs. Do not silently substitute hardware or versions for bit-exact reproduction.
- Active write-back uses a single residual at the last prompt token after zero-based block 20. Blocks 21–27 continue to the unrestricted first greedy token. Zero gain preserves baseline parity. Retained mesh beats reset on history-dependent closure, but full raw-history comparators lead in these archived runs. These are bounded task results.

Later evidence will be linked only after explicit release approval and dependency-complete staging. This index does not claim a fresh independent end-to-end replay.
