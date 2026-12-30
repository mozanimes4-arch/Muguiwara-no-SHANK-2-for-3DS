# Muguiwara no SHANK 2 for New 3DS

Unofficial New 3DS adaptation of **Shank 2** (Klei Entertainment, 2012).
Adaptation by **Nameless99_Afro, Malolo**.

[Instruções em português](LEIA-ME.md)

> **This repository contains nothing from the game**: no art, sound, music, movies or levels, and no ready-made CIA. It is code only. You need your own copy. The scripts read that copy, without changing it, and build the New 3DS version on your computer.

## What you get

- The full single-player campaign: 8 levels, with movies, music, bosses, weapons and grapples
- Saves, continue, difficulty levels, and a test menu
- Menus in Portuguese and English (*Opções > Idioma*)

Multiplayer (survival) is not included.

## What you need

- **Shank 2** for PC, installed from Steam (your own copy)
- A homebrew-enabled **New 3DS, New 3DS XL or New 2DS XL** (the original 3DS is not supported), with 1.2 GB while installing, 600 MB after free
- Windows 10 or 11, 64-bit, with 8 GB free
- **An internet connection for step 1**, which downloads the tools

Every tool and development kit, with versions: **[REQUIREMENTS.md](REQUIREMENTS.md)**.

## Build it (Windows)

Download this repository (*Code > Download ZIP*), extract it, and open PowerShell in that folder.

**1. Prepare the computer** (first time only, needs the internet):

```powershell
powershell -ExecutionPolicy Bypass -File .\1_preparar.ps1
```

It checks the connection first and stops if there is none. Then it installs whatever is missing: Python, Node.js, FFmpeg and devkitPro (tick **3DS Development** in its installer), makerom and bannertool. It asks before each one; answer `S` or `Y`.

**2. Build the game** (works offline):

```powershell
powershell -ExecutionPolicy Bypass -File .\2_montar.ps1
```

It looks for the game in your Steam library. If it cannot find it, say where it is:

```powershell
powershell -ExecutionPolicy Bypass -File .\2_montar.ps1 -Jogo "D:\Games\Shank 2"
```

Expect 20 to 90 minutes, depending on the PC. If it stops, run it again and it resumes where it left off.

**3. Install:** Copy `PARA_O_3DS\cias` to the SD card and install `Shank2.cia` with FBI. Sound needs `sdmc:/3ds/dspfirm.cdc`; if the game is silent, run DSP1 once. Prefer the Homebrew Launcher? Copy the `3ds` folder inside `PARA_O_3DS\PASTA_so_se_nao_usar_o_CIA` instead.

Controls are listed in [COMO_JOGAR.txt](COMO_JOGAR.txt) (in Portuguese).

## How it works

1. **Check.** `montar.py` finds the game and compares it with `original.json`, which holds only file names, sizes and checksums.
2. **Extract.** The scripts read the original formats into a local folder, `trabalho/`. Your copy is only read, never changed.
3. **Convert.** Scenery is flattened, shrunk for a 400 x 240 (up to 800 x 240) screen and cut into pages that are streamed as the camera moves. Sound becomes ADPCM and movies are re-encoded for the console.
4. **Translate.** The game logic is written in JavaScript; `js2c.js` translates it to C, so the handheld runs native code.
5. **Compile.** The C code is compiled with devkitPro (`arm-none-eabi-gcc`) into the final CIA.

| Folder | Contents |
|---|---|
| `codigo/shank2/tools` | Readers for the original formats: levels, animations, textures, rules, sound banks |
| `codigo/shank2/conv` | Converters, and the JavaScript-to-C translator |
| `codigo/shank2/jogo` | Game logic in JavaScript |
| `codigo/portateis/motor` | Engine shared by the handheld versions |
| `codigo/shank2/3ds/motor` | Console-specific code: video, sound, controls, saves |

## Tested

- The whole build was run from scratch on one Windows PC with this repository (33 minutes).
- The version built that way opened and played all 8 levels in Azahar, and its CIA installed and started.
- In Azahar, the sharp 800-column mode shows only half of the picture. That is an emulator limit: tap the bottom screen to switch to the normal mode.
- The game was checked in the PPSSPP emulator (PSP) and the Azahar emulator (New 3DS).
- Not tested: other PCs, Windows 10, Linux and macOS, and automatic Steam detection on other PCs.

## If something fails

- The message names the step; details are in `trabalho/registros/<step>.txt`.
- "This folder is missing files of the game": give the folder that has `data` and `data-pc` inside. In Steam, right-click the game, then *Manage > Browse local files*, and copy that path.
- Incomplete copy: in Steam, use *Properties > Installed Files > Verify integrity*.
- A warning about different files means your edition is not the one used for testing. The build still tries.
- Short of memory? Use fewer parallel steps: `.\2_montar.ps1 -Processos 2`.

## Do not share the result

`trabalho/`, `PARA_O_3DS/` and the built game contain material from your copy and are for your own use. `.gitignore` keeps them out of the repository. `python confere_pacote.py --jogo "path to the game"` checks that no original file has slipped in.

## Credits

Shank 2 is a work and trademark of Klei Entertainment. This is an unofficial adaptation, not affiliated with or endorsed by Klei or the console maker.
