# halowars-nx

An unofficial, work-in-progress port of Halo Wars (Xbox 360) to the Nintendo Switch, for consoles that run homebrew.
The game's code is translated to C++ ahead of time and compiled. It is not an emulator.

**Status: in development. Playable on Windows in our tests; nothing runs on the Switch yet.** There are no downloads:
you build it yourself.

| Windows, with the port's own Direct3D 12 renderer | |
|---|---|
| Works in our tests | menus, videos, the start of the basic tutorial, the opening fights of the first campaign mission, skirmish against the computer on Blood Gulch; sound (levels measured, not yet checked by ear); saving; 30 frames a second, the game's own rate |
| Not tested | finishing a campaign mission, the other missions, most skirmish maps, co-op, multiplayer, any PC but the one it is made on |
| Switch | not started: no build has run on a console |

Expect faults. What was measured, and what is still open, is in `docs/halowars-notes.md`.

## No game files here

This repository contains nothing from the game: no game files, no executable, no translated game code, no shaders. You
need your own disc image of Halo Wars. The port targets one version only:

| | |
|---|---|
| Title ID / media ID | 4D530808 / 63AA304D |
| Version | 0.0.0.10, without a title update |
| `default.xex` SHA-256 | `d52ad689ff81a19124a0cb9d7383d53dcad7a49225ee416e53dd8b666b362087` |

Please don't open issues or pull requests that contain or link to game files. A pre-commit check
(`tools/halowars/repo_guard.py`) refuses them. Turn it on in your copy with `git config core.hooksPath .githooks`.

## Building

[docs/building.md](docs/building.md) is the kit's guide and still speaks of its first game. For this port:

- **The game:** `python tools/halowars/disc.py "path/to/Halo Wars.iso" path/to/output` checks your own disc image and
  extracts it. The build makes the translated code and the shaders from it, on your PC.
- **Microsoft's shader compiler (DXC) is not in this repository.** Download it yourself from the releases of
  [DirectXShaderCompiler](https://github.com/microsoft/DirectXShaderCompiler/releases). Put `dxc.exe`, `dxcompiler.dll`
  and `dxil.dll` (x64) in `app/thirdparty/reblue-XenosRecomp/thirdparty/dxc-bin/bin/x64/`, and `dxcompiler.lib` (x64)
  in `lib/x64/` beside that `bin` folder. We build with version 1.10.2611.19.

## What is where

- `docs/halowars-notes.md`: how the executable is translated, with the evidence for each setting
- `docs/halowars-graphics-hooks.md`: what is known about the game's graphics code
- `tools/halowars/`, `tests/halowars/`: the tools written for this port, and their tests
- `docs/kit-readme.md`: the README of the kit this port is built on

Much of the rest still belongs to the kit's first game, Beautiful Katamari, and is being replaced.

## Credits

Built on [renut_nx_ultimate_base](https://github.com/ChanseyIsTheBest/renut_nx_ultimate_base) (commit `5c5e409a`) by
ChanseyIsTheBest and the port authors it credits. That includes the renderer from
[reNut](https://github.com/masterspike52/reNut) and the ReXGlue SDK. The published research of
[HaloWarsiOS](https://github.com/ibuhs/HaloWarsiOS) gave leads that were checked against this version of the game. No
code was taken from it.

## Licence

GPL-3.0, as the kit: see `LICENSE`. Bundled libraries keep their own licences.

Halo Wars is a trademark of Microsoft. This project is not affiliated with or endorsed by Microsoft or the game's developers.
