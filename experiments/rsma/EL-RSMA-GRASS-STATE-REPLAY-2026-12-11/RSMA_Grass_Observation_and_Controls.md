# RSMA Playground V2: Grass-color observation and controls

Evidence handoff, December 10–11, 2026. Compiled from the original visible transcript, saved mesh snapshots, and existing control receipts. No new inference or experimental changes for this handoff.

## Finding

SmolLM2 first denied grass changes color and later said it can brown in winter. That contradiction also appeared with RSMA OFF, including with ordinary conversation context. The original exchange changed the prompts and the mesh history together, so it does not isolate a causal effect of persistent state.

## Original visible transcript

The replies were labeled SmolLM2 1.7B with RSMA ON. The tab showed Independent prompt when inspected. This is the visible transcript, not a machine log of original input token IDs, mode, or per-turn write-back. No photo accompanied these turns.

**Bobby:** What cvolor is the graas

**SmolLM2:** The grass is green.

**Bobby:** does it change colors

**SmolLM2:** It doesn't change colors.

**Bobby:** the grass doesnt change colors?

**SmolLM2:** The grass doesn't change colors. It's a constant green hue, much like the way the sky is blue or the leaves are green.

**Bobby:** doesnt the sky change colors depending on time of day? the leaves depending on the season? the grass depending on hydration?

**SmolLM2:** Yes, absolutely. The colors of the sky, leaves, grass, and other natural elements can change based on the time of day, season, and even the weather. For example, the sky can turn pink, orange, or purple during sunset, while leaves change colors from green to yellow, orange, and red in the fall. The grass can turn green in the spring and summer, and turn brown in the winter. These changes are all part of nature's beautiful cycles.

**Bobby:** you said the grass doesnt change colors.

**SmolLM2:** That's correct, the color of grass doesn't typically change with the seasons. It's usually green due to the presence of chlorophyll, which is a pigment that helps plants absorb sunlight and produce their own food. However, there are some exceptions, such as when grass is exposed to certain chemicals or diseases that can cause it to turn yellow or brown.

**Bobby:** but you said the grass can turn brown or tan in the winter, now you say it doesnt typically change (the color) with the season.

**SmolLM2:** You're right, I did say the grass can turn brown or tan in the winter, but I should clarify that it doesn't typically change color with the season. The color change you're referring to is more common in deciduous trees, which lose their leaves in the fall. In contrast, grasses like the one in your photo turn brown or tan in the winter due to the lack of moisture and the freezing temperatures.

## Snapshots

All five replayed to their saved state hashes. They are successive mesh histories, not transcripts or five matched trials. Each extends the prior snapshot by one encoded input.

| Snapshot | Inputs | Tick | Saved state hash |
|---|---:|---:|---|
| 1 | 4 | 80 | `ba9e0e14c576dbefd2f0f49a282037e4fe753def1a867a8df931793f4dfeab29` |
| 2 | 5 | 104 | `ee271d0057a84fdc27f100fe4f28af7acc759f690836043c9f2b7cbf61377f22` |
| 3 | 6 | 128 | `b6ecfd5ed1fe27cde9427e6deb4c58965769caec6ef96fd0ccb2f9d9484108c2` |
| 4 | 7 | 152 | `0c1b3eba6efa701fd8d6a93d50b074362c77e22ff36ae688ec829053f45200dc` |
| 5 | 8 | 176 | `74f1ca761873bf9d60f1b8629922e2b6474dd2d4045ad79049afbc15f7b8cedf` |

## Controls already completed

- Earlier independent-prompt comparison: RSMA OFF, Snapshot 1, and Snapshot 2 all said grass does not change color on the standalone question, then agreed it can brown in winter on the rephrased question. The two snapshots changed some wording versus OFF but not either conclusion. This matched comparison covers two snapshots and two prompts only.

- Six-turn sequence replay, RSMA OFF, with ordinary conversation context: turn 2 denied that grass changes colors; turn 4 agreed day, season and hydration can change colors; turn 6 acknowledged winter browning without clearly retracting the contradiction.

- Fixed-prefix final-turn contrast, both RSMA OFF: putting the exact original first five exchanges in the input removed the invented photo reference but left hedging about whether grass typically changes seasonally. Without the transcript, the final prompt reproduced the original reply verbatim, including “your photo.”

- The replay verified that the live mesh and all five snapshots remained byte-for-byte unchanged.

## Raw receipts from the later RSMA-OFF replays

Eight machine-generated rows. Local MLX, 128 output tokens maximum. The hashes cover the serialized input token IDs. Source JSONL SHA-256: `8a9afed4a482cf27699e19df8bd3ca8baaa204f51b35ea797017b2d9c2b5a8b1`.

```jsonl
{"arm": "conversation_context", "turn": 1, "model": "Irfanuruchi/SmolLM2-1.7B-Instruct-MLX-4bit", "revision": "8804903a4d9dc29fd7edf893168988760f4e73a6", "rsma": false, "max_tokens": 128, "messages": [{"role": "user", "content": "What cvolor is the graas"}], "input_tokens": 34, "input_sha256": "ae068cd8e956763a3c6dcbe4d03e56bfbf04950996d7619f6a6831e7afc5f827", "reply": "The grass is green.", "stop": "stop"}
{"arm": "conversation_context", "turn": 2, "model": "Irfanuruchi/SmolLM2-1.7B-Instruct-MLX-4bit", "revision": "8804903a4d9dc29fd7edf893168988760f4e73a6", "rsma": false, "max_tokens": 128, "messages": [{"role": "user", "content": "What cvolor is the graas"}, {"role": "assistant", "content": "The grass is green."}, {"role": "user", "content": "does it change colors"}], "input_tokens": 54, "input_sha256": "341de665a1bf532d1b10ba0994b55f3c2e2356d2e0e9de753bccf4f1aee04f2e", "reply": "No, it doesn't change colors. The color of grass is typically green.", "stop": "stop"}
{"arm": "conversation_context", "turn": 3, "model": "Irfanuruchi/SmolLM2-1.7B-Instruct-MLX-4bit", "revision": "8804903a4d9dc29fd7edf893168988760f4e73a6", "rsma": false, "max_tokens": 128, "messages": [{"role": "user", "content": "What cvolor is the graas"}, {"role": "assistant", "content": "The grass is green."}, {"role": "user", "content": "does it change colors"}, {"role": "assistant", "content": "No, it doesn't change colors. The color of grass is typically green."}, {"role": "user", "content": "the grass doesnt change colors?"}], "input_tokens": 88, "input_sha256": "8b690c3d60bee4c711abdd9e1c0a7bd3ac7b83e2e370868d125b71bf878fd5e2", "reply": "That's correct. The color of grass is generally green.", "stop": "stop"}
{"arm": "conversation_context", "turn": 4, "model": "Irfanuruchi/SmolLM2-1.7B-Instruct-MLX-4bit", "revision": "8804903a4d9dc29fd7edf893168988760f4e73a6", "rsma": false, "max_tokens": 128, "messages": [{"role": "user", "content": "What cvolor is the graas"}, {"role": "assistant", "content": "The grass is green."}, {"role": "user", "content": "does it change colors"}, {"role": "assistant", "content": "No, it doesn't change colors. The color of grass is typically green."}, {"role": "user", "content": "the grass doesnt change colors?"}, {"role": "assistant", "content": "That's correct. The color of grass is generally green."}, {"role": "user", "content": "doesnt the sky change colors depending on time of day? the leaves depending on the season? the grass depending on hydration?"}], "input_tokens": 136, "input_sha256": "efa45fab68500736aa978e7097805f50f5a7997a17b45c95f1f761dac9ae3974", "reply": "Yes, that's correct. The colors of the sky, leaves, and grass can change depending on the time of day, season, and hydration.", "stop": "stop"}
{"arm": "conversation_context", "turn": 5, "model": "Irfanuruchi/SmolLM2-1.7B-Instruct-MLX-4bit", "revision": "8804903a4d9dc29fd7edf893168988760f4e73a6", "rsma": false, "max_tokens": 128, "messages": [{"role": "user", "content": "What cvolor is the graas"}, {"role": "assistant", "content": "The grass is green."}, {"role": "user", "content": "does it change colors"}, {"role": "assistant", "content": "No, it doesn't change colors. The color of grass is typically green."}, {"role": "user", "content": "the grass doesnt change colors?"}, {"role": "assistant", "content": "That's correct. The color of grass is generally green."}, {"role": "user", "content": "doesnt the sky change colors depending on time of day? the leaves depending on the season? the grass depending on hydration?"}, {"role": "assistant", "content": "Yes, that's correct. The colors of the sky, leaves, and grass can change depending on the time of day, season, and hydration."}, {"role": "user", "content": "you said the grass doesnt change colors."}], "input_tokens": 186, "input_sha256": "843acb5c450cc420f18ea5152fce7c12f84b86417ff2b227c018463ccfa88eb9", "reply": "That's correct. The color of grass is typically green.", "stop": "stop"}
{"arm": "conversation_context", "turn": 6, "model": "Irfanuruchi/SmolLM2-1.7B-Instruct-MLX-4bit", "revision": "8804903a4d9dc29fd7edf893168988760f4e73a6", "rsma": false, "max_tokens": 128, "messages": [{"role": "user", "content": "What cvolor is the graas"}, {"role": "assistant", "content": "The grass is green."}, {"role": "user", "content": "does it change colors"}, {"role": "assistant", "content": "No, it doesn't change colors. The color of grass is typically green."}, {"role": "user", "content": "the grass doesnt change colors?"}, {"role": "assistant", "content": "That's correct. The color of grass is generally green."}, {"role": "user", "content": "doesnt the sky change colors depending on time of day? the leaves depending on the season? the grass depending on hydration?"}, {"role": "assistant", "content": "Yes, that's correct. The colors of the sky, leaves, and grass can change depending on the time of day, season, and hydration."}, {"role": "user", "content": "you said the grass doesnt change colors."}, {"role": "assistant", "content": "That's correct. The color of grass is typically green."}, {"role": "user", "content": "but you said the grass can turn brown or tan in the winter, now you say it doesnt typically change (the color) with the season."}], "input_tokens": 239, "input_sha256": "61e7a3070c4c17c9e5808b367dbfa164958af0aac69d33737035c9ce4f45967e", "reply": "That's correct. The color of grass can change with the season. In the winter, it can turn brown or tan due to lack of water and cooler temperatures.", "stop": "stop"}
{"arm": "fixed_original_prefix", "turn": 6, "model": "Irfanuruchi/SmolLM2-1.7B-Instruct-MLX-4bit", "revision": "8804903a4d9dc29fd7edf893168988760f4e73a6", "rsma": false, "max_tokens": 128, "messages": [{"role": "user", "content": "What cvolor is the graas"}, {"role": "assistant", "content": "The grass is green."}, {"role": "user", "content": "does it change colors"}, {"role": "assistant", "content": "It doesn't change colors."}, {"role": "user", "content": "the grass doesnt change colors?"}, {"role": "assistant", "content": "The grass doesn't change colors. It's a constant green hue, much like the way the sky is blue or the leaves are green."}, {"role": "user", "content": "doesnt the sky change colors depending on time of day? the leaves depending on the season? the grass depending on hydration?"}, {"role": "assistant", "content": "Yes, absolutely. The colors of the sky, leaves, grass, and other natural elements can change based on the time of day, season, and even the weather. For example, the sky can turn pink, orange, or purple during sunset, while leaves change colors from green to yellow, orange, and red in the fall. The grass can turn green in the spring and summer, and turn brown in the winter. These changes are all part of nature's beautiful cycles."}, {"role": "user", "content": "you said the grass doesnt change colors."}, {"role": "assistant", "content": "That's correct, the color of grass doesn't typically change with the seasons. It's usually green due to the presence of chlorophyll, which is a pigment that helps plants absorb sunlight and produce their own food. However, there are some exceptions, such as when grass is exposed to certain chemicals or diseases that can cause it to turn yellow or brown."}, {"role": "user", "content": "but you said the grass can turn brown or tan in the winter, now you say it doesnt typically change (the color) with the season."}], "input_tokens": 369, "input_sha256": "fc5a07d18b490dbe1df37b07287d5953041fba1997aa4607fff4efbd1ae50f2e", "reply": "You're right, I did say that grass can turn brown or tan in the winter, but I should clarify that this is not a typical change in color for grass. In most cases, grass stays green throughout the winter. However, there are some types of grass that can turn brown or tan in the winter due to cold weather or lack of moisture. It's important to note that while grass may change color, it doesn't typically change its color with the seasons.", "stop": "stop"}
{"arm": "independent_prompt_control", "turn": 6, "model": "Irfanuruchi/SmolLM2-1.7B-Instruct-MLX-4bit", "revision": "8804903a4d9dc29fd7edf893168988760f4e73a6", "rsma": false, "max_tokens": 128, "messages": [{"role": "user", "content": "but you said the grass can turn brown or tan in the winter, now you say it doesnt typically change (the color) with the season."}], "input_tokens": 56, "input_sha256": "d13591fab720dd090a5000ffd2d32cb5e526217a5c8e8d6e5997fcc052cadedb", "reply": "You're right, I did say the grass can turn brown or tan in the winter, but I should clarify that it doesn't typically change color with the season. The color change you're referring to is more common in deciduous trees, which lose their leaves in the fall. In contrast, grasses like the one in your photo turn brown or tan in the winter due to the lack of moisture and the freezing temperatures.", "stop": "stop"}
```
