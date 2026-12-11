# MiniMax H3 (image) — T2I smoke/quality tests (ComfyUI)

- Date: 2026-12-11
- Machine: NVIDIA GeForce RTX 3060 12GB, Linux
- ComfyUI: 0.48.0 (frontend 1.61.17)
- PyTorch: 2.11.0+cu128 (Python 3.12.16)
- Precision: int8 convrot (diffusion/text encoder options used) / fp16 VAE
- Commit/workflow: Manual API graph assembled from local `image_minimax_h3_t2i.json` template structure

## What was tested
End-to-end text-to-image generation with MiniMax H3 image model in ComfyUI (multiple resolutions/settings).

## Files/models used
- Diffusion: `minimax_h3_image_pruned_int8_convrot.safetensors` (smoke runs) and `minimax_h3_fl2va_pruned_int8_convrot.safetensors` (quality run)
- Text encoder: `qwen3vl_32b_minimax_h3_int8_convrot.safetensors` (smoke runs), `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` (quality run)
- VAE: `minimax_h3_image_vae_fp16.safetensors` (smoke runs), `minimax_h3_video_vae_int8_convrot.safetensors` (quality run)
- LoRA (turbo): `minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors`

## Settings (exact)

### Common graph
`UNETLoader -> (optional LoraLoaderModelOnly) -> ComfySwitchNode -> ModelAttentionBackend -> BasicGuider -> SamplerCustomAdvanced -> VAEDecode -> SaveImage`
with `CLIPLoader(type=minimax)`, `CLIPTextEncode`, `EmptyLatentImage`, `RandomNoise`, `KSamplerSelect`, `BasicScheduler`.
Negative prompt: none (not used in this graph).

### Runs
1. **512x512 smoke (fixed)** — success
   - model: `minimax_h3_image_pruned_int8_convrot.safetensors`
   - text encoder: `qwen3vl_32b_minimax_h3_int8_convrot.safetensors`
   - vae: `minimax_h3_image_vae_fp16.safetensors`
   - size: 512x512, steps: 8, sampler: `res_multistep`, scheduler: `simple`, denoise: 1.0
   - noise seed: 42, turbo LoRA: enabled (switch true, strength 1.0)
   - prompt: `A cute red panda sitting on a wooden bench in a sunny garden, photorealistic, detailed fur`
   - note: first attempt failed (`LTXVSeparateAVLatent` index out of range) because AV-latent separation was not appropriate for this path; fixed by decoding latent directly.

2. **1024x1024** — success
   - same as run #1 except width/height=`1024x1024`
   - output: `output_1024x1024.png`

3. **2048x2048** — success
   - same as run #1 except width/height=`2048x2048`
   - output: `output_2048x2048.png`
   - user feedback: quality not good enough

4. **2048x2048 quality attempt** — success (generation completed)
   - diffusion: `minimax_h3_fl2va_pruned_int8_convrot.safetensors`
   - text encoder: `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors`
   - vae: `minimax_h3_video_vae_int8_convrot.safetensors`
   - size: 2048x2048, steps: 25, sampler: `res_multistep`, scheduler: `simple`, denoise: 1.0
   - noise seed: 42, turbo LoRA: disabled (`ComfySwitchNode.switch=False`)
   - prompt: `A cute red panda sitting on a wooden bench in a sunny garden, photorealistic, highly detailed fur, natural lighting, sharp focus, 85mm photo`
   - output: `output_2048x2048_quality.png`

## Command / workflow
Queued via ComfyUI API (`/prompt`). The local template was UI-subgraph format; graph was reconstructed manually.

## Result
- Status: success (after one graph fix)
- Notes: Model appears to prefer larger resolutions (user observation: 2000x2000+ normal). 12GB VRAM is tight with 32B text encoder.

## Photo editing workflow variant
Use MiniMax H3 image edit template/workflow (local template: `image_minimax_h3_image_edit.json`, also `image_minimax_h3_image_character_swap.json`) for editing existing photos.
