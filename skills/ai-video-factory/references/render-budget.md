# Render budget (cross-style)

## Formula
frames = minutes x 60 x fps
budget per frame (seconds) = (hours of render allowed x 3600) / frames

Example: a 12-minute film at 24 fps is 17,280 frames. If the render may take 36 hours
(half of a 72-hour cycle), the budget is about 7.5 seconds per frame. At 30 fps the same film
is 21,600 frames and the budget falls to about 6 seconds per frame.

## Hardware
| Machine | GPU | Notes |
|---|---|---|
| Channel owner's HES machine | RTX 5060 Ti, 16 GB, Blackwell | The dots.tts narration server needs CUDA on this class of card. Do not assume it runs elsewhere |
| Abstract channel machine | GTX 1660, 6 GB (per the earlier brief; verify with nvidia-smi) | Cycles is slow on this card. Expect EEVEE for simple shots and lower samples with denoising. Measure before setting a cadence |

## Rules
- Measure seconds per frame on the real machine at the planned sample count, on a pilot,
  before any cadence is promised.
- If the measured figure is over budget: reduce samples, use EEVEE for simple shots, reuse
  shots, or lengthen the cycle. Never cut quality or hand-edit a render to hit a date.
- The render step is shared. Recipe 20 of the prompt library (render three clips, check the
  first frames, deliver one joined file) becomes the batch-render procedure for every style.
- Blender runs one job at a time on one GPU (the BLENDER.lock rule in the HES 3D line).
  Voice generation and Blender share VRAM, so run them in sequence, not in parallel.
- Record per-stage time in the project's WORKFLOW.md. The cadence decision depends on it.
