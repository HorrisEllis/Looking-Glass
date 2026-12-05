# Looking Glass

By James Brooks. All rights reserved (`LICENSE`).

A UI renderer, app host, UI editor and app builder — written in Emerge, to replace Electron and build applications from Emerge code.

Read in this order:
1. `SPEC.md` — what it is and why (v0.3, kept as written)
2. `PHASEMAP.md` — the phased build plan with exit tests (kept as written)
3. `ADDENDUM-2026-11-15.md` and `ADDENDUM-2026-11-30.md` — what has been decided since: all Emerge, Emerge first, the editor and builder, Electron import
4. `docs/eravos-v2-emerge-looking-glass.md` — the road from today's Emerge to Looking Glass, and ERAVOS on it
5. `STATUS.md` — what is built, what is verified, what is not
6. `LEDGER.md` — append-only log of every change and decision, each tagged with what is actually known about it
7. `PHASEMAP-EMERGE.md` — the phase map for building all of this with `emerge.exe` (v0.4 draft; supersedes PHASEMAP.md's toolchain and order only)

Where it is: `STATUS.md` (read it before trusting anything). The software half of LG1 is written in `lg/core/` — scene data to pixels to a .bmp —
but **no Emerge code here has been run yet**; `tests/core.eg` is the first thing to run. The window half of LG1 is not started.

Layout: `egx/core/` (the engine, one file per piece) · `egx/host/` (the window, files, the builder) · `egx/components/` (every layer above the scene, each one disposable file; SPEC.md ADDENDUM 2026-12-05) · `egx/hooks/` (the hooks the shell and its components connect by, each a data file; add one to add a hook) · `egx/shell/compose.eg` (composes the components and hooks into `build/components.eg` before the player is built) · `apps/` · `scenes/` · `tests/` (+ `golden/`) · `tools/oracle/` (a Python cross-check, not part of the product).

Build order: `emerge egx/shell/compose.eg -o build/compose`, run `build/compose` from the repository's root, then `emerge apps/play.eg --target windows -o build/egx.exe`.
