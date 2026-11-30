# Looking Glass — LEDGER

Append-only. One entry per change or decision; never edit an old entry, add a new one that supersedes it.
Axioms: **nothing pretends to work** · **enterprise-grade code**.

Evidence tags (what is actually known about the entry):
- `DECIDED` — the owner said it.
- `ORACLE` — checked by an independent Python restatement run in a sandbox (`tools/oracle/lg_oracle.py`). Proves the algorithm, not the Emerge text.
- `READ` — found by reading the code; not executed.
- `UNRUN` — written, never executed. Nothing is `RUN` until `eg` has executed it.
- `RUN` — executed by Emerge, result recorded. (No entry has this tag yet.)

| ID | Date | Entry | Tag |
|---|---|---|---|
| L-001 | 2026-10-13 | Project named Looking Glass; SPEC v0.3 and PHASEMAP v0.3 written (renderer + app host, no markup, layers as runtime op, UI as typed data). Origin per SPEC.md. | DECIDED |
| L-002 | 2026-10-19 | Bundle v0_4 with SPEC, PHASEMAP, EDITOR; request to express the spec as YAML in a `.spec` file with a full DAG. Per project notes; those files are not in this bundle. | DECIDED |
| L-003 | 2026-11-05 | Core is all Emerge; Emerge is built bottom-up to the point it can be coded in (ADDENDUM quotes). | DECIDED |
| L-004 | 2026-11-15 | ADDENDUM: Looking Glass also becomes the UI editor/app builder and the Electron replacement; order E1–E4 then LG1; LG-B1, LG-I1 proposed; three open questions. `docs/eravos-v2-emerge-looking-glass.md` copied in. | DECIDED |
| L-005 | 2026-11-29 | Software-raster core arrived as seven `.eg` files at the zip root: geom, color, vars, scene, raster, fb, bmp (earlier session; author not recorded here). Integer math only, SDF rects, gradient, shadow, layout, bindings, BMP encode. | UNRUN |
| L-006 | 2026-11-29 | Review of L-005 by reading. Findings F-1…F-8 below. | READ |
| L-007 | 2026-11-29 | Added `lg/core/mem.eg`: `fb.eg` and `bmp.eg` import it and it was absent, so nothing could load. API assumed: `filled(n, v)`. | UNRUN |
| L-008 | 2026-11-29 | Moved the seven files into `lg/core/` (their headers already named that path). | — |
| L-009 | 2026-11-29 | `scene.eg`: refuse a missing/empty/non-string `id` (F-1). | UNRUN |
| L-010 | 2026-11-29 | `scene.eg`: refuse `opacity` (and paint keys) on a group instead of silently dropping it (F-2). | UNRUN |
| L-011 | 2026-11-29 | `scene.eg`: range-check computed values after expression evaluation — radius, border width, shadow dx/dy/blur, x/y/w/h, layout sizes (F-3). | UNRUN |
| L-012 | 2026-11-29 | `scene.eg`: a `fill` expression that computes to neither color nor gradient raises located (F-4). | UNRUN |
| L-013 | 2026-11-29 | `scene.eg`: refuse a scene over 16,777,216 pixels at validation, matching `fb.init` (F-5). | UNRUN |
| L-014 | 2026-11-29 | `scene.eg`: guard reads of possibly-absent keys (`lg`, `size`, `type`, layout `dir`) in the error-reporting code (F-6). | UNRUN |
| L-015 | 2026-11-29 | A group now flattens to a `group` display item (box + `maps`); `raster.draw` paints it as nothing on purpose; unknown types still raise (F-7). | UNRUN |
| L-016 | 2026-11-29 | Added `lg/core/render.eg` (check → flatten → clear → paint); background with alpha refused. | UNRUN |
| L-017 | 2026-11-29 | Added `scenes/rect.eg` (the LG1 scene) and `scenes/panel.eg` (layout, gradient, shadow, bound width). | UNRUN |
| L-018 | 2026-11-29 | Added `tools/oracle/lg_oracle.py`; rendered both scenes; layout arithmetic hand-checked (panel: body 56 high, bar 110 wide, meter 30 wide); frames viewed. Golden BMPs in `tests/golden/`. Golden checksums: rect 2156434472, panel 3947671957. | ORACLE |
| L-019 | 2026-11-29 | Added `tests/core.eg` (about 60 check sites, golden values from L-018, validation cases hand-traced). Raises on failure, silent on pass. | UNRUN |
| L-020 | 2026-11-29 | Added `STATUS.md`; README updated (stale "nothing is built yet" removed). | — |
| L-021 | 2026-11-30 | Added this ledger. | — |

## Findings (from L-006)

- F-1 element without `id` passed validation, then crashed `flatten`. → L-009
- F-2 group `opacity` accepted and ignored (pretended to work). → L-010
- F-3 expression results range-checked only as literals; a negative blur/radius reached the rasterizer. → L-011
- F-4 a `fill` expression yielding a non-color crashed unlocated. → L-012
- F-5 scene size limit (16384²) disagreed with the framebuffer limit (16,777,216 px). → L-013
- F-6 validation read keys that might be absent inside the code meant to report them. → L-014
- F-7 `maps` on a group was accepted and lost, so lg/meta could never resolve a component. → L-015
- F-8 `scene.eg` cites `STATUS.md`, which did not exist. → L-020

## Open assumptions about Emerge (settled by the first real run)

`idiv` floors · a module's top-level `let` is readable as `module.name` · `len` works on bytes · lists compare by value · a map literal can be an expression-bodied fn · 64-bit integers in the native target (shadow smoothstep peaks near 5.3e13) · interpreter and native give identical frames.

## Open decisions (owner's)

1. E4 — widen "only kernel32" for a window (gdi32/user32), or another route? (ADDENDUM Open 1)
2. Scene format on disk: Emerge map literal (now) or `.spec`/YAML?
3. Group opacity: real compositing (offscreen layer) or per-rect only?
4. LG-E0 / LG-I1 open questions from the ADDENDUM still stand.

## Next

1. Run `tests/core.eg` with `eg`; record the result as a new entry (first `RUN`), fixing anything it finds.
2. Interpreter-vs-native frame comparison on both scenes.
3. LG1 window (needs E2/E3, and decision 1). Phase 2 does not start until LG1's exit test passes.

## Entries added 2026-11-30 (continued)

| ID | Date | Entry | Tag |
|---|---|---|---|
| L-022 | 2026-11-30 | Added `PHASEMAP-EMERGE.md` (v0.4 draft): the phase map for the Electron replacement built with `emerge.exe` only. E-track E0–E6 (Emerge) + LG-track LG0–LG12 (v0.3 numbers kept) + LG-G, LG-I1, LG-B1; exit tests, dependencies, decision table D1–D8, risks. v0.3 `PHASEMAP.md` untouched. | PROPOSED |
| L-023 | 2026-11-30 | Dependency graph of L-022 checked by script in the sandbox: acyclic, every phase reachable; critical path to LG-B1 is E0→E2→E3→LG1→LG2→LG3→LG5→LG8→LG-B1. | CHECKED |
| L-024 | 2026-11-30 | Recorded in L-022 that two sources disagree on Emerge's native state (doc: Linux native builds itself; notes: ints/strings/int lists only, PE target not built). Made E0 settle it by running the toolchain. | READ |
| L-025 | 2026-11-30 | Found by writing L-022: LG1's v0.3 exit test ("edit the data, restart") needs a scene read at run time, but scenes are currently compiled-in Emerge map literals. Made the scene format (D2) a gate on LG1. | READ |

New evidence tags: `PROPOSED` — a plan or suggestion, not confirmed by the owner · `CHECKED` — verified by a script in the sandbox (not by Emerge).
