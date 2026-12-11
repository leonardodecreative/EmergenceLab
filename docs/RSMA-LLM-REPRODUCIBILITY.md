# RSMA–LLM: research and reproducibility index

Emergence Lab — Robert J. S. Cebula

## Start here

This research investigates whether an external stateful adaptive mesh can influence a frozen language model during inference and carry history between independent calls. The original proof-of-concept objective was closed by the architect on December 10, 2026. The tested pipeline uses learned interfaces. It is not a claim of general intelligence, consciousness, autonomous continuous regulation, or universal advantage over conventional memory.

## Existing public evidence (immutable commit links)

1. [D5/D6 native replay checkpoint](https://github.com/leonardodecreative/EmergenceLab/tree/f9e6d5598b832f180ec795748b4adf08b69cf8f1/experiments/rsma/EL-RSMA-D5-D6): saved activations, frozen source, evidence, hashes and model-free replay instructions.
2. [December 3 system bridge](https://github.com/leonardodecreative/EmergenceLab/tree/c9bf0112cf040c6975a0ec3577548a0ba79c6c17/experiments/rsma/EL-RSMA-SYSTEM-BRIDGE-2026-12-03): exploratory synthetic component interaction, not pretrained model evidence. The initial README's archive-availability note predates the two ZIPs now present at this commit.
3. [December 4–5 Qwen diagnostics](https://github.com/leonardodecreative/EmergenceLab/tree/da884f183689123979e65a38abc460eb6e7666c9/experiments/rsma/EL-RSMA-QWEN-DIAGNOSTICS-2026-12-04): Game 3 separate-call history, active residual write-back, four-call capacity stress and matched funnel controls. The archive manifest and individual REPRODUCE.md files specify dependencies and controls.

### Reproduction sequence

- Start with D5/D6's `python replay.py --hash-only`, then `env -u OPENBLAS_NUM_THREADS python replay.py` with the pinned Python 3.12.16, NumPy 2.2.6 and Node 24.22.3 runtime. Do not inherit B12/B14's single-thread BLAS override. The release audit verified exact score files, feature arrays and decompressed traces with the documented defaults.
- Download the Qwen diagnostics archives and SHA256SUMS; verify the downloads with `sha256sum -c SHA256SUMS`. Extract Game 3 into `game3/`; run its model-free score replay. Extract the active and four-call bundles into sibling `writeback/` and `fourcall/` directories. Follow their exact REPRODUCE.md files. Obtain Qwen2.5-1.5B-Instruct at revision `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`; verify model file hashes. Use native x86-64 Linux CPU BF16, Python 3.12, torch 2.7.1+cpu, transformers 4.53.3, NumPy 2.2.6 and Node 24.22.3 for the archived Qwen runs. Do not silently substitute hardware or versions for bit-exact reproduction.
- Active write-back uses a single residual at the last prompt token after zero-based block 20. Blocks 21–27 continue to the unrestricted first greedy token. Zero gain preserves baseline parity. Retained mesh beats reset on history-dependent closure, but full raw-history comparators lead in these archived runs. These are bounded task results.

## December 10 successor evidence

[Archive index, checksums, and verification commands](../experiments/rsma/EL-RSMA-LLM-2026-12-10/README.md). Every historical ZIP is published as received, with no edits to the experiments or their dispositions.

| Experiment | Entry point and public inputs | Scope |
|---|---|---|
| Open-weight smoke and receiver comparison | `RSMA_Open_Weights_Behavioral_Smoke.zip`, `RSMA_Open_Model_Receiver_Comparison.zip` | Model/runtime pins, frozen inputs, raw saved responses and scoring where provided. No activation intervention is implied by the receiver comparisons. |
| B12, 2,048-token comparison | `RSMA_B12_2048_qwen25_qwen35_oss_carbon_Evidence.zip`, README and per-model receipts | Inspect stored responses and scoring. Hosted Carbon is archival evidence, not an independently pinned fresh inference service. |
| B12 capture R1 | `RSMA_B12_CAPTURE_001_R1_Evidence.zip`, `capture_only.py`; adjacent Game 3; receiver comparison; original receiver-qualification inputs; 2,048-token trial plan | Reconstructed values match all 1,920 historical bins. There are no recovered historical continuous arrays. |
| B12 offline qualification and B13 | `RSMA_B12_Offline_Qualification_Evidence.zip`, `EL-RSMA-B13_R0_Evidence.zip` and their declared input archives | Separate original Python 3.13.5, NumPy 2.3.5, Node 22.16.0 replay. B13 exact decoded-Y recovery and negative semantic-observer dispositions are unchanged. |
| B14 R0 | `EL-RSMA-B14_R0_Evidence.zip`; B13 plus the Game 3, two-call write-back, four-call stress and 24-channel capacity archives in the adjacent Qwen diagnostics directory | Changed downstream Qwen activations and logits after prompt ingestion and before output, without changing the model weights. Original behavioral, specificity, and comparative gates did not pass. |
| Native peer census, receiver, and train-only refits | `RSMA_Theta_Full_Peer_Audit.zip`, `RSMA_Theta_Peer_Coupling_Receiver_Evidence.zip`, `RSMA_Theta_Peer_Coupled_Adapter_Qualification_Evidence.zip`; original B14 and Game 3 inputs | Same evaluation layouts; not a fresh-layout confirmation. Newest-first refit scored 79 routes, 12 closure pairs, one strict layout vs raw 80, seven, zero. The original gates and dispositions are unchanged. The frozen native peer toggle is not the unpublished wave-field theory. |

### Public verification boundaries

- The Qwen diagnostics archive directory on the current branch and its immutable predecessor commit contain byte-identical published dependencies. Use each experiment's original README to arrange inputs in an isolated working directory; only path adaptations are appropriate.
- A checksum confirms bytes, score replay confirms the calculation on saved outcomes, and a fresh pinned execution confirms only the computations it actually repeated. These are separately identified in the verification receipts.
- No weights, private original B13 terminal snapshot gzip, or private raw historical BF16 tensors are included. Saved hashes remain public. Replaying the pinned code is the route to regenerating those states; receipt-only checks must not be represented as tensor parity.

[Clean-environment reproduction receipts](../experiments/rsma/EL-RSMA-LLM-2026-12-10/reproduction/README.md).

## December 11 conversational matched-state replay

[Grass-color replay: findings, controls, and verification boundary](../experiments/rsma/EL-RSMA-GRASS-STATE-REPLAY-2026-12-11/README.md). A frozen SmolLM2 1.7B MLX host was tested with OFF, reset, and five retained RSMA states under matched input tokens. With the original transcript present, states 4 and 5 changed the expressed judgment about seasonal grass browning from atypical to normal for many grasses, while OFF/reset and states 1–3 did not. No arm explicitly owned the contradiction; no independent-prompt arm changed that judgment. This is a bounded semantic-influence observation, not a generalized self-correction claim. The original ZIP, prior context receipts, five snapshots, and exact V2 replay dependencies are attached with checksums. The model remains an external pinned checkpoint. Publication verified the archived bytes and dependencies; it did not rerun inference.
