# Halo Wars: how the graphics can be taken over

Read from `default.xex` 0.0.0.10 (XDK 2.0.7776, D3D9LTCG) on 2026-12-22, before anything had run. The recommendation
was followed the same day and works: menus, the first mission and a skirmish are drawn by the renderer on Windows.
`tools/halowars/d3d_map.json` holds the roles as they are used now, and goes before the table below.

## Recommendation

Use the kit's normal method: replace the game's Direct3D functions with the renderer's. The fallback (NFSMW-Renut's:
let the game's own Direct3D run and take over only what talks to the GPU) is not needed on this evidence.

Why:

- **The functions are still there.** The game calls 187 functions of the library (0x821F8000-0x8221E000). Setting the
  pixel shader, vertex shader, index buffer and depth target is each done by one library function, and no game code
  stores a pointer there itself (0x825A6360 stores a non-word value at +0x3094, so it is most likely another record).
- **All draw packets are built in the library**, in 14 functions. None is built in the game's own code.
- **The device record matches** XDK 7776 as peggle1-nx measured it: the bound-object offsets below are written by
  functions of the right shape. Halo Wars allocates 0x5E80 bytes and clears 0x5E00, which is peggle1-nx's size.

What makes it harder:

- **Names.** Only 15 of the 187 match a signature table, and those tables are for other XDKs, so even these 15 are
  leads. The rest must be identified by reading them.
- **Inlined vertex layout.** 50 game functions write the vertex declaration into the device themselves (73 places) and
  set its changed bit at +0x10. The renderer reads this field from the device at a draw, so it should see them. Test this first.
- **Other inlined states.** Some of the same functions also write +0x2904, +0x2934, +0x293C, +0x2948, +0x2978 and +0x297C.
- **Direct GPU commands** outside the library: 0x82397C70 (packet 0x27) and 0x82623488 (packet 0x46). 0x82397460 reads
  the bound shaders, and 0x826885A0 and 0x82688DC0 write runs of words that may be commands. 0x82397C70 turned out to
  set both shaders and is hooked (`SetShaders_hook` in `draw.cpp`). It is game code, so the map, which holds library
  functions only, does not list it.

## Roles read from the code

| Address | Calls | Role | Evidence |
|---|---|---|---|
| 0x8220A098 | 3 | Direct3D_CreateDevice | allocates 0x5E80, clears 0x5E00 |
| 0x82206B90 | 40 | SetPixelShader | only writer of +0x3194 |
| 0x82206F78 | 55 | SetVertexShader | only writer of +0x3198 |
| 0x822002B8 | 29 | SetIndices | only writer of +0x3094 |
| 0x82200690 | 20 | SetDepthStencilSurface | only writer of +0x30A8 |
| 0x82207180 | 2 | SetFVF | builds a declaration in the device from a format code, points +0x2E2C at it; SetVertexDeclaration is only inlined |
| 0x82204160, 0x82204640, 0x82204C00, 0x82204FF0, 0x82205440, 0x82205848 | 69 | draw calls | build DRAW_INDX; 0x82204FF0 and 0x82205848 use the index buffer |
| 0x82200348 | 30 | probably SetRenderTarget | reads the colour and depth targets |
| 0x82200198 | 58 | probably SetStreamSource | writes a vertex fetch entry and the stride |
| 0x82202D70 | 99 | probably SetTexture | six-word fetch entries, texture-sized copies |
| 0x82207AD8 | 26 | probably Resolve | targets, predication and fence, 0xEF8 bytes long |
| 0x82209C28 | 15 | probably Clear | reads the targets, then draws |

## Not done

- **No signature table for XDK 2.0.7776.** Making one needs peggle1-nx's game executable, which we do not have. One can
  be made from Halo Wars once its hooks run.
- **Dropped arguments.** Compare each function's arguments with its hook before the first run
  (`tools/arg_regs_compare.py`).
- Done since: the kit's hooks were moved from Beautiful Katamari's addresses to this game's, and
  `tools/halowars/hook_addresses.py --build app/out/pc` finds none misplaced.

Repeat with `python tools/halowars/hook_report.py --gen app/generated --image out/renut_image.bin --leads out/sig_*.txt`
(the leads come from `tools/xdk_sigmatch.py find`).
