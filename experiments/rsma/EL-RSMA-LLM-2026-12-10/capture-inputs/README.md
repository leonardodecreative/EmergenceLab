# B12 capture-only input assembly

`run.py` is the exact original frozen input named in the capture-only verifier, SHA-256 `c130cad3ccb7ab9b3d4814e61433349f196363ad7a70d07715640d1aa04fd605`. It is verified by hash, not executed for capture. The rest of its original private qualification archive is not redistributed.

In a new working directory, without modifying the evidence archives:

1. Extract the **Game 3** public archive to `game3/`. Install the separate pinned x86-64 Linux Python/CPU BF16 environment and the exact Qwen model files under `game3/model/`, using Game 3's `capture_receipts.json`.
2. Extract **RSMA_Open_Model_Receiver_Comparison.zip** into the work directory (preserve its `RSMA_Receiver_Comparison/` directory). Extract **RSMA_Open_Weights_Behavioral_Smoke.zip** separately and copy its `RSMA_Open_Weights_Behavioral_Smoke/mesh_replay.cjs` to `behavioral_gauntlet/mesh_replay.cjs` in the working directory.
3. Create `qwen_receiver_gate/` beside `game3/`. Copy the published `run.py` above there, copy `protocol.md` and `frozen_inputs.sha256` from `RSMA_Receiver_Comparison/qwen25_reference/`, and copy `fixtures.json` and `requests.json` from the root of **RSMA_B12_2048_qwen25_qwen35_oss_carbon_Evidence.zip**. Extract the same archive's `plan.json` at the work-directory root as `plan2048.json`.
4. Place `capture_only.py` from **RSMA_B12_CAPTURE_001_R1_Evidence.zip** into `RSMA_Receiver_Comparison/`, beside archived `actual_export/`, `oss_run/` and `export_actual.py`. From the work-directory root run:
   ```sh
   HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 OPENBLAS_NUM_THREADS=1 \
      game3/venv/bin/python RSMA_Receiver_Comparison/capture_only.py --out capture-rerun
   ```
   Expected: 1,920/1,920 historical encoded bins and bitwise first-batch hook parity. The recovered artifact is a reconstruction of continuous values, not recovered original floats.
