# Qwen diagnostic milestone: Games 1–3

[Milestone as submitted](MILESTONE.md) · [SHA-256 manifest](SHA256SUMS)

| Scope | Evidence |
| --- | --- |
| Game 1: saved single-pass captures and original replay | [Matched route execution](RSMA_Qwen_Matched_Route_Execution.zip) |
| Game 1: isolate the input and handoff effects | [Encoding audit](RSMA_Qwen_Encoding_Audit.zip), [funnel optimization](RSMA_Qwen_Funnel_Optimization.zip), [collision trace](RSMA_Retained_Prefix_Collision_Trace.zip), [newest-first ablation](RSMA_Z2_Newest_First_Handoff_Ablation.zip) |
| Games 1 and 2: matched tick-24 readouts and ground-truth route scoring | [Settled readout and route scoring](RSMA_Qwen_Settled_Readout_and_Route_Scoring.zip) |
| Game 3: independent Call 1 and Call 2, strict paired and layout scoring | [Persistent memory evidence](RSMA_Qwen_Game3_Persistent_Memory_Evidence.zip) |
| Active write-back: two-call pilot and four-call stress test | [Two-call evidence](RSMA_Qwen_Active_Write_Back_Evidence.zip), [four-call evidence](RSMA_Qwen_Four_Call_Capacity_Stress_Evidence.zip) |
| Four-call diagnostic: matched 24-channel controls and train-only gain tuning | [Funnel and gain evidence](RSMA_Qwen_24_Channel_Funnel_and_Gain_Diagnostic.zip) |

Download the ZIPs and manifest into one directory, then run `sha256sum -c SHA256SUMS`. The ZIPs contain the run records, synthetic route fixtures, and replay sources; no model weights are included. The settled replay references the earlier ZIPs listed above. The original D5 checkpoint is separate and unchanged.

## Notes for reading the milestone against the evidence

- In Game 1, 172/240 used **RMS-normalized** Layer 20. The unnormalized vector scored 171/240 on Qwen-choice agreement. Fix 3 underperformed in this run; the noise explanation was not isolated by the whitening comparison.
- Newest-first changed trace selection and fresh incorporation. Single-pass retention interference and Game 3's proposed dilution mechanism are interpretations of the readouts. The traced handoff did not show prior X evidence being overwritten. Oldest-first had higher Game 3 route accuracy in all three seeds; pair and strict-layout counts included ties.
- The Game 3 plain buffer concatenates **two 1,536-dimensional vectors** (3,072 features). Its 2/40 strict layouts are the observed score of this quadratic probe, not an upper bound on the captures.
- In Game 2, the direct raw probe's paired interval crossed zero. The comparison is inconclusive about a net gain over Qwen, not an equivalence test.
