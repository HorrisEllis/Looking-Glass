# Looking Glass — Phase Map for Emerge (v0.4, draft, 2026-11-30)

The plan for the framework that replaces Electron, built **with `emerge.exe` and nothing else**: Emerge source (`.eg`) in, one native
Windows `.exe` out, no Chromium, no Rust/Zig/C++ toolchain, no third-party crates.

`PHASEMAP.md` (v0.3) is kept as written. This map supersedes its *toolchain and order* only — as `ADDENDUM-2026-11-15.md` already
decided (all Emerge; Emerge first; the editor and builder; Electron import). **Looking Glass phases keep their v0.3 numbers (LG0–LG12)**
so every existing reference still points at the right thing; phases v0.3 did not have are added with letters.

Axioms: **nothing pretends to work** · **enterprise-grade code**. So every phase below has an exit test that a machine can fail, and a
phase is not "done" until its test has been **run by Emerge** and the result is in `LEDGER.md` as a `RUN` entry. Written is not done.

Legend: **DECIDED** = the owner said it · **PROPOSED** = a suggestion, not confirmed · **OPEN** = unresolved, owner's call.
Sizes are relative effort (S / M / L / XL), not time. Status words: `not started` · `written, unrun` · `running` · `exit test passed`.

---

## 1. Principles (what makes this map different from v0.3)

1. **One toolchain.** The compiler is `emerge.exe` (the thing replacing `node.exe`, per the CIE-EG purpose). Looking Glass is Emerge code and
   is built *by* Emerge *into* an exe. Where Emerge cannot yet do something Looking Glass needs, the gap is an **E-phase**, not a workaround.
2. **Two tracks.** *E-track* = what Emerge must be able to do (lives in the Emerge repo). *LG-track* = Looking Glass itself. An LG phase
   lists the E-phases it needs; nothing starts on a missing prerequisite.
3. **Integer-first, deterministic.** The core is integer math (fixed point, no floats) so the interpreter and the native compiler give
   **the same bits**. A frame is hashable; golden frames are the regression test. GPU output cannot be bit-exact, so the **software
   renderer stays the reference** and the GPU path is checked against it by pixel difference (LG-G).
3a. **Software first, GPU second.** Every visual feature exists in the software renderer before any GPU code.
4. **Refused, never guessed.** Bad input raises with a path (`root/body.radius: …`). Nothing unknown is skipped, nothing unsupported is
   accepted and dropped. (Seen in `scene.eg`; it is the house style, and the audit that found F-1…F-8 in `LEDGER.md` was about exactly this.)
5. **No phase starts until the previous phase on its path has passed its exit test** (v0.3's rule, kept). Parallel lanes are allowed
   only between phases whose dependencies are all satisfied.
6. **Every change is in `LEDGER.md`** with an evidence tag. A claim without evidence is tagged `UNRUN`/`READ`, never `RUN`.

---

## 2. Where things stand today (2026-11-30)

| Area | State | Source |
|---|---|---|
| Spec, v0.3 phase map, addendum | written | `SPEC.md`, `PHASEMAP.md`, `ADDENDUM-2026-11-15.md` |
| LG core: geom, color, vars, scene, raster, fb, bmp, mem, render | **written, unrun** (algorithms cross-checked in Python; the `.eg` text has not been executed) | `lg/core/`, `STATUS.md`, `LEDGER.md` L-005…L-019 |
| Tests and golden frames | written, unrun | `tests/core.eg`, `tests/golden/` |
| Emerge native compiler | **the sources disagree and this must be settled by E0**: the Emerge-road doc says the Linux x86-64 native compiler builds itself; the project notes from 2026-10-28 say native covers ints, strings and int lists (12/12 difftests) with maps, floats, components/gate/ledger, sha256, the parser in `.eg` and the **PE (Windows) target** still to build | `docs/eravos-v2-emerge-looking-glass.md`, project notes |
| Emerge Windows target | not started (E2) | — |
| Window, GPU, text, input, host | not started | — |

---

## 3. Summary

### E-track — what Emerge must be able to do

| # | Phase | Size | Depends on | Delivers |
|---|---|---|---|---|
| E0 | Baseline and toolchain truth | S | — | One recorded answer to "what does `emerge.exe` do today": which subset compiles natively, what runs, what the gates say |
| E1 | Native language coverage (`native_lang`) | L | E0 | Maps, `try`/`else`, string interpolation, closures, `**`, fractional numbers — natively. Closes F5. Every LG core file compiles natively |
| E2 | Native Windows target (`native_windows`) | L | E0 | `pe.eg`: a runnable `.exe` importing kernel32; `hello.exe`; runtime I/O through kernel32; `emerge.exe` rebuilds itself on Windows |
| E3 | Calling Windows | XL | E2 | Imports from several DLLs; Win64 calls with ints, pointers, doubles; raw memory (structs, buffers, UTF-16); callbacks (window procedure); COM vtable calls |
| E4 | The axiom (decision) | S | — | The owner's ruling on "only kernel32 and the OS crypto library" (CIE-EG spec §0): widen it, or name an exception for the UI host |
| E5 | Native threads and synchronization | M | E2 | Create/join threads, events, locks, timers through kernel32 |
| E6 | `eg build` of an application | M | E2 | One command: Emerge sources + embedded resources (scene data, fonts) → one exe |

### LG-track — Looking Glass

| # | Phase | Size | Depends on | Delivers |
|---|---|---|---|---|
| LG0 | Foundations | S | E0 | Folder-per-module layout, test runner convention, ledger discipline, scene-format decision recorded |
| LG1 | Window + one rectangle from data | M | LG0, E1, E3, E4 | Borderless window blitting the software frame; the rectangle comes from a data file read at run time |
| LG2 | Elements, layout, variables, text, input | L | LG1 | Rect/text/button as typed data; bindings; hit testing; text; hot reload |
| LG3 | Layers as a runtime operation | M | LG2 | Dynamic layers, software compositor, toast on a second layer |
| LG4 | Motion and visual effects | L | LG2, LG3 | Fixed-point springs/tweens/timelines, frame clock, effects, blur-behind |
| LG5 | Event bus / interaction contract | M | LG2, LG3 | Typed events, gates, observers, per-layer contracts |
| LG6 | Lifecycle, performance, motion budget | L | LG3, LG4, LG5, E5 | Active/idle/unloaded layers, threads, buffering, culling |
| LG7 | Signal providers + live demo | M | LG2, LG5, E3, E4 | Time, input, system metrics, files feed variables; live system monitor |
| LG8 | Host, app model, preferences, cross-app | M | LG3, LG5, E5 | Many apps in one host; shared theme/prefs; app-to-app messaging |
| LG9 | Scripting, permissions, multi-language | L | LG5, LG8 | Capability permissions; Emerge as the scripting language; foreign layers later |
| LG10 | Snapshot, replay, governor | L | LG6, LG7 | Snapshot/restore, deterministic replay by frame hash, feedback throttling |
| LG11 | Self-hosted UI editor | XL | LG8, LG9 | Editor built from the same elements; deterministic Emerge code generation from UI data |
| LG12 | Packaging and distribution | M | LG8, E6 | Installer, signing, auto-update, other OSes |
| LG-G | GPU backend | L | LG3, E3, E4 | Direct3D 11 path through COM; checked against the software reference |
| LG-I1 | Import an Electron/HTML surface | L | LG2 | DOM + computed styles read into UI data; what cannot be read is listed |
| LG-B1 | Builder: an app from data | M | LG8, E6 | Scene + Emerge logic + manifest → one exe |

### Dependency graph

Checked by script (acyclic; every phase reachable from E0 or E4), 2026-11-30.

```
E0 -> E1
E0 -> E2 -> E3
E2 -> E5
E2 -> E6
E0 -> LG0
LG0 + E1 + E3 + E4 -> LG1 -> LG2 -> LG3
LG2 + LG3 -> LG4
LG2 + LG3 -> LG5
LG3 + LG4 + LG5 + E5 -> LG6
LG2 + LG5 + E3 + E4 -> LG7
LG3 + LG5 + E5 -> LG8
LG5 + LG8 -> LG9
LG6 + LG7 -> LG10
LG8 + LG9 -> LG11
LG8 + E6 -> LG12
LG8 + E6 -> LG-B1
LG3 + E3 + E4 -> LG-G
LG2 -> LG-I1
```

```mermaid
flowchart LR
  E0 --> E1 & E2 & LG0
  E2 --> E3 & E5 & E6
  LG0 & E1 & E3 & E4 --> LG1 --> LG2 --> LG3
  LG2 & LG3 --> LG4 & LG5
  LG3 & LG4 & LG5 & E5 --> LG6
  LG2 & LG5 & E3 & E4 --> LG7
  LG3 & LG5 & E5 --> LG8
  LG5 & LG8 --> LG9
  LG6 & LG7 --> LG10
  LG8 & LG9 --> LG11
  LG8 & E6 --> LG12 & LGB1[LG-B1]
  LG3 & E3 & E4 --> LGG[LG-G]
  LG2 --> LGI1[LG-I1]
```

**Critical path to the Electron-replacement milestone (LG-B1):** E0 → E2 → E3 → LG1 → LG2 → LG3 → LG5 → LG8 → LG-B1.
**Critical path to the editor (LG11):** the same, then LG9 → LG11.
**Lanes that can run in parallel once unblocked:** E1 ‖ E2 (after E0) · E3 ‖ E5 ‖ E6 (after E2) · LG4 ‖ LG5 (after LG3) · LG6 ‖ LG7 ‖ LG8 ‖ LG-G · LG-I1 (any time after LG2).

---

## 4. E-track phases

### E0 — Baseline and toolchain truth (S)
**Depends on:** nothing. **Status:** not started.
**Do:** build `emerge.exe` (the Emerge repo's current state); run its own gates and difftests; record exactly which language features the
native compiler handles and which only the interpreter handles; list the Windows-target items that exist (if any). Settle the disagreement in §2.
**Files:** a dated record in `LEDGER.md`; `docs/emerge-baseline.md`.
**Exit test:** a single table — feature → interpreter ✓/✗, native ✓/✗ — produced by running the toolchain, not by reading its docs; `tests/core.eg` run once under the interpreter and its result recorded (first `RUN` entry, pass or fail).

### E1 — Native language coverage (L)
**Depends on:** E0. **Status:** not started here (the Emerge repo's own plan; F5 open).
**Do:** whatever E0's table shows missing from the subset the LG core uses — at minimum **maps, `try`/`else`/`raise`, string
interpolation, `for`/`while`, list concatenation, `bytes`, module `use`** — then closures, `**`, fractional numbers (F5).
**Files:** `lang/native/codegen.eg`, `rt.eg` (Emerge repo).
**Exit test:** every file in `lg/core/` compiles natively, and `tests/core.eg` run natively gives the **same result as under the interpreter**; both scenes render to byte-identical BMPs from both (`tests/golden/`).

### E2 — Native Windows target (L)
**Depends on:** E0. **Status:** not started.
**Do:** `pe.eg` writes a runnable PE exe importing from one DLL (kernel32); runtime I/O (files, console, memory, exit) through kernel32.
**Exit test:** `hello.exe` runs on a clean Windows machine; `emerge.exe` rebuilds itself on Windows **byte for byte** (gates GATE-NW-001…003 as the Emerge plan names them).

### E3 — Calling Windows (XL)
**Depends on:** E2. **Status:** not started. **Blocked on:** E4 for which DLLs.
**Do, in this order, each with its own test:** (a) imports from several DLLs (`.idata`); (b) Win64 calling convention for ints, pointers, doubles; (c) raw memory: structs, buffers, UTF-16 strings; (d) a C-callable entry so Windows can call back (the window procedure); (e) calls through COM vtables (for Direct3D/DXGI later).
**Files:** `pe.eg` (multi-DLL), `codegen.eg`.
**Exit test:** an Emerge exe opens a user32 window, runs a message loop, receives `WM_PAINT`/`WM_SIZE`/mouse messages through its own window procedure, blits a buffer with gdi32, and closes cleanly — and a second exe creates a D3D11 device through a COM vtable and releases it (reference counts back to zero).

### E4 — The axiom (decision, S)
**Depends on:** nothing. **Status:** OPEN — the owner's call (ADDENDUM, Open 1).
**Question:** CIE-EG §0 says only kernel32 and the OS crypto library are imported. Looking Glass must import user32 (window, input) and gdi32 (blit); later d3d11/dxgi (GPU), iphlpapi/ws2_32 (network metrics), possibly dwrite (text).
**Options:** widen §0; or keep §0 for the *language runtime* and name a **UI-host exception** with an explicit list of allowed DLLs, so the exception is visible and bounded. PROPOSED: the named, bounded exception.
**Exit test:** the ruling is written into `cie-eg.spec` §0 and `LEDGER.md`, with the DLL list.

### E5 — Native threads and synchronization (M)
**Depends on:** E2. **Status:** not started. **Needed by:** LG6, LG8.
**Exit test:** a native exe starts N threads that update a shared counter under a lock and an event, joins them, and the total is exact over 10,000 runs; a timer fires on schedule.

### E6 — `eg build` of an application (M)
**Depends on:** E2. **Status:** not started. **Needed by:** LG12, LG-B1.
**Do:** one command takes an Emerge project plus resources (scenes, fonts, images) and emits one exe with the resources embedded.
**Exit test:** a two-file project with an embedded resource builds to one exe that runs on a clean Windows machine and reads its resource.

---

## 5. LG-track phases

### LG0 — Foundations (S)
**Depends on:** E0. **Status:** largely written (`lg/core/` layout, `tests/`, `LEDGER.md`, `STATUS.md`).
**Do:** fix the folder rule (a folder per module under `lg/`, a file per component, core at the root — the Nexus rule); fix how tests run and how a failure is reported; **settle D2 (scene format on disk)**, because LG1's exit test needs a scene read at run time.
**Exit test:** `tests/core.eg` runs under `emerge.exe` and passes, result recorded as `RUN` in the ledger.

### LG1 — Window + one rectangle from data (M)
The smallest unit. No layers, no bus. **Depends on:** LG0, E1, E3, E4. **Status:** software half written, unrun; window not started.
**Steps:**
1. *Software frame* — `lg/core` renders a scene to a framebuffer (written; needs a `RUN`).
2. *Native parity* — the same frame, byte for byte, from the native build (E1).
3. *Window* — borderless user32 window; own drag and resize hit-testing; DPI scale; `fb.to_bgrx()` blitted with gdi32 (already the layout a 32-bpp DIB wants).
4. *Data at run time* — the rectangle comes from a scene file read when the program starts (needs D2).
**Files:** `lg/core/*` (exists), `lg/host/win.eg` (window, messages), `lg/host/blit.eg`, `scenes/rect.*`.
**Exit test (v0.3's, kept):** editing the scene file and restarting changes the rectangle; resizing the window keeps it sharp and correctly scaled. Plus: the first frame hash equals `tests/golden/rect.bmp`'s.

### LG2 — Elements, layout, variables, text, input (L)
**Depends on:** LG1. **Status:** variables, layout, rect and group exist in `lg/core` (unrun); text, button, input, hot reload not started.
**Do:** element schema (props, states, events, slots); elements rect, text, button; **text** (see D4); hit testing and button states from window messages; hot reload of the scene file; the expression set stays four (`var`, `map_range`, `clamp`, `mix`) until LG9.
**Exit test (v0.3's, kept):** a button writes a variable on click and a text element bound to that variable updates; editing the scene file live updates the window.

### LG3 — Layers as a runtime operation (M)
**Depends on:** LG2.
**Do:** layer model (id, tags as convention only, depth, bounds, lifecycle policy, owner); `layer.add`, `layer.remove`, `element.move`; a **software compositor** blending bounds-sized buffers by depth; start with one layer, remove empty ones.
**Exit test:** a button spawns a toast on a second layer; dismissing removes it; no layer name is hard-coded in the engine (checked by search, recorded).

### LG4 — Motion and visual effects (L)
**Depends on:** LG2, LG3.
**Do:** springs, tweens, easing, timelines, staggers as **data**, in fixed point (deterministic); interruptible; frame clock paced to the display refresh; ambient motion with an intensity setting; effects (SDF shapes, shadow, gradient exist already; add glow, blur-behind as an integer box/gaussian approximation); design tokens.
**Exit test (v0.3's, kept):** a button, a toast and a panel animate smoothly at the display's refresh rate; interrupting never snaps or stalls; ambient motion turns fully off. Plus: a recorded animation replays to identical frame hashes.

### LG5 — Event bus / interaction contract (M)
**Depends on:** LG2, LG3.
**Do:** typed events `{layer}:{noun}:{verb}`; one gate per event type (collision is an error); read-only observers; ring buffer with sequence numbers; each layer declares what it emits and accepts. **PROPOSED:** build this on Emerge's own component/contract/gate/stream (the Warp devkit and CIE-EG), not a second mechanism — the user's stated direction is that Emerge's component/contract/gate mirrors the Nexus bus.
**Exit test:** close, toast and pop-up work through the bus only; an undeclared event is rejected and logged.

### LG6 — Lifecycle, performance, motion budget (L)
**Depends on:** LG3, LG4, LG5, E5.
**Do:** active / idle / unloaded layers with per-layer policy; motion budget; dirty regions; occlusion culling; per-layer threads; double/triple buffering; answer Open Question 1 (threads or processes) **by measurement**.
**Exit test:** with many sparse layers an idle layer uses effectively no CPU; an unloaded layer frees its buffer; a still app idles near zero frames; wake latency measured per policy and recorded.

### LG7 — Signal providers + live demo (M)
**Depends on:** LG2, LG5, E3, E4.
**Do:** a provider is anything that feeds variables, behind one interface: clock, mouse/keyboard, system metrics (CPU, memory via kernel32; network via an iphlpapi call if E4 allows), file watcher. **Live system monitor** with spring-smoothed bars and a toast on a spike.
**Exit test:** the monitor updates from real system data with no service running; removing a provider leaves the scene valid.

### LG8 — Host, app model, preferences, cross-app (M)
**Depends on:** LG3, LG5, E5.
**Do:** apps register with the host over local IPC (named pipes through kernel32), declare their contract, load live; preferences store in the meta layer (theme, fonts, accent, density, per-app overrides) exposed as variables.
**Exit test:** two separate demo apps run in one host; changing the accent once changes both; one app messages another through the bus.

### LG9 — Scripting, permissions, multi-language (L)
**Depends on:** LG5, LG8.
**Do:** capability permissions (what a layer may read/change in others — Open Question 3); **Emerge is the scripting language** (decided direction); foreign-language layers (WASM) are PROPOSED and later, only once the bus contract is clean.
**Exit test:** a layer attempting an action its capability does not allow is denied and logged; a script-driven layer draws a toast through the bus.

### LG10 — Snapshot, replay, governor (L)
**Depends on:** LG6, LG7.
**Do:** snapshot/restore a layer's data tree; deterministic replay (inputs + variable values → identical frame hashes); a local governor fed by frame time, memory and CPU.
**Exit test:** under simulated load idle layers unload and memory drops; an unloaded layer restores exactly; a replayed session reproduces every frame hash.

### LG11 — Self-hosted UI editor (XL)
**Depends on:** LG8, LG9.
**Do:** editor built from the same elements, editing the live scene; **code generated deterministically from the UI data, with no AI in the generation path** (decided): the editor writes Emerge (and, while Electron remains, HTML). LG-E0 (editor earlier?) stays the owner's question; the proposal is to keep it here and let LG-I1 and a read-only inspector come early.
**Exit test (v0.3's, kept):** use the editor to change an element of the editor itself and see it update; generating twice from the same data gives byte-identical Emerge source.

### LG12 — Packaging and distribution (M)
**Depends on:** LG8, E6.
**Do:** single exe, installer, code signing, auto-update; other OSes (Emerge already targets Linux x86-64; a Linux window layer is a separate LG1-equivalent).
**Exit test:** a clean machine installs and runs Looking Glass with no other software.

### LG-G — GPU backend (L)
**Depends on:** LG3, E3, E4.
**Do:** Direct3D 11 + DXGI through COM vtables (E3): swap chain, a textured-quad compositor for layers, SDF rect shader, glow/blur-behind. **The software renderer stays the reference.**
**Exit test:** both scenes drawn by the GPU path and the software path differ by no more than a stated per-pixel tolerance (recorded in the ledger); an idle GPU app draws zero frames.

### LG-I1 — Import an Electron/HTML surface (L)
**Depends on:** LG2. **Open:** one-way or two-way (ADDENDUM Open 3).
**Do:** read a page's DOM and computed styles into UI data (elements, variables, layers); what cannot be read is **listed, not guessed**. PROPOSED route: a small script inside the Electron app dumps the DOM and computed styles to a data file, and Looking Glass reads the file — so nothing in Looking Glass has to be a browser.
**Exit test (ADDENDUM's):** one ERAVOS tool face imported, drawn by Looking Glass beside the original, compared by pixels (difference reported, with the unreadable list).

### LG-B1 — Builder: an app from data (M)
**Depends on:** LG8, E6.
**Do:** an app = a scene file + its Emerge logic + a manifest; `eg build` produces one exe.
**Exit test (ADDENDUM's):** a two-screen app made in the editor builds to one exe and runs on a clean Windows machine. (The editor part needs LG11; before that, the same test with a hand-written scene.)

---

## 6. Decisions that gate phases

| ID | Decision | Gates | Proposal |
|---|---|---|---|
| D1 | E4 — widen "only kernel32" for the UI host | E3, LG1, LG7, LG-G | a named, bounded UI-host DLL list (user32, gdi32, then d3d11/dxgi; others per phase) |
| D2 | Scene format on disk (Emerge map literal today; `.spec`/YAML; a small data format) | LG1 exit test | a small data format with its own parser in Emerge, so the exe needs no embedded interpreter; the same shapes `scene.eg` already validates |
| D3 | Group opacity: real compositing or per-rect only | LG3 | per-rect only until LG3 gives layers an offscreen buffer |
| D4 | Text: bitmap font first, then an Emerge TrueType outline parser and integer rasterizer; or DirectWrite through COM | LG2 | bitmap first, Emerge-native outlines next, DirectWrite only as an optional later backend (it adds a dependency and is not bit-exact) |
| D5 | LG-E0: does the editor come earlier? | LG11 | keep at LG11; LG-I1 and a read-only inspector early |
| D6 | LG-I1: one-way or two-way while both run | LG-I1 | one-way import first |
| D7 | Threads or processes per layer (Open Question 1) | LG6 | decided by measurement in LG6 |
| D8 | Bus: Emerge's gate/stream or a new mechanism | LG5 | Emerge's own |

---

## 7. Risks

- **E3 is the largest unknown.** Win64 calls, callbacks and COM from a compiler that does not yet emit PE are the whole schedule's risk. Mitigation: E3's five sub-steps each have a test, and LG1 needs only (a)–(d).
- **Interpreter/native divergence.** Integer-only core and byte-identical frame hashes are the guard; E1's exit test and LG1 step 2 are where it is caught.
- **Text.** A TrueType parser and rasterizer in Emerge is a project of its own; bitmap font first keeps LG2 honest and unblocked.
- **GPU is not bit-exact.** Handled by keeping software as the reference (LG-G tolerance, recorded).
- **Scope.** Renderer, compositor, bus, host, runtime and editor are each large. The rule above — nothing starts until the previous exit test has *run* and passed — is the mitigation.
- **Unrun code.** As of today no Looking Glass `.eg` file has been executed (`STATUS.md`). LG0's exit test exists to end that first.
