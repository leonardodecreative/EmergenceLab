# D5 | Sequential state-change readout

December 2, 2026. The frozen Layer 20 observer sampled 45 prompts and evaluated 120 baseline/update cases, including 60 held-out cases across ten layouts. The LLM never received the mesh state. Full next-token logits matched bit for bit with and without the observer on ten prompts.

The retained mesh recovered goal-dependent context from an otherwise identical update. With peer sensing off and the fixed quadratic decoder, the three primary scores were 47, 46 and 42 out of 60. The corresponding goal-swap scores were 9, 8 and 6 out of 20. The reset control reached 40/60 and 0/20 across every seed and sensing condition. The plain encoded delta reached 38/60 with either decoder. Its better pair score was 5/20 under the linear decoder. The linear mesh did not consistently outscore that delta. The stronger raw-input delta reached 43/60 and 8/20 under the linear decoder.

The first prompt named the goal and gave an all-open map. Eight native ticks later the whole 24-node world was saved. Each relevant closure, irrelevant closure and no-change branch continued from an exact clone of its own baseline. The two possible goals for a layout received byte-identical status updates. Each update text used 67 tokens. Update relevance changes with the retained goal, so no branch classifier can reliably infer relevance from the update alone.

The eight-tick primary mesh snapshot contains Y, Z₂, X, X’s stored trace history, Θ and local reserve and recovery variables. The primary decoder receives only current endogenous-state features. Incorporation timing measured by the replay log has a separate column and a separate combined score. The secondary snapshot is collected after sixteen additional ticks without boundary pulses. Buffers receive the same two encoded observations. The standalone reset uses the same seed, injects only the update, and discards elapsed mesh time and all history along with the prior reserve state.

The table shows **correct three-way predictions out of 60 · correctly classified opposite-goal closure pairs out of 20**. The pair score requires both branches to receive the right relevance label despite seeing the identical update. A reset or latest-only representation cannot score such a pair. The two decoders were fixed in advance. The quadratic decoder allows a comparison to use interactions between prior and current features.

| Input or control | Linear | Quadratic |
|---|---:|---:|
| latest_only | 40/60 · 0/20 | 40/60 · 0/20 |
| fifo | 38/60 · 2/20 | 40/60 · 1/20 |
| delta | 38/60 · 5/20 | 38/60 · 1/20 |
| raw_latest | 40/60 · 0/20 | 40/60 · 0/20 |
| raw_fifo | 38/60 · 1/20 | 40/60 · 4/20 |
| raw_delta | 43/60 · 8/20 | 39/60 · 3/20 |

| Seed | Mesh condition | Primary linear | Primary quadratic | After quiet ticks linear | After quiet ticks quadratic |
|---:|---|---:|---:|---:|---:|
| 42 | peer_on_retained | 41/60 · 5/20 | 38/60 · 2/20 | 44/60 · 5/20 | 38/60 · 2/20 |
| 42 | peer_off_retained | 41/60 · 6/20 | 47/60 · 9/20 | 39/60 · 4/20 | 47/60 · 9/20 |
| 42 | peer_on_reset | 40/60 · 0/20 | 40/60 · 0/20 | 40/60 · 0/20 | 40/60 · 0/20 |
| 42 | peer_off_reset | 40/60 · 0/20 | 40/60 · 0/20 | 40/60 · 0/20 | 40/60 · 0/20 |
| 251 | peer_on_retained | 41/60 · 4/20 | 45/60 · 6/20 | 43/60 · 5/20 | 44/60 · 5/20 |
| 251 | peer_off_retained | 40/60 · 2/20 | 46/60 · 8/20 | 39/60 · 2/20 | 47/60 · 9/20 |
| 251 | peer_on_reset | 40/60 · 0/20 | 40/60 · 0/20 | 40/60 · 0/20 | 40/60 · 0/20 |
| 251 | peer_off_reset | 40/60 · 0/20 | 40/60 · 0/20 | 40/60 · 0/20 | 40/60 · 0/20 |
| 777 | peer_on_retained | 39/60 · 3/20 | 44/60 · 7/20 | 39/60 · 2/20 | 41/60 · 5/20 |
| 777 | peer_off_retained | 36/60 · 2/20 | 42/60 · 6/20 | 39/60 · 2/20 | 45/60 · 8/20 |
| 777 | peer_on_reset | 40/60 · 0/20 | 40/60 · 0/20 | 40/60 · 0/20 | 40/60 · 0/20 |
| 777 | peer_off_reset | 40/60 · 0/20 | 40/60 · 0/20 | 40/60 · 0/20 | 40/60 · 0/20 |

## Where the change survived

Each cell gives the three-way counts out of 60 in seed order 42, 251 and 777. These are different initializations of the same held-out layouts.

| Stage | Peer on, linear | Peer on, quadratic | Peer off, linear | Peer off, quadratic |
|---|---:|---:|---:|---:|
| Y | 41/42/41 | 45/43/42 | 41/41/41 | 45/45/45 |
| Z2 | 20/20/20 | 20/20/20 | 20/20/18 | 20/20/20 |
| X | 20/20/20 | 20/20/20 | 20/20/20 | 20/20/20 |
| X_trace | 20/20/20 | 20/20/20 | 20/20/20 | 20/20/20 |
| X_timing | 20/20/20 | 20/20/20 | 20/20/20 | 20/20/20 |
| Theta | 40/43/37 | 40/40/38 | 40/41/36 | 42/42/42 |
| local | 20/20/20 | 20/20/20 | 20/20/20 | 20/20/20 |
| combined | 41/41/39 | 38/45/44 | 41/40/36 | 47/46/42 |
| combined_timing | 41/42/38 | 38/46/44 | 42/40/36 | 45/45/42 |

| Stage | Goal-swap pairs classified correctly, peer on quadratic /20 | Peer off quadratic /20 | Same post-update features across the goal swap, peer on /20 | Peer off /20 |
|---|---:|---:|---:|---:|
| Y | 9/5/5 | 7/7/7 | 0/0/0 | 0/0/0 |
| Z2 | 3/0/2 | 1/3/0 | 4/0/0 | 2/10/0 |
| X | 4/2/2 | 0/1/2 | 0/0/0 | 0/0/0 |
| X_trace | 0/2/4 | 1/5/4 | 0/0/0 | 0/0/0 |
| X_timing | 0/0/0 | 4/0/0 | 0/2/4 | 0/2/4 |
| Theta | 4/3/0 | 3/3/2 | 0/0/0 | 0/0/0 |
| local | 3/0/1 | 6/1/3 | 0/0/0 | 0/0/0 |
| combined | 2/6/7 | 9/8/6 | 0/0/0 | 0/0/0 |
| combined_timing | 2/7/6 | 7/8/6 | 0/0/0 | 0/0/0 |

## X trace history and timing

X is examined through final frequency counts, native stored evidence counts and admission ages, and a separate incorporation receipt view. The receipt audit links every post-update successful settlement to the tick when its underlying trace entered Y. Timing-only readouts use final-period settlement timestamps relative to update onset. Copy and evidence IDs are saved for audit and excluded from probe inputs.

At every retained seed and peer setting, the held-out branches produced 120 post-update Z₂ pickups, all of traces admitted during the baseline. Neither the eight-tick update horizon nor the further sixteen quiet ticks yielded a pickup of a trace first admitted after the update began. X likewise incorporated zero update-admitted traces. The failure to advance new information is localized to the observed Y-to-Z₂ pickup path under this policy and schedule. Old X traces and timing can reflect the baseline and still fail to carry the new signal.

| Seed | Peer sensing | Primary X settlements from baseline / update traces | After quiet ticks X settlements from baseline / update traces |
|---:|---|---:|---:|
| 42 | peer_on_retained | 180 / 0 | 300 / 0 |
| 42 | peer_off_retained | 180 / 0 | 300 / 0 |
| 251 | peer_on_retained | 81 / 0 | 201 / 0 |
| 251 | peer_off_retained | 60 / 0 | 180 / 0 |
| 777 | peer_on_retained | 180 / 0 | 240 / 0 |
| 777 | peer_off_retained | 180 / 0 | 240 / 0 |

## Baseline checks and interpretation limits

Before any updates, decoding the cheapest route letter on held-out open maps gave 5/20 linear and 6/20 quadratic from the raw layer, versus 5/20 and 6/20 from the 24 quantized channels. The label is the best route letter with the baseline goal, so this check limits conclusions about a mesh receiving ambiguous goal-to-route evidence.

The peer-OFF treatment preserves the parcel’s energy and arrival time while masking its phase and frequency from native reception. Boundary energy is 3.84 U per observed prompt. Every retained and reset condition begins its respective world with 24 native reserve units. The reset intentionally loses the entire baseline phase, so paired binding under goal swap is the stronger specificity check. All methods use the same 24 encoded channels, training split, and probe family. Mesh state and decoder compute are not resource matched to the buffer.

The standalone mesh imports unchanged Cockpit One dynamics. The experiment uses a shared vocabulary of five status updates and new route maps across held-out layouts. Scores characterize the fixed feature projections and decoders. They do not prove that all possible readouts would have the same behavior. See the audit for full X evidence and the machine results for confusion matrices and per-case predictions.

The original setup stopped before inference when the token-count check found a mismatch. The released prompt formatting passed that check. A first, partial replay was also superseded after removal of a Z₂ age feature derived from the external pickup log. The reported primary probe uses only current state. X receipt timing remained an explicitly separate analysis.

Prior records: [D4 comparison](https://chatgpt.com/library?file_id=libfile_be1d6ebc972481918f3b1f53428c1226&account_id=personal) · [D3 raw-layer probe](https://chatgpt.com/library?file_id=libfile_fa468468717081919313d0968d560974&account_id=personal) · [Read-only scope](https://chatgpt.com/library?file_id=libfile_eb1dd85c7e0c81919e88696781d1824b&account_id=personal)
