# LTX 2.3 22B (fp8 + distilled LoRA) — T2V smoke test

- Date: 2026-12-11
- Machine: NVIDIA GeForce RTX 3060 12GB, Linux
- ComfyUI: 0.48.0 (frontend 1.61.17)
- PyTorch: 2.11.0+cu128 (Python 3.12.16)
- Precision: fp8 checkpoint + bf16 distilled LoRA
- Commit/workflow: ComfyUI main install; manual API graph (template is subgraph-based)

## What was tested
End-to-end text-to-video smoke test (minimal settings) on RTX 3060 12GB.

## Settings (exact)
- Checkpoint: `ltx-2.3-22b-dev-fp8.safetensors` (`CheckpointLoaderSimple`)
- Distilled LoRA: `ltx_2.3_22b_distilled_1.1_lora_dynamic_fro09_avg_rank_111_bf16.safetensors` (`LoraLoaderModelOnly`, strength_model=`1.0`)
- Text encoder loader: `LTXAVTextEncoderLoader` text_encoder=`gemma_3_12B_it_fp4_mixed.safetensors`, ckpt_name=`ltx-2.3-22b-dev-fp8.safetensors`, device=`default`
- Positive prompt: `A small orange cat walking on a sunny windowsill, cinematic, soft light`
- Negative prompt: `blurry, low quality, distorted`
- Conditioning: `LTXVConditioning` frame_rate=`24.0`
- Latent video: `EmptyLTXVLatentVideo` width=`512`, height=`320`, length=`9`, batch_size=`1`
- Noise: `RandomNoise` noise_seed=`12345`
- Sampler: `KSamplerSelect` sampler_name=`euler`
- Scheduler: `LTXVScheduler` steps=`8`, max_shift=`2.05`, base_shift=`0.95`, stretch=`True`, terminal=`0.1`
- Guider: `CFGGuider` cfg=`3.0`
- Decode: `VAEDecode` (video VAE from checkpoint)
- Output: `CreateVideo` fps=`24.0` + `SaveVideo` filename_prefix=`ltx23_test`, format=`auto`, codec=`auto`

## Command / workflow
Queued via ComfyUI API (`/prompt`). First attempt failed because LTX 2.3 checkpoint does not include CLIP/text encoder (`CLIPTextEncode` got None). Fixed by using `LTXAVTextEncoderLoader` (Gemma).

## Result
- Status: success (second attempt)
- Output: `output.mp4`
- Notes: Minimal smoke settings chosen for 12GB VRAM. Full template workflow is subgraph-based.

## Photo editing workflow variant
Use image-to-video / image-conditioned LTX 2.3 templates for editing/animating an existing photo (I2V). Local ComfyUI templates present: `video_ltx2_3_i2v.json` / related LTX 2.3 image-to-video templates in `ComfyUI workflow_templates`.
