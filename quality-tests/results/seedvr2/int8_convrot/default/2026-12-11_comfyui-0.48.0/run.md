# SeedVR2 3B (int8 convrot) — image upscale smoke test

- Date: 2026-12-11
- Machine: NVIDIA GeForce RTX 3060 12GB (driver visible via nvidia-smi), Linux
- ComfyUI: 0.48.0 (frontend 1.61.17), ComfyUI-Manager not used
- PyTorch: 2.11.0+cu128 (Python 3.12.16)
- Precision: int8 convrot (model) / fp16 VAE
- Commit/workflow: ComfyUI main install (no custom workflow file saved; API prompt reconstructed)

## What was tested
End-to-end image upscale in ComfyUI using SeedVR2 3B on a 1024x1024 source image (x2 upscale, 1 step).

## Settings (exact)
- Model (diffusion): `seedvr2_3b_int8_convrot.safetensors`
- VAE: `seedvr2_ema_vae_fp16.safetensors`
- Input image: `qwen_test.png` (1024x1024, from Qwen Image 2.1 test output)
- Upscale: `ImageScaleBy` upscale_method=`lanczos`, scale_by=`2.0` (=> 2048x2048)
- Preprocess: `SeedVR2Preprocess`
- Conditioning: `SeedVR2Conditioning` (model + vae_conditioning)
- Sampler: `KSampler` seed=`12345`, steps=`1`, cfg=`1`, sampler_name=`euler`, scheduler=`simple`, denoise=`1.0`
- Postprocess: `SeedVR2PostProcessing` color_correction_method=`none`
- Output: `SaveImage` filename_prefix=`seedvr2_test`

## Command / workflow
Queued via ComfyUI API (`/prompt`) with the node graph above (no UI template export saved).

## Result
- Status: success
- Output: `output.png` (upscaled image)
- Notes: Required tiled VAE decode due VRAM pressure (automatic fallback logged by ComfyUI).

## Photo editing workflow variant
SeedVR2 is an upscaler/restoration model (not a prompt-based photo editor). For photo editing, use the image-edit workflows of the image models in this repo (Qwen Image 2.1 edit / Ideogram 4.6 image edit / MiniMax image edit) and then optionally run SeedVR2 upscale as a final step.
