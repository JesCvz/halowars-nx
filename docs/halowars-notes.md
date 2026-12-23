# Halo Wars notes

Target: `default.xex` 0.0.0.10, title 4D530808, media 63AA304D, XDK 2.0.7776, Direct3D linked with LTCG.
Started from renut_nx_ultimate_base 5c5e409a.

## Translation

| Check | Result (2026-12-22) |
|---|---|
| Functions registered | 39,548 (26,921 of them in `.pdata`) |
| Unresolved calls or branches | 0 |
| `tools/built_ptr_scan.py` | 0 candidates left |
| Translated twice | identical output, 362 files |

### Same addresses as 0.0.0.11

HaloWarsiOS (github.com/ibuhs/HaloWarsiOS) documents revision 0.0.0.11. Its published addresses were used as leads
only, and each one below was then checked in this executable. All of them matched, so its other findings are strong
leads. They still have to be checked one by one.

| What | Address | Evidence in this executable |
|---|---|---|
| setjmp | 0x82541970 | the image's only `std r13,152(r3)`, at 0x825419D4 |
| longjmp | 0x82541530 | the image's only `ld r13,152(rN)`, at 0x825415B4 |
| Fibers: convert, convert back, delete | 0x825EC4C8, 0x825EC558, 0x825EC688 | read the thread at r13+0x100 and its fiber at +0x164 |
| Fibers: create | 0x825EC5A8 | function start; keeps its three arguments and allocates a 0xA50-byte record |
| Fibers: switch | 0x825EC6E8 | a branch over its exception data to the switch at 0x825EC780 |
| 15-way jump without a bounds check | 0x8233329C | the table at 0x82089E10; entry 16 on belongs to the next function |

### Added by hand

`app/overrides.toml` lists every function with its evidence: 20 small ones reached through virtual tables, 4 targets
of tail jumps, 6 callbacks whose address the game builds in code, and 2 that the generator had cut in two.

### Calling convention

- `tools/cc_entry_census.py`: "none", as the passes require (39,265 functions).
- `tools/cc_exit_census.py`: 18 of 28,796 indirect call sites. 17 are the debug trap `twi 31,r0,22`. The other
  (0x826ED7C0, r8) is exception data after a call at 0x826ED914 that never returns, read as code: 0x82089B68 is an address.

Both ran on a copy of the generated code taken partway through the passes.

### Lists of the kit's first game

`app/src/cpu/hot/*.txt` and `banjo_hot_opt.inc` held Beautiful Katamari's addresses. `prefetch_ahead.py` applied 78 of
its rules to Halo Wars without a word, and `localize_native.py` stopped on its list. They are empty until we measure this game.

### Building

The app's build target runs the translator and every pass by itself. Never run them by hand while it builds.

If a pass stops partway, the next build keeps the half-processed files ("1 module(s) up to date") and fails again in
`dead_ctx_defs.py`. Before building again, run `tools\codegen.ps1`, which always translates afresh, then delete
`app\generated\codegen.stamp`.

## Left off for now

`non_volatile_as_local`, `non_argument_as_local` and `elide_lr_stores` make the code faster, but need an audit of
this game's calling convention first (`tools/read_before_write.py`, `tools/non_argument_audit.py`).

## First starts on Windows (emulated graphics)

- The first start stopped at 0x826E6910, a function named only in a virtual table: `tools/halowars/pointer_functions.py` found 97.
- With them, four starts of four reached the main menu, and one went on into the tutorial with working controls, at 30 fps.
- Test builds: `RENUT_POST_TO=1` stops the speed passes after the first. The code is slower, not different.
- Open: part of the tutorial's terrain is drawn black or in false colours; the log repeats an "invalid" texture fetch constant.

## The renderer on Windows (2026-12-22)

Not tested: stopping the program in the middle of a save. The write took about 3 ms, too short to hit by timing.

Measured on one PC at 1280x720, in Release builds. "Mission 1" is only its opening; no mission was finished.

| Run, stopped by us at the end | Length | Result |
|---|---|---|
| Mission 1, videos and opening (the vehicle then stands still) | 11 min | no crash |
| Skirmish on Blood Gulch, quiet | 11.7 min | no crash |
| Skirmish on Blood Gulch, scouting and fights at the enemy base | 13.8 min | no crash |
| Skirmish on Blood Gulch, attack on the neutral camp | 4.7 min | no crash |

No run had a missing shader or a draw reported as not drawn.

### Numbers for the Switch

- 30 frames a second, the game's own rate; the lowest 10 seconds in play had 28.8 (frame captures excluded).
- Up to about 2,030 draws a frame in the skirmish and 1,830 in mission 1.
- Peak memory of the whole process: 1.3 to 1.4 GB, and 1.9 GB in the run that also made frame captures.
- Busiest threads: the game's main thread and the render thread, equal at about 24 % of a PC core each in mission 1 and
  12 % in the skirmish.

### Checks

| Check | Result |
|---|---|
| `hook_bypass_check.py` | 366 hooked addresses, 0 bypassed |
| `unhooked_d3d_check.py --strict` | 39,126 functions, none needs a hook |
| `hook_addresses.py --build` | 327 hooked addresses, 0 misplaced |
| `built_ptr_scan.py` | 0 candidates (39,646 functions registered) |
| Delta layout guard | `retired` in every run. One run first warned that no constant had changed: it sat in a still menu; in play all 13,759 changes were marked |
| A save loaded after a restart | works (mission 1's first save) |
| Two movies missing (the logos and the opening of mission 1) | the game goes on without them |
| Snapshot verify (`--banjo_renut_snapshot_deltas_verify=true`) | mission 1: 8.8 million draws, 0 differ. Skirmish, three runs: 20 of 14.9 million, 10 of 14.1 million and 17 of 5.6 million differ |
| `cg13_census.ps1` | not 0, see below |

**The draws that differ.** The check logs the first eight of a run. All of those differ first at the device's word
+0x2E30, and in each run all came within one ten-second report, while the map loaded. 0x82204008 and
0x82203138 write that word when a thread other than the device's locks memory: it is the range the console must flush
from its GPU caches, and the renderer does not read it. So it most likely changed while the draw was being copied. Not
proven for the draws that were not logged. The check was left as it is.

**Denormals (CG-13).** Every run met some, most of them at loading, in these functions. It matters for the Switch build,
whose one flush mode turns them to 0:

- 0x823E4190: by far the most (two instructions, 136,555 each at loading). It copies the fourth number of a vector.
- 0x82ACBC18: once a frame in the skirmish. It only compares the number with 1.0, so 0 gives the same answer.
- 0x829B4E98: 31 times, a division that shortens a vector to a maximum length.
- In the attack on the camp: at most 4 of 298,240 stretches of code a second.

Only 0x82ACBC18 is shown to be harmless. Read the others before the Switch build relies on the one mode.

### Compared with emulated graphics

The reference is a build with the renderer off, started with `--gpu_allow_invalid_fetch_constants=true`.

- Menus, and the scripted scenes that open mission 1: the same picture.
- In play, mission 1: not the same. The reference is dim and blue all over, without fog of war, and its minimap shows
  the whole map. Ours is lit as in the scripted scenes and has fog. In ours, enemy units appear exactly where the lit
  area reaches them, which is the game's own decision, so the reference looks to be the one at fault. Not proven.
- The videos of mission 1 and the whole skirmish on Blood Gulch are black in the reference: nothing to compare with.

### Fog of war

Enemy units outside our sight are not drawn at all. At the enemy base, six of them stood within the picture in memory;
the game sent no draw for them, neither for the picture nor for the shadows. Their models are drawn once a scout sees
them. Buildings seen before stay, darkened.

### Warnings that mean nothing

"exponent adjust ... which Renut does not apply" is out of date: `sasrt_renut_texture_exp_adjust`, on by default, applies it.
