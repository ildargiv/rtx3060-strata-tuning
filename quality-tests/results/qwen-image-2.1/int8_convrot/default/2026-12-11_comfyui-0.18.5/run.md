# Quality test run (image generation)

## Meta
- Date/time: 2026-12-11 (local)
- GPU/HW: NVIDIA GeForce RTX 3060 12GB (driver 620.73.04, CUDA UMD 13.5), Linux (Omarchy/Arch)
- Model: Qwen-Image-2.1
- Quant: int8_convrot (diffusion model) + qwen3vl_8b_int8_convrot (text encoder)
- Reasoning level: default (not applicable; image model)
- Engine/runtime: ComfyUI 0.18.5 (comfy-aimdo 0.6.2, comfy-kitchen 0.2.43, PyTorch 2.11.0+cu128, Python 3.12.16)
- Context: n/a (image model)
- Settings (seed, steps, cfg, sampler, scheduler, resolution, denoise): seed=447606998181262, steps=25, cfg=1, sampler=euler, scheduler=simple, 1024x1024 (1MP), denoise=1.0
- Test suite: Official Qwen-Image-2.1 ComfyUI text-to-image template (Comfy-Org/workflow_templates `image_qwen_image_2_1_t2i.json`)
- Tester (GitHub): ildargiv

## Model files
- `diffusion_models/qwen_image_2.1_int8_convrot.safetensors`
- `text_encoders/qwen3vl_8b_int8_convrot.safetensors`
- `vae/qwen_image_2.1_vae_bf16.safetensors`

Reference: https://docs.comfy.org/tutorials/image/qwen/qwen-image-2-1

## Results

| Test | Result | Score | Notes | Artifact |
|---|---|---:|---|---|
| T2I-001 (official template prompt, 1024x1024) | PASS | n/a | Image generated successfully; no node errors; output 1024x1024 PNG | artifacts/t2i-001/ |

## Prompt (exact)
Greyscale fashion editorial portrait of an avant-garde woman tilted upwards in profile, captured with striking high-contrast chiaroscuro lighting. She wears oversized, thick-rimmed circular black sunglasses and dramatic, avant-garde black draped headgear that frames her face. Her dark lips are slightly parted, revealing a subtle glimpse of white teeth. The minimalist solid light grey background emphasizes the bold graphic shapes and deep shadows. High-fashion photography, sharp focus, 8k resolution, cinematic mood.

Negative prompt: (empty)

## Notes
- This is an image-generation smoke test (not an ai-model-tests LLM test). Result recorded as-is.
- Generation completed via ComfyUI `/prompt` API (prompt accepted, no node errors, status success).
- ComfyUI warned: "PYTORCH CUDA VERSION BELOW 13.0" / "upgrade PyTorch to cu130 or newer"; generation still completed on cu128 build.
- Repro artifact includes the official workflow JSON: `artifacts/t2i-001/workflow_official_t2i.json`.
