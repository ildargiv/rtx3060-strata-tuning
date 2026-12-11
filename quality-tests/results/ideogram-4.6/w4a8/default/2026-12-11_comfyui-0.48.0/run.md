# Ideogram 4.6 (W4A8) — T2I tests (ComfyUI)

- Date: 2026-12-11
- Machine: NVIDIA GeForce RTX 3060 12GB, Linux
- ComfyUI: 0.48.0 (frontend 1.61.17)
- PyTorch: 2.11.0+cu128 (Python 3.12.16)
- Precision: W4A8 diffusion model (safetensors), int8 text encoder

## What was tested
End-to-end text-to-image generation in ComfyUI using Ideogram 4.6 W4A8 (without Magic Prompt LoRA).

## Files/models used
- Diffusion: `ideogram_4.6_w4a8.safetensors` (`models/diffusion_models/`)
- Text encoder: `qwen3vl_8b_int8_convrot.safetensors` (`models/text_encoders/`) (already present)
- VAE: `flux2-vae.safetensors` (`models/vae/`)
- Not used (missing): `qwen3vl_8b_ideogram_4.6_magic_prompt_lora_bf16.safetensors`

## Settings (exact)
- Loader: `UNETLoader` unet_name=`ideogram_4.6_w4a8.safetensors`, weight_dtype=`default`
- CLIP: `CLIPLoader` clip_name=`qwen3vl_8b_int8_convrot.safetensors`, type=`ideogram4`, device=`default`
- VAE: `VAELoader` vae_name=`flux2-vae.safetensors`
- Prompt encoding: `CLIPTextEncode` (direct prompt, no Magic Prompt node/LoRA)
- Sampler: `KSamplerSelect` sampler_name=`euler`
- Noise: `RandomNoise` noise_seed=`42`
- Scheduler: `Ideogram4Scheduler` steps=`12`, mu=`1.25`, std=`2.25`, alpha=`0.25`
- Guidance: `BasicGuider` (no CFG node; template-style graph)
- Decode: `VAEDecode`
- Save: `SaveImage` filename_prefix varies

### Runs
1. **1024x1024** — OOM (first attempt)
   - error: CUDA out of memory during `SamplerCustomAdvanced`
2. **768x768** — success
   - prompt: `A cozy coffee shop interior, warm morning light, wooden tables, a cup of cappuccino with latte art, photorealistic, high detail`
   - output: `ideogram46_test_00001_.png`
3. **1024x1024** — success (retry)
   - same prompt/seed/settings
   - output: `ideogram46_1k_00001_.png`
4. **1280x1280** — success
   - same prompt/seed/settings
   - output: `ideogram46_1280_00001_.png`
5. **2016x2016 (2k, portrait/girl prompt)** — submitted
   - prompt: `Portrait of a young woman with freckles and red hair, wearing a denim jacket, standing on a city street at golden hour, natural smile, cinematic lighting, shallow depth of field, photorealistic, high detail`
   - note: result may OOM on 12GB; check output/history

## Command / workflow
Queued via ComfyUI API (`/prompt`) using a simplified graph (Magic Prompt/LoRA bypassed).

## Result
- Status: partial success (768/1024/1280 succeeded; 1024 first attempt OOM; 2016 pending)
- Notes: 12GB VRAM is borderline at >=1024; OOM can depend on VRAM state.

## Photo editing workflow variant
Use official template: `image_ideogram_4_6_image_edit.json` (ComfyUI workflow templates). Requires same model files; Magic Prompt LoRA recommended for the template's prompt-expansion branch.
