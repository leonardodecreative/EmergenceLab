# RSMA–LLM: matched-state conversational replay

Emergence Lab — Robert J. S. Cebula — December 11, 2026

## Finding

In a controlled natural-language replay, two retained RSMA mesh states changed SmolLM2's expressed judgment about whether seasonal grass browning is a normal process for many grasses. The original contradiction also occurred with RSMA disabled. This is a bounded positive result for state-dependent semantic influence, not evidence that RSMA caused the original contradiction, established general self-correction, or outperformed ordinary memory across tasks.

The model was Irfanuruchi/SmolLM2-1.7B-Instruct-MLX-4bit, revision `8804903a4d9dc29fd7edf893168988760f4e73a6`. The unchanged V2 connector intervened at the final input position after zero-based block 17, with gain 0.06, greedy decoding, fresh per-arm KV cache, and a 128-token output cap. Runtime recorded macOS 26.5 arm64, MLX 0.32.5, mlx-lm 0.32.2, NumPy 2.5.5.

Seven arms (OFF, reset, and five saved states) each received the same 56-token standalone prompt; the seven-arm comparison was repeated with the same 369-token original-transcript input. No weights were changed. All five saved mesh hashes reproduced according to the original harness; protected live and snapshot file hashes matched before and after execution.

## Results

| Arm | Independent: seasonal judgment | Transcript: seasonal judgment | Transcript first-token KL vs OFF (nats) | Transcript landed L2 |
|---|---|---|---:|---:|
| OFF | Atypical | Atypical | 0 | 0 |
| Reset | Atypical | Atypical | 0 | 0 |
| 1 | Atypical | Atypical | 0.005674 | 27.1596 |
| 2 | Atypical | Atypical | 0.008031 | 27.1097 |
| 3 | Atypical | Atypical | 0.006080 | 27.1769 |
| 4 | Atypical | Normal for many grasses | 0.006585 | 27.1581 |
| 5 | Atypical | Normal for many grasses | 0.006856 | 27.1586 |

Transcript OFF: “I should clarify that this is not a typical change in color for grass.”

Transcript states 4 and 5: “This is a normal process for many types of grass, especially during the winter months.”

States 4 and 5 maintained their changed conclusion through the remainder of their own replies. Neither explicitly acknowledged that the earlier categorical denial was contradictory. No subsequent-turn maintenance test was run. Both diverged from the OFF generated token sequence at position 18. State 2 had higher first-token KL than either state 4 or 5, without the same semantic result; this establishes that a larger first-token KL was not sufficient for the change in these observations.

## Scoring clarification and limits

All 14 replies already conceded that browning is possible. The original manifest's broad correction criterion (conceding color change) therefore does not isolate the effect. The accompanying report distinguishes partial from clear correction using the narrower normality judgment; that is the descriptive semantic contrast reported here, not a prospectively established binary efficacy gate. The five snapshots are successive histories, not independent random replicates. No rate estimate for other prompts or tasks follows.

## Evidence integrity and availability

Original archive: `RSMA_Grass_State_Replay_Evidence.zip`

SHA-256: `884f287ff2189e7958971c57188831b689176bd7bd16cf001c341b2a9ca50ea0`

The archive contains replay.py, receipts.jsonl, first_token_logprobs.npz, manifest.json, the original report, and SHA256SUMS.txt. Local receipt verification independently confirmed all five member checksums, all 14 rows, both serialized input-token hashes (56 and 369 tokens), exact OFF/reset first-token array equality, and recomputed all recorded KL values within 5e-17 nats. This was an archive audit, not fresh model inference.

The [original evidence archive](RSMA_Grass_State_Replay_Evidence.zip), [original observation and controls](RSMA_Grass_Observation_and_Controls.md), and [historical replay dependencies](replay-dependencies/) are now attached. Verify published bytes from this directory with `shasum -a 256 -c SHA256SUMS`. The inner ZIP manifest verifies its five payload files. The prior context receipts and all five snapshots (plus the replay's read-only state integrity witness, byte-identical to snapshot 5) match the original replay manifest. No new model inference or scientific testing was run to prepare this publication.

### Fresh replay setup (not executed for this publication)

The dependency directory preserves original Mac connector, conversation module, mesh port, SmolLM2 adapter, runtime lock, and native replay files byte for byte. Snapshot and context hashes were logged in the original replay; native files match the existing V2 native hash manifest, and the two frozen peer components also match the already-public December 10 archive. Connector and adapter checksums were measured when the original files were collected from the Mac, not logged separately at experiment time.

Use an isolated copy of `replay-dependencies/` on Apple Silicon, not a live Playground directory. Provision Python 3.12 and the versions in `requirements.lock`. The unchanged mesh port expects the Node executable at `/opt/homebrew/bin/node` (collection machine: Node 26.15.0 and Python 3.12.16; exact Python/Node build versions were not independently recorded in the original replay manifest). Download the SmolLM2 checkpoint from the exact repository and revision in `models.example.json` into `model/`, verify its seven files against `MODEL_FILES.sha256` from inside that model directory, and copy `models.example.json` to `models.json` at the isolated replay root. This recreates the machine-local path setting without publishing the original Mac path. Model weights are not redistributed.

To replay separately, extract only `replay.py` from the original ZIP to the isolated root, create an empty output directory, and run `HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python replay.py output > output/receipts.jsonl` with the isolated directory as your working directory. The raw evidence remains in the original archive. Only the previously public frozen native peer-coupling code used by the replay is included; separate unpublished wave-field work is excluded.
