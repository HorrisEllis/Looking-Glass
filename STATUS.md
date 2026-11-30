# Looking Glass — STATUS (2026-11-29)

Axioms: nothing pretends to work. Enterprise-grade code. This file says what is true, in those terms. Every change is logged in `LEDGER.md`.

## Where it is

LG1, software half: **scene data → layout → display items → pixels in a framebuffer → .bmp**, all in Emerge, integer math only.
`lg/core/`: `geom` · `color` · `vars` · `scene` · `raster` · `fb` · `bmp` · `mem` · `render` (the driver: one call, scene in, frame out).
`scenes/rect.eg` is the LG1 scene (one rectangle from data); `scenes/panel.eg` exercises layout, gradient, shadow and a bound width.

## Verified, and how

| Claim | Evidence |
|---|---|
| The integer algorithms (SDF coverage, blend, mix, gradient, shadow smoothstep, flex-like layout, map_range, BMP encoding) give a sensible, deterministic frame | `tools/oracle/lg_oracle.py`, an independent Python restatement, run here; both scenes rendered and looked at; golden BMPs in `tests/golden/` |
| The golden checksums in `tests/core.eg` | produced by that oracle |

## NOT verified — read this first

- **No `.eg` file in this bundle has been run.** No Emerge toolchain was available when this was made. Everything under `lg/core/`
  — the original seven files and the ones added/changed since — is unexecuted. The oracle proves the algorithms, not the Emerge text.
- `tests/core.eg` is written and **not run**. First thing to do: run it with `eg`. Until it passes, treat the core as unproven.
- The oracle does not port `scene.validate`; its messages are covered only by hand-traced cases in `tests/core.eg`.
- Assumptions about Emerge that the first run settles (listed in `tests/core.eg`): `idiv` floors; a module's top-level `let` is readable
  as `module.name`; `len` works on bytes; lists compare by value with `==`; a map literal may be an expression-bodied fn.
- Largest intermediate in the shadow smoothstep is about 5.3e13 (blur 256): needs 64-bit integers in the native target. Interpreter
  and native must give the same frame; that has not been tested (`tests/difftest.sh`-style comparison is the right check).

## What changed in this pass (and why)

1. **`mem.eg` was missing** — `fb.eg` and `bmp.eg` import it, so nothing could load. Added (`mem.filled`, built by doubling).
   If you already have a `mem.eg`, keep yours; the one assumed API is `filled(n, v)`.
2. **Files moved to `lg/core/`**, where their own headers say they live (they were at the zip root).
3. **`scene.eg` accepted things it then ignored or crashed on** — each now refused by name and path:
   - an element with no `id` (validation passed; `flatten` then failed on `{el.id}`);
   - `opacity` on a group (accepted, silently dropped — nothing composites a group yet);
   - values that are only known after an expression is computed (`radius`, border width, shadow dx/dy/blur, x/y/w/h, layout sizes)
     were range-checked only as literals; a negative blur or radius reached the rasterizer. Now checked after evaluation;
   - a `fill` expression that computes to something that is neither a color nor a gradient (crashed unlocated);
   - a scene bigger than the framebuffer's 16,777,216 pixels (valid for the scene, refused later by `fb.init`);
   - direct reads of keys that may be absent (`scene.lg`, `el.type`, `layout.dir`) inside the code that is meant to report them.
4. **A group now becomes a `group` display item** (box + `maps`, no pixels). Before, `maps` on a group was accepted and lost, so
   lg/meta could never have resolved a component. `raster` draws a group as nothing, on purpose; an unknown type still raises.
5. **`render.eg`** — the missing driver. A background with alpha is refused (nothing behind the frame to blend with).
6. `tests/core.eg`, two scenes, golden BMPs, the oracle.

## Not done

- **LG1 is not finished.** Its exit test (PHASEMAP Phase 1: edit the data, restart, the rectangle changes; resize keeps it) needs a
  window. That needs Emerge E2/E3 (native windows, calling Windows) and E4 (the "only kernel32" axiom — your call, ADDENDUM Open 1).
  `fb.to_bgrx()` is already the buffer a 32-bpp DIB wants, so the window step is a blit, not a redesign.
- No clipping: children larger than their box overflow it.
- No group opacity (refused, not faked). No text, no button (Phase 2 — not started: Phase 1's exit test has not passed).
- Scenes are Emerge map literals; there is no file loader (YAML/JSON/`.spec` import) yet.
- SPEC/PHASEMAP/ADDENDUM are unchanged, as the README says they are kept. They still mention Rust/Zig/C++ and `crates/`; the ADDENDUM is what overrides that.

## Plan

`PHASEMAP-EMERGE.md` is the phase map for the Emerge-only build (E0–E6 on the Emerge side, LG0–LG12 + LG-G/LG-I1/LG-B1). Its decision table (D1–D8) lists what is waiting on you.

## Open (yours)

1. E4: widen "only kernel32" for the window (gdi32/user32), or a different route to a window?
2. Scene format on disk: Emerge map literal (now), or the `.spec`/YAML you used for the spec?
3. Group opacity: do you want real group compositing (needs an offscreen layer — Phase 3 territory) or per-rect opacity only?
