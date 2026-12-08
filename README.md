# UniXNU-caihong

UniXNU board package for the **OnePlus Pad Pro** (OPD2404, codename `caihong`, Qualcomm SM8650 "pineapple").

## Status

| Stage | State |
|---|---|
| Board file (this repo) | skeleton, generated from `UniXNU-sheng`, device items marked `TODO` |
| UEFI firmware | `github.com/huohua135/uefi-caihong` (Mu-Silicium fork with `caihongPkg`, CPU Vectors fix, UniXNUPkg, DarwinBoot) builds on ubuntu CI |
| XNU + userland | not started on this route |
| Display / touch / UFS | **not** ported to UniXNU yet |

The previous route (sweet/shim) reached `Early boot complete` + SpringBoard logo on a
single HFS root, but iOS needs a separate APFS **Data** volume for the
migration/installation chain, which that kernel cannot provide. See
`docs/PORTING-NOTES.md` in this repo for what was learned and what carries over.

## Milestones

1. **Stage 0** – `unixnu build kernel` + `unixnu build firmware` + `unixnu bootimg` produce a
   boot image that shows the UniXNU menu and reaches the XNU console.
2. **Stage 1** – native UFS + a simple framebuffer (legacy display) + HFSX/APFS root mount.
   `CONFIG_XNU_NATIVE_LEGACY_DISPLAY=y` is the CPU-rendered path used by QEMU/DroidVM, so
   this does not need the GPU.
3. **Stage 2** – touch (Novatek NT36532), data seed, skip-setup → Hello/Setup.
4. **Stage 3** – Adreno 750 GPU (NativeAdreno A750 kits + Turnip a7xx) → desktop.

## Known hardware facts (from the sweet/shim port)

```
panel        3000x2120, stride 12000, framebuffer pa 0xd5100000
logical UI   1125x2436 (CoreAnimation only renders at this size)
UFS          controller pa 0x1d84000, UFS 4.0
partition    "unixnu" GPT entry, 4K LBA 90231552..123785983 (128 GiB)
ADT          must use highmem: dram-base 0x8C0000000
```

## Build (outline)

```sh
git clone --recurse-submodules https://github.com/UniXNU/UniXNU
git clone https://github.com/huohua135/uefi-caihong
git clone https://github.com/huohua135/UniXNU-caihong
cd UniXNU
./unixnu defconfig caihong_defconfig -D ../UniXNU-caihong
./unixnu fetch
./unixnu build kernel
./unixnu build package
./unixnu build firmware --uefi ../uefi-caihong
./unixnu build payload --unique-chip-id <hex> --trust-cache <bundle> --data-ramdisk <seed>
./unixnu bootimg --uefi ../uefi-caihong --dtb <caihong.dtb>
fastboot boot out/caihong/boot/boot.img
```

## TODO (device-specific)

- `soc_source = "sm8650"`: caihong DTS source / fetch script
- UFS: SM8650 UFS driver component (sheng uses `ShengUfs`)
- display: SM8650 DPU legacy display provider (start with `NativeLegacyDisplay`)
- touch: Novatek `nf_nt36532` (sheng's `NativeNovatekTouch` is the reference)
- GPU: Adreno 750 kits, GMU firmware from the tablet's `/vendor/firmware`
- PMGR: SM8650 power domains for UFS/GPU
- ADT: `scripts/make-caihong-adt.py` still emits the sweet-port ADT; needs UniXNU
  `[adt]` sections (product/defaults/buttons are in `board.toml`)

## References

- `UniXNU/UniXNU-sheng` – the working SM8550 reference this skeleton came from
- `tycykp/UniXNU-OnePlus-Ace5` – same SoC (SM8650) community port, reached Hello/Setup
- `D:\ios\RESUME.md`, `D:\ios\STAGE0-UniXNU-清单.md`, `D:\ios\UNIXNU-迁移评估.md`
