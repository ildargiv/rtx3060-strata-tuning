# Drama 3 (W4A8 experts) — Russian TTS tests (ComfyUI)

- Date: 2026-12-11
- Machine: NVIDIA GeForce RTX 3060 12GB, Linux (64GB RAM)
- ComfyUI: 0.48.0 (frontend 1.61.17)
- Custom node: `ComfyUI-Drama3` (PedroMarinhoDev) installed in `ComfyUI/custom_nodes/ComfyUI-Drama3`
- Precision/format: W4A8 experts safetensors (model) + drama3 codec safetensors

## What was tested
End-to-end Russian text-to-speech in ComfyUI (no reference voice cloning).

## Files/models used
- Model: `drama3_w4a8experts_bf16.safetensors` (placed in `models/diffusion_models/`)
- Codec: `drama3_codec.safetensors` (placed in `models/vae/`)

## Settings (exact)
- Loader (`Drama3Loader`):
  - model_name=`drama3_w4a8experts_bf16.safetensors`
  - experts=`in RAM`
  - expert_cache_gb=`0`
  - second_gpu=`none`
  - split_layer=`0`
  - pin_experts=`True`
- Codec loader (`Drama3CodecLoader`): codec_name=`drama3_codec.safetensors`
- Generate (`Drama3Generate`):
  - voices=`{}` (no reference voice)
  - temperature=`1.0`
  - top_p=`0.9`
  - top_k=`0`
  - max_frames=`0`
  - split_long_text=`True`
  - speakers=`one take per line`
  - voice_guidance=`1.0`
- Decode (`Drama3Decode`): shorten_long_pauses=`True`
- Save (`SaveAudio`): format default (FLAC output)

### Runs
1. **Russian test** (seed=`42`)
   - text: `Привет! Это тест синтеза речи на русском языке. [пауза] Как слышно? Звучит ли голос естественно?`
   - output: `test_ru.flac`

2. **Russian joke** (seed=`7`)
   - text: `— Алло, это мастер по ремонту?
— Да.
— У меня холодильник сломался.
— А что он делает?
— Стоит в углу и молчит.
— Так это же не холодильник, это тёща!`
   - output: `joke_ru.flac`

## Command / workflow
Queued via ComfyUI API (`/prompt`) using Drama3 nodes (`Drama3Loader -> Drama3Generate -> Drama3Decode -> SaveAudio`).

## Result
- Status: success (both runs)
- Notes: Without reference voice the model invents a voice; rerun with different seed for another voice.

## Photo editing workflow variant
Not applicable (TTS model). No photo-editing workflow.
