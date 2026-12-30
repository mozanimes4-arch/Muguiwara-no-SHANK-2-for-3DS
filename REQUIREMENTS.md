# Requirements

[Português](REQUISITOS.md) · [Back to README](README.md)

`1_preparar.ps1` checks everything in this list and offers to install what is missing. **It needs the internet and stops at once without it.** This page is for anyone who wants the details or prefers to install by hand.

## 1. The game

A copy of **Shank 2** for PC from Steam. `original.json` lists the 3,524 files the build needs (1.4 GB), with names, sizes and checksums, and `montar.py` checks them first.

## 2. Computer

|  | Needed | Tested on |
|---|---|---|
| System | Windows 10 or 11, 64-bit | Windows 11 Pro 22H2 (10.0.22621) |
| Processor | 64-bit x86 | AMD Ryzen 3 3200G, 4 cores |
| Memory | 8 GB suggested, not tested | 14 GB usable |
| Free disk space | 8 GB, plus about 2 GB for the development kit | SSD |
| Internet | Required in step 1 (tools); not used in step 2 | — |

Measured on the test PC, building from nothing with 4 parallel steps: **33 minutes**; the build folder reached **3.4 GB**.

## 3. General tools

| Tool | Minimum | Tested version | Installed by |
|---|---|---|---|
| [Python](https://www.python.org/) | 3.9 | 3.12.10 | winget `Python.Python.3.12` |
| [numpy](https://numpy.org/) | 1.26 | 2.5.5 | pip |
| [Pillow](https://python-pillow.org/) | 10.1 | 13.0.0 | pip |
| [Node.js](https://nodejs.org/) | — | 26.13.0 (LTS) | winget `OpenJS.NodeJS.LTS` |
| [FFmpeg](https://ffmpeg.org/) | — | 9.1 | winget `Gyan.FFmpeg` |
| [Windows PowerShell](https://learn.microsoft.com/powershell/) | — | 5.1 | Windows |

"—" means no minimum has been determined; use a current version.

## 4. New 3DS development kit

In the devkitPro installer, tick **3DS Development**. `1_preparar.ps1` then adds the two extra libraries. devkitPro always installs its current release; these are the versions this project was tested with.

| Component | Tested version |
|---|---|
| [devkitPro installer](https://github.com/devkitPro/installer/releases/tag/v3.0.3) | 3.0.3 |
| [devkitARM](https://devkitpro.org/wiki/Getting_Started) | r68-1 (GCC 16.1.0) |
| [libctru](https://github.com/devkitPro/libctru) | 2.7.1-1 |
| [citro3d](https://github.com/devkitPro/citro3d) | 1.7.1-2 |
| [picasso](https://github.com/devkitPro/picasso) | 2.7.2-3 |
| [tex3ds](https://github.com/devkitPro/tex3ds) | 2.3.0-4 |
| [3dstools (3dsxtool, smdhtool)](https://github.com/devkitPro/3dstools) | 1.3.1-3 |
| [general-tools (bin2s)](https://github.com/devkitPro/general-tools) | 1.4.4-1 |
| 3ds-zlib | 1.3.1-1 |
| 3ds-libjpeg-turbo | 3.1.3-1 |
| [makerom](https://github.com/3DSGuy/Project_CTR/releases/tag/makerom-v0.19.0) | 0.19.0 |
| [bannertool](https://github.com/carstene1ns/3ds-bannertool/releases/tag/1.2.3) | 1.2.3 |

By hand, in the devkitPro MSYS2 terminal:

```bash
pacman -Sy --needed 3ds-dev 3ds-zlib 3ds-libjpeg-turbo
```

### Downloads checked by the script

A file is used only if its SHA-256 matches:

| File | SHA-256 |
|---|---|
| `devkitProUpdater-3.0.3.exe` | `038a99dc84f1ca0b52e9e0e074a94a3b0672e6d7bf0988563f0ab0812dcbb38d` |
| `makerom-v0.19.0-win_x86_64.zip` | `88df4455e60556374e202d507f54ee03fac7493ec9554ab853157524b6d69db0` |
| `bannertool-1.2.3-windows.zip` | `d0f277bd875e2ad411844378155d27afe124780fcccbd81d9a594e886e2dd3c4` |

## 5. Console

A homebrew-enabled **New 3DS, New 3DS XL or New 2DS XL** (the original 3DS is not supported), with 1.2 GB while installing, 600 MB after free. FBI title manager, and `sdmc:/3ds/dspfirm.cdc` for sound (created once with DSP1).

## 6. Check your versions

```powershell
python --version
```

```powershell
node --version
```

```powershell
ffmpeg -version
```

```powershell
C:\devkitPro\devkitARM\bin\arm-none-eabi-gcc.exe --version
```
