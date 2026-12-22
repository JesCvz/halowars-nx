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
