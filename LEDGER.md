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

## Entries added 2026-11-30 (first RUN)

Toolchain for these entries: Emerge 1.13.0 from the owner's `_emerge.zip` (interpreter `node lang/eg.js`, Node v22 in the sandbox, as stage 0 only) and the committed native compiler `lang/native/bin/emerge` (Linux x86-64, sha256 `67c179cb7e1c903d6706626bf6024994f07ae88e8e43d515f2343f5e4fe99935`). Linux sandbox; nothing here was run on Windows.

| ID | Date | Entry | Tag |
|---|---|---|---|
| L-026 | 2026-11-30 | First run of `tests/core.eg` under `eg run` and `eg check`: refused at 19:4, `expect` is a reserved word in Emerge, so `fn expect(...)` does not parse. Nothing in `lg/core/` or `scenes/` uses the word. | RUN |
| L-027 | 2026-11-30 | Fix: the test helper renamed `check_eq` (64 call lines). `eg check` is clean on all 11 `.eg` files (the 9 in `lg/core/`, both scenes, `tests/core.eg`). `tests/core.eg` under `eg run`: 93 checks passed, exit 0. No change was needed in `lg/core/` or `scenes/`. | RUN |
| L-028 | 2026-11-30 | The same `tests/core.eg` compiled with `lang/native/bin/emerge` (no Node) and run: 93 checks passed, exit 0, same as the interpreter. The tests that exercise the STATUS.md assumptions pass in both backends: `idiv` floors, a module's top-level `let` is read as `module.name`, lists compare by value, a map literal as an expression-bodied fn. The shadow smoothstep's large intermediates (about 5.3e13) give the same frame natively. | RUN |
| L-029 | 2026-11-30 | Added `tests/render_bmp.eg` (renders both scenes, writes `<outdir>/rect.bmp` and `<outdir>/panel.bmp`) and one line at the end of `tests/core.eg`: `print("checks passed:", passed)`. Frames from the interpreter and from the native binary are byte-identical to each other and to `tests/golden/`: rect.bmp sha256 `171373db0b314118c0fa633a6833da402d6d7cef584a7bd6622f1481604a0aff`, panel.bmp sha256 `4f697f915036849e6243303226316d3b5fc7fac246f142e398bed9278bd16e82`. This closes L-006's "interpreter and native must give the same frame" for these two scenes and checks the Python oracle's goldens against Emerge itself. | RUN |
| L-030 | 2026-11-30 | E0 evidence on the L-024 disagreement, from running the Emerge repo's own tests: `native.test.js` 117 passed, 0 failed; `selfhost.test.js` 16 passed, 0 failed (stage 0, 1 and 2 byte-identical; the compiler rebuilds itself in about 1.2 s); `lang/cie/test/self.test.eg` 3 passed. Natively compiled and run here: maps, lambdas, `try`/`else`, prelude functions (`map`, `sum`), fractional numbers (0.5 + 0.25), compartments with a hard constraint, and `ledger_verify()` (output equal to the interpreter's). The doc was right, the 2026-10-28 notes are out of date. Not checked: `**`. | RUN |
| L-031 | 2026-11-30 | Windows target (E2), by reading: the compiler writes Linux ELF only. `pe.eg` exists and writes `hello.exe` and `window.exe` (imports from KERNEL32, USER32, GDI32), but `emerge.eg` and `codegen.eg` do not reference it, and `rt.eg` uses Linux system calls. Phase CIE12 (`native/pe.eg`, `rt.eg`, `codegen.eg`) is OPEN and depends on CIE11 (retire the interpreter), also OPEN. E2 therefore starts from `pe.eg`, not from nothing. `window.exe` already uses user32 and gdi32, so D1/E4 below is a live question, not a hypothetical. | READ |

New evidence tag in use: `RUN` (L-026 to L-030). The legend's line "No entry has this tag yet" was true when written and is superseded by this section.

## Open (yours), as of 2026-11-30

1. E4 — widen "only kernel32" for a window (gdi32/user32), or another route? Unchanged. Until it is decided, Windows output for `emerge.exe` itself stays on kernel32 only.
2. Scene format on disk, and group opacity: unchanged (the earlier Open list stands).

## Next (supersedes the earlier Next)

1. E2: kernel32 layer in `rt.eg` and PE output through `pe.eg`; milestones in order: `hello` → `tests/core.eg` (must print `checks passed: 93`) → `tests/render_bmp.eg` (must give the two hashes in L-029) → `emerge.exe` compiling itself (stage 1 = stage 2). Each milestone is run by the owner on Windows and the output recorded here as `RUN`.
2. LG1 window (needs E2, E3 and decision 1). Phase 2 does not start until LG1's exit test passes.
3. ~~`STATUS.md` still says no `.eg` file has been run~~ — done, L-032.

## Entries added 2026-11-30 (continued, STATUS refresh)

| ID | Date | Entry | Tag |
|---|---|---|---|
| L-032 | 2026-11-30 | `STATUS.md` rewritten where it contradicted L-026 to L-031: "Verified" now cites the RUN entries, "NOT verified" now says the gap is Windows (nothing run there), not "no `.eg` file has been run". No code changed; no new run was made for this entry (the Emerge repo is not in this bundle). | READ |

## Entries added 2026-11-30 (on the owner's Windows machine)

James, 2026-11-30: "want to get emerge.exe built." · "Yes, CIE12 now" · on the DLLs: "yes this is to replace electron. so yes allow others i guess. though i would rather invent my own than use other dlls, but compatability is important. so yes. This is the framework for making emerge applications." · "it is its own project. just in its wown folder for now."

| ID | Date | Entry | Tag |
|---|---|---|---|
| L-033 | 2026-11-30 | E2 done (Nexus CIE12_windows, commits 3f44cec0f, 4f3008460): `emerge --target windows` writes a PE32+ over KERNEL32 (`rt_win.eg`: rt.eg's system calls answered by `win_sys6`; heap reserved and committed 16 MiB at a time where first touched, by a vectored exception handler; stack committed by the PE header). `emerge.exe` compiles itself: stage 1 (interpreter) = stage 2 = stage 3, sha256 `654acffd7eb1fda0…`. Linux output unchanged byte for byte. | RUN |
| L-034 | 2026-11-30 | LG0 exit test on Windows, no Node: `emerge.exe tests/core.eg --target windows` (1.9 s) → `build/core.exe` prints `checks passed: 93`; `build/render_bmp.exe build` writes rect.bmp `171373db…` and panel.bmp `4f697f91…`, equal to the goldens (L-029). | RUN |
| L-035 | 2026-11-30 | Decision 1 / E4, the owner's: other Windows DLLs are allowed, for compatibility, under the door; his direction kept beside it: he would rather invent his own than use other DLLs. Recorded in Nexus `docs/2026-11-06-cie-eg-build-phasemap.spec` CIE12 `decided_2026_11_30_E4_his`. | READ |
| L-036 | 2026-11-30 | The project's home: its own folder, `D:\Projects\1-Active\Looking-Glass`, beside Emerge and Nexus. Built programs go to `build/` (not committed). | READ |
| L-037 | 2026-11-30 | LG1 window half, his: "yes this is a layered ui system. look at the spec." The plumbing layer (SPEC §2.2 layer 1) in Looking Glass's own words: `lg/host/surface.eg` (open, show, next, width, height), answered by Emerge's surface door (Nexus commit 18aa1cbb1; USER32/GDI32 under it, his E4). `apps/lg1.eg` renders `scenes/rect.eg` at the surface's size and shows it; resize renders again; Escape closes. Run on his machine: `build/lg1.exe` opened a borderless 480×320 window titled "Looking Glass" with the rounded rectangle and its border (`docs/lg1-first-window.png`), 52 MB. `tests/core.eg` still 93/93 under the new compiler. | RUN |
| L-038 | 2026-11-30 | LG1's exit test is NOT yet passed: the scene is compiled in, not read from a file at run time (D2, the format on disk, is the owner's); drag, resize and DPI scale were not exercised by hand; the frame on screen was compared by eye, not by hash. His direction, recorded for the map: "i want looking glass to use primitives and gates for each layer just like emerge does. this will also be a way for small llms to create uis from emerge." | READ |

## Entries added 2026-12-02 (on the owner's Windows machine)

James, 2026-12-02: "like this is to replace the way you make a ui. each element can be a compartment, each layer gated. like this is ours to
make powerful. this is something new. invented. like the editor can edit the ui in realtime. lets get it built"

| ID | Date | Entry | Tag |
|---|---|---|---|
| L-039 | 2026-12-02 | LG0 re-run on Windows with Nexus's emerge.exe: `build/core.exe` → `checks passed: 93`; `render_bmp.exe` → rect.bmp sha256 `171373db…604a0aff`, panel.bmp `4f697f91…6e82`, both identical to the Linux goldens (L-029). | RUN |
| L-040 | 2026-12-02 | D2, the coder's pick within the table's recommendation (his to change): a `.scene` file is a Nexus node file in its JSON form, holding exactly scene.eg's typed data, read by Emerge's own `parse_json`; `lg/host/scenefile.eg` (read_text, parse, load); a scene scene.validate refuses is never shown. `scenes/rect.scene`, `scenes/panel.scene` written by Emerge from the `.eg` scenes. Native test: a valid scene loads; an invalid one is refused with located messages; broken text is refused as unreadable data. | RUN |
| L-041 | 2026-12-02 | The surface's tick: Nexus `rt_win.eg` gives `surface_next()` a fourth event, "tick", four times a second (USER32 SetTimer, WM_TIMER), so a program notices what changed outside it. `emerge.exe` rebuilt with it natively. | RUN |
| L-042 | 2026-12-02 | LG1 live (`apps/lg1.eg`): the scene from a file; on each tick the file is read again and, changed and valid, drawn at once. Run: `build/lg1-live.exe live.scene`, the file's colours changed while it ran → "live.scene changed: drawn"; a half-written file → "not a valid scene, the last good one stays: … unexpected end at byte 19". LG1's exit test (edit the data, the rectangle changes) passes, live, without a restart. | RUN |
| L-043 | 2026-12-02 | **NOT solved, found:** native Emerge frees nothing (`rt.eg`: "Memory is one reserved region … handed out by a bump pointer. Nothing is freed yet."). The live window grew ~0.65 MB/s (609 → 620 MB in 9 s) from re-reading the file every tick; any long-running Looking Glass program needs memory reclaimed in Emerge's native runtime first. Until then: a cheap change check (the file's size and time) instead of reading it every tick, and short sessions. | READ |
| L-044 | 2026-12-02 | EG-M0, regions per gate (his choice: "Regions per gate"). Nexus `rt.eg`: `region_begin()` marks the heap; `region_end(mark, kept)` copies `kept` above the pass (sharing kept, forwarding on lists/maps/fns), drops the heap back to the mark, copies `kept` down, and zeroes what was freed. **Failure, first-priority data:** the first version crashed (exit 139) on the third back-to-back pass keeping a map. Cause: the runtime never zeroes a new allocation because a bump allocator only ever got fresh zeroed pages; a map's empty index *is* that zero. Reused memory broke that rule, so the third map's index was garbage. The fix was to zero the freed span. Native runs: a map kept 3 / 1,000 / 200,000 passes → 3 / 1000 / 200000; `region.eg` (20 junk maps per pass, a clone, a shared list kept twice) 200,000 passes → `[199997,199998,199999] scene ["a","b"] [[9,9],[9,9]]`, sharing kept. | RUN |
| L-045 | 2026-12-02 | `apps/lg1.eg`: each event is one pass; `{scene, text}` handed on. **Second failure, kept:** with a mark taken per pass, the heap still grew ~1.9 KB per event (working set +6.3 MB over 5 min, 300 redraws; the heap mark printed every 40 events rose ~75 KB each time). Cause: the last pass's kept copy sat below the new mark, out of reach. Fix, which is his wording taken literally: the mark belongs to the **gate**, taken once before the loop, so each pass also frees the last pass's kept copy. Run: `build/lg1-r.exe` with the accent changed every second for 3 min: 180 redraws; heap mark `5386170136` on every one of 31 readings; working set 209.1 MB at 0, 45, 90, 135 and 180 s. Before regions: 0.65 MB/s (L-043). **EG-M0's exit test passes.** Rule: module state set inside a pass (fb's pixels, scene.eg's items) must be rebuilt before it is read again, or handed on. | RUN |
| L-046 | 2026-12-02 | The rename (his: "can you rename the project before we get to far?"; prefix his: "egx could work"): `lg/` → `egx/`, scene key `lg` → `egx`, oracle → `egx_oracle.py`. After: core 93/93; rect and panel frames byte-identical to the goldens; lg1 opens on the renamed scene. | RUN |
| L-047 | 2026-12-02 | Mapped, not built (his: "need to be able to build installers … hook into cos as a compartment that can build the uis for compartments"): EGX-M8 installers in Emerge (replacing electron-builder), EGX-M9 EGX as a COS compartment archetype. The extension for applications is open: `.egx` or `.egui` (his). | READ |
| L-048 | 2026-12-02 | cos-ui.exe (code-built) proved COS without Electron: EGX-M1 input, localhost sockets, bitmap typeface; first live Stop crashed on a reset connection, fixed | RUN |
| L-049 | 2026-12-02 | LG2: text, button, list, when, sources in scenes; apps/play.eg plays scenes/cos.scene live; core 93/93, goldens byte-equal | RUN |
| L-050 | 2026-12-02 | LG2b: the copilot chat as scenes/chat.scene, live on :3750, non-blocking send (net_poll); core 93/93, goldens byte-equal; minimised 0x0 crash found and guarded | RUN |
| L-051 | 2026-12-02 | Lag: 450 ms → ~20 ms a frame (in-place BGRX pixels, span-filled rounded boxes, glyph runs); region-mark bug in the player found and fixed; 3-minute send timeout; goldens byte-equal | RUN |
| L-052 | 2026-12-02 | UIs are .eg box files, no JSON (his: "i want it just to be .eg files to open the ul." · "<cie>/json.eg hell no. no json."). Nexus `emerge/kinds/box.eg` reads and writes its own values (a map is refused: a map is a box), carried in `emerge.exe` as `<emerge>/box.eg` (fixed point ab371385). `egx/host/scenefile.eg` reads boxes: each element a box (kind = type, id = id, inner boxes = children), a box of kind map = a field holding a map. `scenes/chat.eg`, `scenes/cos.eg` converted; both load into exactly the scene the JSON held (checked natively); `.scene` files removed (in git history). core 93/93. | RUN |
| L-053 | 2026-12-02 | UI builder v0 (his: "i want the ui builder." · "focus on this. 1. The UI builder."): `egx.exe --build <scene.eg>` shows the scene with a panel made of EGX elements. Click selects (gold outline); its fields listed, maps as `layout.dir`; click a field → the edit line; `name = value` + Enter sets it, `name =` removes it; +text/+rect/+group/+button/+input (sized for the parent's row or column), Parent, Delete. Every change is checked by the scene's own rules before it is written; a refused change is never saved and the status line says why. The same edits from a command: `--select <id> --set "name = value" --add <type> --delete <id>` (the door a copilot uses to change the UI from a conversation). Run on a copy of the chat: Send → "Go", recoloured; a text added in the bar; `label` on a text and `h = yes` refused, named. Not yet tried by hand in the window: the clicks and keys (the frame and the edits are proven headless). | RUN |
| L-054 | 2026-12-02 | Real type (his: "Okay so that is a toy. It needs to look at good as it was." · "The font yes. Use the same as the other?" · his yes to the download): Space Grotesk Regular/Medium/Bold and DM Mono Regular/Medium as .ttf (OFL, fonts/ with their licences; Space Grotesk has no static SemiBold, Medium stands in). `egx/core/ttf.eg` reads TrueType in Emerge (head, hhea, maxp, hmtx, cmap 4, loca, glyf incl. composites) and draws exact-coverage anti-aliased glyphs (accumulated signed area); 95 glyphs at 16 px in 53 ms natively. `text.eg`: `use_font`, width by advances, `wrap_px`, `fit_px`; scene.eg and raster.eg measure through it. The player loads Space Grotesk before its gate (`--pixel` keeps the bitmap font). Chat and COS frames drawn in it. Without a face: core 93/93, rect and panel byte-equal to the goldens. Not yet: weights per element (Medium for headings), DM Mono for code, kerning, hinting, .woff2 read directly. | RUN |
| L-055 | 2026-12-02 | Capitals (his: "okay and no lowercase. not a child"): `upper = true` on a text, button or input sets it in capitals (scene.eg `cased`, measured and drawn the same); COS's Electron screens did this with text-transform: uppercase on labels, headings, buttons and states (55 rules). Set on cos.eg (title, close, summary, Refresh, state, Start, Stop, status), chat.eg (Send, answered-by, model line) and every builder button; names, messages and typed text keep their case. text.eg: `var m` (eg.js refused a let changed through). core 93/93; both scenes pass the scene rules in egx.exe. | RUN |
| L-056 | 2026-12-03 | 11b drag (his: "the elements should be draggable and the entire builder should be user friendly" · "Yes, start 11b"): in build mode, press on an element and drag. Its bottom-right corner (12 px) resizes it (w, h; across a stretched layout the parent's side is left to it); anywhere else moves it: dropped over a container it goes inside, before the child the pointer is ahead of along that container's direction; elsewhere it reorders in its own parent. A ghost outline (0x7FD4FF) shows where it goes; a press without a 4 px drag is a click (selects only). Every drop goes through the same path as a typed change: the scene's rules check it, a refusal is said and not saved. builder.eg: `move_to`, `resize`, `dir_of`, `children_of`, `within`, `is_container`. Checked natively on a copy of chat.eg: send moved before draft and resized to 140 (h left to the stretched row), both parse; the root and a container into itself refused, named. Not yet tried by hand in the window. | RUN |
| L-057 | 2026-12-04 | Mapped, not built (ADDENDUM-2026-12-04.md): scenes renamed fields (his), the elements' edges as the field's constraints (his), the editor opens every kind (his), the Field from ERAVOS as the reference — not a fork; "field" in Emerge: WARP 2's field and a UI field are one thing, a box's `fields` the one clash (values proposed, his call); phases F0–F5. | MAPPED |

## Entries added 2026-12-05

James, 2026-12-05: "okay lets continue looking glass. enterprise grade code. looks axioms in docs." · "eg files are adaptive so we can use scene as a kind right? eg files are fields." · "continue"

| ID | Date | Entry | Tag |
|---|---|---|---|
| L-058 | 2026-12-05 | Baseline in a Linux sandbox, with the compiler rebuilt from Nexus's current source (the committed Linux `bin/emerge` lacks `pixels`; rebuilt, it reproduces itself, stage 2 = stage 3 `6e208761…`): `tests/core.eg` → `checks passed: 93`; `render_bmp` → rect.bmp `171373db…604a0aff`, panel.bmp `4f697f91…6e82`, byte-equal to the goldens. `apps/play.eg` and `apps/lg1.eg` compile only with `--target windows` (the surface door), as recorded. | RUN |
| L-059 | 2026-12-05 | F1 measured against his newer word (§8.8): not a rename. Every .eg file is a field, and a scene is a field of kind scene (ADDENDUM-2026-12-05.md). Built in Nexus 0.60.703 as AD3's scene part: `emerge/kinds/scene.eg` hands a scene file to `build/egx.exe` and passes through `--build` etc.; a nested scene is refused, named; no player is refused, naming the path. test-emerge-adaptive 17/17 on Linux (ADI-S1..S4). His `scenes/chat.eg` opens through the kinds opener as node. Not run on Windows: the ADN-S cases and a real egx.exe opened by the kind. | RUN |
| L-060 | 2026-12-05 | 11e, friendly fields (his: "this is making emerge applications and the ui layer of emerge applications. like i want cos i want the ui to be completely fluid. like each layer is a rendered." · "need to get the ui builder built"). `egx/host/editors.eg`: each value edited by its kind (switch, steppers, choice, colour picker with the scene's own palette and R/G/B, else name = value); scene.eg's choices are now data (`DIRS`, `FROMS`, beside `ALIGNS`) and its rules use them. `builder.edit` applies an editor's line through `apply`; the player's `build-pick` opens a colour's picker (per element), and `--do "<action>"` gives the same edits from a command. `tests/builder.eg` (new): 33/33 natively on Linux; `build/builder-send.bmp` drawn and looked at (switch, steppers, swatches, open picker). core 93/93; rect and panel byte-equal to the goldens; `apps/play.eg` compiles for Windows (662,016 bytes). Not tried by hand in the window. | RUN |
| L-061 | 2026-12-05 | **Two bugs found by the new test, both fixed, both older than 11e:** (1) Emerge maps are shared by reference, so `var c = b; c.boxes = …` in builder.eg changed the original. A change the scene's rules refused was already in the builder's tree in memory, and the next saved change would have written it. Fixed at the root: `own(b)` copies a box before any change (8 places). E-04 checks that a refusal leaves the tree as it was. (2) Native Emerge refuses to compare an int with a num: `int(w[1])` against `0` or `len(..)`. The 11a field click (`line_at`) raised on it in the window. Now `num(..)`. | RUN |
| L-062 | 2026-12-05 | F2, first slice (his: "holy shit that looks bad and its supposed to be in real time. drag and drop. each element is a field. it can adapt to the page."): `egx/core/scene.eg`. A set size is now the element's preferred size. When the page is short, each element gives up what it has above its smallest usable size (its words, its label, its children's smallest; a spacer 0), in proportion; a grower keeps its smallest. When the smallest sizes cannot all fit, the least-weighted element folds (grow, none = 0; among equals the last in order; a spacer only when nothing else is left). The fold is recorded with its cause in `sc.folded()`. Cross sizes are held inside the parent. `tests/fluid.eg` (new): chat and cos at 10 sizes, 160 x 120 to 3840 x 2160: every element inside its parent, no siblings overlap. 506 checks, 0 failed. Before F2 the same sweep found `bar-right` outside `bar` at 160 x 120. At their own sizes both frames are unchanged (checksums 1865944183 and 1714020677, before and after). core 93/93; goldens byte-equal; builder 33/33. Not yet: the window does not say what folded (it is in `sc.folded()`); the soft order and alignment between groups (ADDENDUM-2026-12-04 decision 2) are not solved yet. | RUN |
| L-063 | 2026-12-05 | Drag in real time (`apps/play.eg` `live`): while a drag is held, every move draws the page as the drop would leave it. The element is in its new place and every other one adapts around it, judged by the scene's rules. The status line says "drop here: …" or why it is refused. Nothing is saved until release. `egx.exe` compiles for Windows (678,912 bytes). Not tried by hand: the window exists only on Windows. | READ |
| L-064 | 2026-12-05 | The builder's panel, drawn in Space Grotesk by tests/builder.eg (`build/builder-send.bmp`) and looked at: it looks bad, his word, and the frame agrees. The text is too small (size 1), the labels sit centred in long bars, the controls are spread over a form, and the selected element is not marked in the test frame. The panel is code (`builder.panel`), so it cannot adapt and cannot be changed in the builder itself. | READ |
| L-065 | 2026-12-05 | IF1, the interaction field (his: "i want a 3b model being able to navigate the ui. like the layers of clearglass." · "easy to edit without losing the leverage. like not manually typing it all in."). Mapped to Clear Glass's interaction field (`clear-glass/src/page/field.js`, his name) and built for EGX's own frames: `egx/host/interaction.eg`. Every target is numbered, with its centre, size and z decided as a click is decided (0 on top, n covered, -1 off the frame). The line is Clear Glass's (`#2 button "SEND" (727,536) 69×46 z0`) followed by the id. A target with no words is named by its id. The texts on screen are listed after. `egx.exe --field`, `--press <n>` and `--type "<n> <text>"`, in play or build mode. `tests/interaction.eg` 13/13 natively; core 93/93, builder 33/33; egx.exe compiles for Windows. The builder's map read once: 30 targets, each stepper and swatch named by its id. Not run on Windows. | RUN |
| L-066 | 2026-12-05 | The shell and its disposable components (his: "these are disposable components for emerge. like i dont want any of these hard coded. like emergentgraphics is a shell and the rest are drag and drop, can be removed or added." · "like layers are completely disposable."). Mapped to Emerge's kinds (AD14, AD9) and to SPEC §2.2, which already said no layer name is hard-coded. Built: `egx/components/schema.eg`; `egx/shell/compose.eg` composes the folder into `build/components.eg`, one module with hooks over, text and target, called in layer order; `egx/core/items.eg` gives the item shapes a layer draws. The interaction field moved into `egx/components/interaction.eg` (`egx/host/interaction.eg` removed), with a numbered overlay drawn on `--overlay`. `apps/play.eg` names no component: `--field`, `--press`, `--type` and the drawing go through the composed hooks; the pointer is handed to the layers (`--pointer x,y` without a window). `tests/components.eg` 22/22: all composed in layer order; one deleted, nothing names it; a file with no does is skipped and said; a file naming another component is skipped; none at all still gives every hook; no schema is refused. core 93/93, builder 33/33, interaction 13/13, fluid 506/0; goldens byte-equal; egx.exe compiles for Windows. | RUN |
| L-067 | 2026-12-05 | The Nexus Nerve as a component (his: "okay now nexus nerve"): `egx/components/nerve.eg`, from his `docs/nexus-nerve.spec` (attention at the pointer; awake within radius; shadow space outside). Its text says where attention is and what is awake, nearest first. Its layer rings each awake target (the nearest strongest) and dims the shadow space when `shadow = true`. Checked in `tests/components.eg`: pointer on Send gives "awake send 0px" then "awake draft 42px" (the draft's edge is 42 px away; the coder's first expectation, that it was out of reach, was wrong and is recorded). `build/components-chat.bmp` looked at: the nerve's rings and the field's #1 and #2 tags on the chat's bar. SPEC.md ADDENDUM 2026-12-05 expands §2.1, §2.2 and §2.3 (his: "look at and expand the spec as you go"). | RUN |

