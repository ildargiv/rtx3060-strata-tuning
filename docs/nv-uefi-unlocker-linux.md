# nv-uefi-unlocker on Linux (RTX 3060 12GB / GA106) — repeatable steps

This documents the exact path used in [journal 012](../journal/entries/012.md) to apply
`nv-uefi-unlocker` on an RTX 3060 12GB (GA106) running Omarchy/Arch Linux with systemd-boot.
It is **not** an official instruction from the unlocker project — read its docs first:

- Project: https://github.com/physicsdolphin/nv-uefi-unlocker
- FAQ (RU): https://github.com/physicsdolphin/nv-uefi-unlocker/blob/main/docs/faq.md

## What it does

A UEFI pre-boot EFI app patches NVIDIA GPU registers before the OS/driver loads to remove the
GeForce Tensor/FP16/BF16/TF32 throughput limiter (for AI workloads). No VBIOS flash; the change is
RAM-only and is cleared by a full power-off.

## This machine (confirmed)

- GPU: RTX 3060 12GB GA106 (`10de:2504`, ASUS `881d`), 170 W
- OS: Omarchy Linux (Arch), kernel `7.3.6-11-omarchy`
- Driver: `nvidia-open` 620.73.04 (`linux-omarchy-nvidia-open`)
- Boot: UEFI, Secure Boot disabled, systemd-boot on `/boot` (ESP, vfat, `/dev/sda1`)
- Motherboard: INTEL X99-XD3 (AMI 5.11)

## Steps

1. Download and verify the release:
   ```bash
   mkdir -p /tmp/nvuu && cd /tmp/nvuu
   curl -L -o nv-uefi-unlocker-v2.2.1.zip \
     https://github.com/physicsdolphin/nv-uefi-unlocker/releases/download/v2.2.1/nv-uefi-unlocker-v2.2.1.zip
   curl -L -o SHA256SUMS.2.2.1 \
     https://github.com/physicsdolphin/nv-uefi-unlocker/releases/download/v2.2.1/SHA256SUMS.2.2.1
   grep nv-uefi-unlocker-v2.2.1.zip SHA256SUMS.2.2.1 | sha256sum -c -
   unzip -o nv-uefi-unlocker-v2.2.1.zip -d pkg
   ```

2. Build the USB/ESP root for Ampere (RTX 30 / GA10x):
   ```bash
   cd /tmp/nvuu/pkg
   bash make-usbroot.sh --family 30 --no-install-prompt
   ```
   Output: `pkg/usbroot/` containing `EFI/BOOT/BOOTX64.EFI` and the `ga102` `.bin` assets.

3. Install to the ESP **without touching existing boot files** (example; adjust paths for your system).
   Copy the loader to its own folder and copy assets to the ESP root (the loader reads assets from the
   same volume root). Do **not** overwrite `/boot/EFI/BOOT/BOOTX64.EFI`.
   ```bash
   sudo install -d -m 0755 /boot/EFI/nvunlock
   sudo cp -f /tmp/nvuu/pkg/usbroot/EFI/BOOT/BOOTX64.EFI /boot/EFI/nvunlock/BOOTX64.EFI
   for f in booter_load_ga102.bin gsp_boot_ga102.bin gsp_boot_desc_ga102.bin \
            fwimage_ga102.bin fwsignature_ga102.bin scrubber_ad10x.bin v67-ga102-four-plm.bin; do
     sudo cp -f "/tmp/nvuu/pkg/usbroot/$f" "/boot/$f"
   done
   printf '%s\n' '\EFI\systemd\systemd-bootx64.efi' | sudo tee /boot/chain-target.txt
   ```

4. Add a firmware boot entry (one-time selectable):
   ```bash
   sudo efibootmgr --create --disk /dev/sda --part 1 \
     --label "NVIDIA GPU Unlock" --loader '\EFI\nvunlock\BOOTX64.EFI'
   ```
   Keep your normal bootloader as default; pick "NVIDIA GPU Unlock" from the one-time boot menu (F12)
   for a cold boot, or use `efibootmgr --bootnext <id>` for a single reboot.

5. Cold boot -> select **NVIDIA GPU Unlock** -> press Space/Enter at the 30 s confirmation prompt.
   The tool runs, then chainloads systemd-boot/Omarchy.

## Verify

- Boot log (written to ESP root): `/boot/loader.log` should end with
  `SELECTOR RESULT: transaction complete` and
  `HANDOFF-OUT: ... ss0_unlock=true ss1_unlock=true plm_open=true`.
- In Linux, `tools/diag-unlock.py` (from the nv-uefi-unlocker repo) can read state; on kernels with
  `CONFIG_IO_STRICT_DEVMEM=y` it cannot mmap BAR0 without `--force-diag` (which unbinds the NVIDIA
  driver and will drop a graphical session).
- Benchmark (post-unlock, RTX 3060 12GB, 8192x8192 matmul, n=1): FP16 46.69 / BF16 47.94 / TF32 23.60
  / FP32-control 9.30 TFLOPS (see `scripts/bench_tensor_unlock_matmul.py`).

## Safety / caveats

- Volatile: full power-off clears the unlock. Repeat on every cold boot.
- Recovery: if anything hangs/black-screens, power off fully and boot normally without the unlock entry.
- Keep the 30 s confirmation gate (do not add `i_know_what_i_am_doing.txt`) unless you know why.
- Do not overwrite your existing EFI bootloader files.
- Sleep/hibernate may drop the unlock (see project FAQ).
