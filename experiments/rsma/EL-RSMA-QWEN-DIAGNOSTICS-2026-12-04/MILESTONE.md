# Milestone: RSMA × Qwen Layer 20 Read-Only Diagnostic Arc (Games 1–3)

**Date:** December 4, 2026  
**Scope:** Exploratory, read-only evaluation of RSMA observing pinned Qwen Layer 20 activations (1,536-dim) across single-pass route choice (Game 1), ground-truth route accuracy (Game 2), and two-call persistent memory (Game 3).  
**Integrity & Guardrails:**
- **Native RSMA laws:** Frozen throughout (except the preregistered single-variable `Z₂` newest-first handoff ablation).
- **Qwen parity:** Bit-for-bit hooked vs. unhooked next-token logit parity verified on 100% of prompts (480 single-pass prompts; 165 unique multi-call inputs).
- **Leakage control:** All projections, quantile bin edges, and quadratic readouts fitted exclusively on training layouts (40 train / 40 held-out; seeds `42`, `251`, `777`).

---

## 1. Funnel Optimization (Game 1 — Predicting Qwen's Choice)
Isolated why direct Layer 20 decoding (172/240) outperformed the inherited 24-channel RSMA pipeline (96–104/240).

| Pipeline Variant | Pre-Quant Direct | Post-Quant Direct | RSMA Reset (Tick 8) | RSMA Retained (Tick 8) |
| :--- | :---: | :---: | :---: | :---: |
| Baseline: Direct Raw Layer 20 | 172 / 240 | — | — | — |
| Baseline: Inherited 24-ch Adapter | 108 / 240 | — | — | — |
| Baseline: Improved 24-ch Adapter | 156 / 240 | 147 / 240 | 127–132 / 240 | 96–104 / 240 |
| **Fix 1: Discriminative Projection** | **163 / 240** | **169 / 240** | **149–158 / 240** | 124–134 / 240 |
| Fix 2: Quantile Quantization | 156 / 240 | 152 / 240 | 122–130 / 240 | 107–117 / 240 |
| Fix 3: Pre-Projection Whitening | 155 / 240 | 119 / 240 | 120–133 / 240 | 90–107 / 240 |
| **Secondary: Fix 1 + Fix 2** | 163 / 240 | 160 / 240 | 141–148 / 240 | **137–140 / 240** |

**Key Findings:**
- **Fix 1** closed the input bottleneck to within 3 matches of the raw 1,536-dim ceiling (`169/240`) and lifted Reset accuracy to `149–158/240`.
- **Fix 3** was cleanly falsified (amplified low-variance noise destroyed by quantization).
- **Fix 1 + Fix 2** cut the Retained-vs.-Reset penalty from `23.7` to `6.3` matches, motivating the internal mechanism trace.

---

## 2. Mechanism Trace & `Z₂` Handoff Ablation (Tick 8 → Tick 24)
Traced Fix 1 and Fix 1 + Fix 2 through `Y`, `Z₂`, and `X` to isolate the retained-prefix penalty.

- **Shared Bottleneck Isolated:** Under frozen oldest-first `Z₂` selection, **0%** of held-out prompts transferred a fresh update to `X` (`1,440 / 1,449` eligible pickups selected stale prefix traces). Fix 1 + Fix 2's Retained gain came from improved `Y`-only decoding (`122 → 134`), not fresh `X` transfer.
- **Newest-First `Z₂` Ablation:** Switching only `Z₂` priority to newest-first restored fresh arrival at `X` from `0% → 100%` by tick 8 (`1,440 / 1,449` fresh pickups), with full incorporation into `X` across all three seeds by **tick 24** (at tick 8, only seed `777` had incorporated; seeds `42` and `251` required until tick 24).
- **Settled Readout (Tick 24):** Even after full incorporation into `X`, Retained mode did not catch Reset on single-pass prompts (`Fix 1`: Reset `150–155` vs. Retained newest `128–134`; `Fix 1+2`: Reset `145–149` vs. Retained newest `136–140`). `X`-only decoding stayed lower in Retained (`78–91`) than Reset (`143–154`) because blending prior prefix state with an already-complete single-pass update creates redundant interference.

---

## 3. Ground-Truth Route Scoring (Game 2 — Beating Qwen)
Re-scored held-out readouts against the **objectively correct route** rather than Qwen's own output (Qwen baseline: `116 / 240`, with `124` errors).

| Predictor (Ground-Truth Target) | Overall (/ 240) | Qwen Errors Caught (/ 124) | Qwen Correct Kept (/ 116) |
| :--- | :---: | :---: | :---: |
| Baseline: Qwen's Own Output | 116 | 0 | 116 |
| Direct Raw Layer 20 (Quadratic) | 123 | 54 | 69 |
| Fix 1 Post-Quant Direct | 101 | 42 | 59 |
| Fix 1 RSMA Reset (Tick 24) | 77–86 | 32–36 | 43–50 |
| Fix 1 RSMA Retained, Newest-First (Tick 24) | 76–81 | 33–37 | 39–44 |
| Fix 1+2 RSMA Retained, Newest-First (Tick 24) | 75–81 | 31–35 | 42–46 |

**Key Findings:**
- Raw Layer 20 was statistically indistinguishable from Qwen (`+7` net matches; paired 95% layout CI: `−17` to `+31`).
- No settled RSMA arm beat Qwen on ground-truth routes; Fix 1's projection was tuned to predict Qwen's choices rather than objective map truth, and Layer 20 itself did not reliably encode the ground-truth route.

---

## 4. Multi-Call Persistent Memory Test (Game 3 — D5-Style, 80 Layouts)
Tested whether locked RSMA (`Fix 1+2 · Retained · Tick 24`) carries Call 1's goal across a separate Call 2 road-closure prompt where Qwen has no access to Call 1's goal.

| Arm / Baseline | Correct Routes (/ 240) | Goal-Swap Pairs (/ 80) | Strict Layouts (/ 40) | Fresh `Z₂ → X` at Tick 24 |
| :--- | :---: | :---: | :---: | :---: |
| Stateless: Raw Call 2 Only | 65 | 0 | 0 | — |
| Fix 1+2 Reset (Tick 24) | 65 | 0 | 0 | 100% |
| **Fix 1+2 Retained, Oldest-First (Tick 24)** | **79–88** | **11–13** | **0–1** | **0%** |
| Fix 1+2 Retained, Newest-First (Tick 24) | 72–84 | 9–13 | 0–1 | 100% |
| **Benchmark: Plain Raw Buffer (Call 1 + Call 2)** | **91** | **14** | **2** | — |

**Key Findings:**
- **Retained RSMA outperformed stateless controls** across all seeds (`9–13 / 80` goal-swap pairs vs. `0 / 80` for raw Call 2 and Reset).
- **Oldest-first outperformed newest-first** on every seed: when Call 1 holds the scarce prior goal and Call 2 is already present in `Y`, oldest-first preserved Call 1 cleanly in `X` instead of diluting it with Call 2.
- **Benchmark ceiling:** The uncompressed 1,536-dim plain raw buffer beat every RSMA arm (`91 / 240` routes, `14 / 80` pairs, `2 / 40` strict layouts), while also revealing a low overall task ceiling (`2 / 40` strict layouts) for passive quadratic probing of frozen Layer 20 captures.

---

## 5. Epistemic Summary & Next Direction
- **What is established:** The 24-channel input funnel is no longer a primary bottleneck (`169/240`), `Z₂` trace-selection priority is a verified causal control knob governing `X` preservation vs. overwriting, and read-only RSMA carries non-zero prior-goal state across separate LLM calls.
- **What is not established:** Read-only RSMA does not beat a plain raw-activation buffer on frozen Layer 20 probes, nor does it correct Qwen's single-pass reasoning errors.
- **Next Phase:** Retire passive read-only Layer 20 eavesdropping on this fixture and move to **active write-back / closed-loop steering** or a **higher-ceiling stateful task** where persistent mesh dynamics can be evaluated beyond passive quadratic probing.

---

## Addendum: Active Write-Back (Two-Call Closed-Loop)

**Date:** December 4, 2026  
**Scope:** Actual unrestricted greedy first-token outputs from pinned Qwen on the same 40 held-out Game 3 layouts, with 240 route branches, 80 goal-swap closure pairs and 40 strict layouts. The intervention adds one gated residual at the last prompt position after zero-based Qwen Layer 20. The Fix 1+2 adapter, shared mesh projection, buffer projection and gain used training layouts only. Native RSMA laws and Qwen weights remained unchanged; newest-first uses only the already-native pickup priority setting in its experimental arm.

**Injection budget:** The same per-prompt L2 target was 20% of the unmodified Layer 20 residual norm in every active arm. The largest realized spread between arms was 0.191835% of that common budget (≤0.192%); this is a max spread, not a statistical variance. Mean KL is unhooked-to-injected next-token KL, in nats. Mesh ranges span seeds 42, 251 and 777.

| Write-back arm | Correct routes / 240 | Goal-swap pairs / 80 | Strict layouts / 40 | Valid route letters | Mean KL (nats) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Zero gain (bit-for-bit unhooked parity) | 0 | 0 | 0 | 0% | 0.000 |
| Reset mesh | 62–66 | 0 | 0 | 100% | 1.935–1.947 |
| Retained RSMA, oldest-first Z₂ | 69–81 | 6–9 | 0 | 100% | 1.969–1.979 |
| Retained RSMA, newest-first Z₂ | 69–82 | 7–9 | 0 | 100% | 1.966–1.982 |
| Plain raw buffer | 87 | 11 | 1 | 100% | 1.854 |

Retained RSMA improved goal-swap pairs over zero gain and Reset, but neither policy passed a strict layout. Newest-first passed two more pairs at seed 251 and tied on pairs at the other two seeds. The raw buffer led on all three accuracy measures and had the lowest active KL. Zero gain emitted “Based” on these status-only prompts; formatting here measures valid first-token route letters, not free-form coherence.

**Evidence:** [Active write-back archive](RSMA_Qwen_Active_Write_Back_Evidence.zip) · [SHA-256 manifest](SHA256SUMS)

---

## Addendum 2: Four-Call Active Write-Back Capacity Stress Test (2026-12-05)

**Evidence Archive:** [Four-call stress test ZIP](RSMA_Qwen_Four_Call_Capacity_Stress_Evidence.zip) · [SHA-256 manifest](SHA256SUMS)

**Setup:** 4-call sequential state-tracking test on the same 80 layouts (40 train / 40 held-out), pinned Qwen2.5-1.5B-Instruct weights, and seeds `42`, `251`, `777`. Call 1 gives the goal and map; Calls 2 and 3 are intervening distractor updates (evicting Call 1 from a 2-step FIFO); Call 4 is goal-blind. Active write-back injects at the locked **20% Layer 20 residual norm budget** (matched within `0.185%` across arms), grading Qwen's unrestricted generated first token. Native RSMA laws unchanged.

| Call 4 Write-Back Arm | Correct Routes (/240) | Goal-Swap Pairs (/80) | Strict Layouts (/40) | Valid Letters | Mean KL (nats) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Zero gain (bit-for-bit parity) | 0 | 0 | 0 | 0% | 0.000 |
| Reset mesh | 62 | 0 | 0 | 100% | 1.933–1.954 |
| Bounded 2-step raw FIFO | 73 | 0 | 0 | 100% | 1.956 |
| Retained RSMA, oldest-first Z₂ | 73–80 | 7 | 0 | 100% | 1.919–1.950 |
| Retained RSMA, newest-first Z₂ | 78–86 | 6–9 | 0 | 100% | 1.886–1.944 |
| **Full-history 4-step raw buffer** | **109** | **14** | **2** | **100%** | **1.838** |

**Key Takeaway:** Both retained RSMA arms survived two intervening distractor calls and cleanly separated from the bounded 2-step raw FIFO on goal-swap pairs (`6–9` vs. `0`, with byte-identical FIFO logits on opposite goals). Every Call-1 trace already consolidated into `X` survived to Call 4 despite zero remaining in `Y`. Full-history uncompressed 4-step raw storage remains the upper-bound ceiling (`109` routes, `14` pairs, `2` strict layouts).
