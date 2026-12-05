spec:

  # egx.spec: converted from Markdown by emerge/kinds/convert/markdown.eg (AD7): one block per section, in its order, its text verbatim.
  # Edit this file; there is no .md.

  meta:
    name: egx
    format: sections

  sections:
    - id: looking-glass-working-spec-v0-3-draft
      text: |2+
        # Looking Glass — Working Spec (v0.3, draft)

        Name: **Looking Glass**. Status: concept stage, nothing built yet. Build plan: see `PHASEMAP.eg`.
        Origin: design conversation, 2026-10-13. Goal: invent an alternative to Electron
        that is its own thing, not a copy of Tauri/Wails. It is a UI renderer and app host,
        nothing more, and it depends on nothing outside itself.

        Legend used below:
        - **DECIDED** = you said it or agreed to it directly.
        - **PROPOSED** = a suggestion from the conversation that you have not confirmed.
        - **OPEN** = unresolved question.

        ---

    - id: s-1-what-this-is
      text: |2+
        ## 1. What this is

        An app platform, closer to a tiny OS layer for desktop apps than to an Electron
        clone. It is a UI renderer ("HTML, but not HTML") that draws its own pixels on
        the GPU and hosts apps live, with shared styling/preferences across all of them.

    - id: goals-decided
      text: |2+
        ### Goals (DECIDED)
        - Not Chromium-based.
        - Not static: apps are loaded live by a host, not frozen into packages with their own copy of everything.
        - Good, shared styling and preferences (theme, fonts, accent, density) that every app inherits.
        - Cross-app: apps can share state, messaging, and embedding.
        - Borderless, dynamically scaling windows with GPU-accelerated rendering.
        - No markup language. UI is data, not tags in a file.
        - RAM savings are not the main motivation.
        - **Self-contained:** a UI renderer and app host. It needs no external platform or service to run.
        - **Beautiful, animated, alive, dynamic:** motion and visual quality are core, and behavior is driven by events and variables.

    - id: non-goals-for-now
      text: |2+
        ### Non-goals (for now)
        - Matching the web's feature set.
        - Building the editor, scripting runtime, or multi-language support before the first slice works.

        ---

    - id: s-2-core-ideas
      text: |2+
        ## 2. Core ideas

    - id: s-2-1-ui-is-typed-data-decided-direction-p
      text: |2+
        ### 2.1 UI is typed data (DECIDED direction, PROPOSED details)
        There is no markup source of truth. Every element (button, text, rectangle,
        slider, toast, close button) is defined once by a **schema**: props, states,
        events, slots. The UI itself is a tree of schema instances, which is what an
        editor manipulates.

        Properties:
        - Deterministic: same data in, same pixels out.
        - Any element can be placed at any layer or depth.
        - Images and HTML are just more element types (HTML would be an optional embed element, later).
        - Schemas are the "deterministic reusable factors" (buttons etc.).

    - id: s-2-2-layers-are-a-runtime-operation-decid
      text: |2+
        ### 2.2 Layers are a runtime operation (DECIDED)
        - The surface starts as **one layer**. You can add layers dynamically.
        - Adding a layer is an action like any other (an element action).
        - Every layer has a depth coordinate, bounds, and a lifecycle policy.
        - Elements can move between layers by re-parenting in the tree.
        - When a layer empties, it is removed; the system returns to one layer.
        - The engine must not hard-code layer names. "Meta", "interaction", etc. are
          **conventions (tags)**, not special types. The engine only knows depth,
          bounds, and permissions.

        Mental model (DECIDED): a sticker on glass. Each layer is a transparent surface
        with its own owner. Lower layers are plumbing; higher layers are closer to the
        human. The top layer is the meta layer.

        Suggested convention stack, bottom to top (PROPOSED):
        1. Plumbing: OS surface, borderless window, input, GPU context.
        2. Renderer: scene graph, vector shapes, text, scaling.
        3. Runtime: scripting, state, messaging between apps.
        4. App content: the actual elements.
        5. Interaction: input routing, focus, gestures, command palette.
        6. Meta: theming, preferences, cross-app control, inspection.

    - id: s-2-3-isolation-through-an-event-bus-inter
      text: |2+
        ### 2.3 Isolation through an event bus / interaction contract (DECIDED)
        Layers are isolated and talk only through typed messages on an event bus (the
        "interaction contract"). A layer declares what it emits and accepts; anything
        that honors the contract can be stacked on. This is what keeps the UI from
        being hard-coded.

        Interaction primitives reduce to one shape (PROPOSED):
        **element + target + action.**
        - Close button: target = own app, action = close.
        - Toast: spawns an element on a higher layer.
        - Pop-up: spawns an element one layer above the caller.

    - id: s-2-4-rendering-and-performance-decided-di
      text: |2+
        ### 2.4 Rendering and performance (DECIDED direction, PROPOSED mechanics)
        - GPU-accelerated, resolution-independent vector drawing, so scaling is free.
        - Each layer renders into its own GPU texture; a compositor blends them.
        - CPU/GPU "ping-pong" = double or triple buffering: a layer draws into a back
          buffer while the compositor reads the front one, then they swap.
        - Threads per layer (or processes, see Open Questions).
        - Memory control (DECIDED idea: layers dynamically scale and switch off when not needed):
          - Textures are sized to the layer's bounds, not full screen.
          - Transparent (not black) means "nothing here" and costs nothing.
          - Layer lifecycle: **active** (redrawing) / **idle** (keeps texture, thread sleeps, last frame reused) / **unloaded** (texture freed, only the data tree remains).
          - Each layer declares a policy: always-warm, sleep-when-idle, or unload-when-empty.
          - Occlusion culling: skip rendering beneath fully opaque regions.
          - Unloading is cheap because layer state is typed data, not pixels; the texture is a throwaway cache.

    - id: s-2-5-any-language-per-layer-proposed-late
      text: |2+
        ### 2.5 Any language per layer (PROPOSED, later)
        Because layers only see messages, the language behind a layer does not matter.
        Preferred route: WASM modules (sandboxed, cheap to load/unload). Alternative:
        a process per layer. Keep high-frequency rendering in the native core; foreign
        layers send small, infrequent messages. Do not build this until the bus
        contract is clean.

    - id: s-2-6-variables-bindings-and-motion-decide
      text: |2+
        ### 2.6 Variables, bindings, and motion (DECIDED goals, PROPOSED mechanics)
        - **Variables are first-class.** A named, typed value store. Any element prop is a
          literal or a variable reference. Events write variables, animations drive variables,
          signal providers feed variables, and the renderer reads them every frame. "Event and
          variable driven" is the data model, not a feature.
        - **Motion is data.** Springs, tweens, easing, timelines, and staggers are declared on
          elements or variables with no animation code. They are interruptible, so the UI never
          feels stuck mid-transition. A frame clock paces frames to the display's refresh rate.
        - **Alive.** A time variable and ambient motion (slow breathing, noise drift, light that
          follows the cursor), each with an intensity setting that can be turned fully off.
        - **Beauty on the GPU.** Shapes drawn as signed distance fields (crisp at any scale,
          soft shadows, glows), gradients in a perceptual color space, frosted-glass blur of
          whatever sits under a layer (fits the name and layers-as-glass), and a custom-shader
          element. Styling uses shared design tokens (color, radius, spacing, motion curves).
        - **Motion budget.** Continuous motion fights the idle/unload lifecycle (2.4), so a layer
          renders frames only while something animates, ambient motion has an intensity cap, and
          load or power state can turn it down.
        - The overall visual feel (frosted glass, neon/glow, other) is still undecided; see Open
          Question 9.

    - id: s-2-7-signal-providers-proposed
      text: |2+
        ### 2.7 Signal providers (PROPOSED)
        A provider is anything that feeds variables: clock, mouse and keyboard, system metrics,
        file watchers, sockets, HTTP/SSE streams, or a plugin. Providers sit behind one trait, so
        the UI can react to any live source without the core knowing what it is. Example: a
        live system monitor drawn as spring-smoothed bars from CPU, memory, and network
        variables.

        ---

    - id: s-3-prior-art-for-reference
      text: |2+
        ## 3. Prior art (for reference)

        Not dependencies, just what exists so Looking Glass can differ on purpose.

        - **Electron alternatives that still use a webview or Chromium:** Tauri (system webview + Rust),
          Wails (Go), Electrobun (Bun), Neutralino. Looking Glass is not based on a browser engine.
        - **Non-browser UI toolkits:** Flutter, Slint, Lynx, Dioxus Blitz. They draw their own pixels
          but have no shared host, no layered runtime composition, and no cross-app preference layer.
        - **Rendering pieces to learn from:** `wgpu`, Skia, Vello (GPU vector drawing).
        - **Compositor design to learn from:** Wayland, macOS, and Windows DWM (each surface renders
          to its own texture; a compositor blends them).

        The differentiators are the layered runtime (layers added and removed live), UI as typed
        data with variables, motion as data, the shared host with cross-app preferences, and layers
        in any language.

        ---

    - id: s-4-smallest-slice-decided-approach-start
      text: |2+
        ## 4. Smallest slice (DECIDED approach: start with the smallest unit and build up)

        Smallest unit: **one borderless window that draws one rectangle from a data struct.**
        No layers, no bus, nothing else.

        Build order, summarized (full detail in `PHASEMAP.eg`):
        - Phase 0: foundations
        - Phase 1: window + one rectangle from data
        - Phase 2: text and button, plus variables and bindings
        - Phase 3: layers as a runtime operation (spawn a toast)
        - Phase 4: motion and visual effects
        - Phase 5: event bus; phase 6: lifecycle and motion budget
        - Phase 7: signal providers
        - Phase 8: host/app model and shared preferences
        - Phase 9: scripting/WASM; phase 10: snapshot, replay, governor; phase 11: editor; phase 12: packaging

        First real target (PROPOSED): a **live system monitor**.
        CPU, memory, and network bars, spring-smoothed, driven by variables from a system-metrics
        provider, with a toast on a spike. It exercises schema, variables, motion, layers, and
        live data with no external service.

        Executable goal (DECIDED): it must compile into a single application (exe). Rust, Zig, or
        C++ fit best because they produce a single native binary with static linking and no
        runtime to install.

        ---

    - id: s-5-open-questions
      text: |2+
        ## 5. Open questions

        1. **Threads or processes per layer?** Threads are faster with shared memory; processes isolate better but add messaging latency. Assigned to phase 6 (measure).
        2. **What does "PID management" mean here?** Managing processes and threads, a PID controller (feedback loop that tunes resources automatically), or both? Assigned to phases 0 and 10.
        3. **Layer permissions:** what can a layer read or change in the others? Should the meta layer rewrite what is below it live (devtools for everything), or only observe and route? Does an element's power change with its depth, or only its reach? Assigned to phase 9.
        4. **Wake latency policy:** which layers stay warm (e.g. toasts) versus unload when empty? Assigned to phase 6.
        5. ~~Name for the project.~~ Resolved: Looking Glass.
        6. **Does the UI editor come before or after scripting?** Currently placed last (11).
        7. **Feedback loop:** how should layer lifecycle respond to load? A local governor (10) fed by generic signals such as frame time, memory, and CPU.
        8. **Replay format:** Looking Glass's own snapshot/replay format; details at 10.
        9. **What is the visual feel?** Frosted glass (blur, soft light), neon/glow, or something else. Decides 4 priorities. Asked, not yet answered.
        10. **Variable expressions:** how much of an expression language before scripting arrives in 9? Proposed: only map-range, clamp, and mix in 2.

        ---

    - id: s-6-risks
      text: |2+
        ## 6. Risks

        - Scope: renderer, compositor, scripting runtime, and editor are each large. The mitigation is the rule above: add a piece only when the previous one works.
        - Designing in the abstract with no target tends to fold back on itself (self-hosting editor editing itself). Keep a concrete target (the system-map panel) in view.
        - Memory cost of many full-size layers; handled by bounds-sized textures and the lifecycle policy.
        - Beauty vs idle: continuous animation fights the idle/unload lifecycle; handled by the motion budget (2.6).

        ---

    - id: s-7-bundle-contents
      text: |2+
        ## 7. Bundle contents

        `egx.spec` (this file), `PHASEMAP.eg` (phased build plan), and `README.eg`.

        ---

    - id: addendum-2026-12-05-layers-as-disposable
      text: |2+
        ## ADDENDUM 2026-12-05 — layers as disposable components; each element a field; the interaction field and the Nerve as layers

        James Brooks, 2026-12-05, verbatim: "eg files are adaptive so we can use scene as a kind right? eg files are fields." · "this is making emerge
        applications and the ui layer of emerge applications. like i want cos i want the ui to be completely fluid. like each layer is a rendered." ·
        "holy shit that looks bad and its supposed to be in real time. drag and drop. each element is a field. it can adapt to the page." · "yes make it
        fluid. like i want canvas to be an editing surface. like i want the editor dynamic also. this will be agnostic." · "like i want a 3b model being
        able to navigate the ui. like the layers of clearglass. and tv ui." · "its a layer of the ui right? and remember to stay as decomposed as
        possible" · "okay now nexus nerve. these are disposable components for emerge. like i dont want any of these hard coded. like
        emergentgraphics is a shell and the rest are drag and drop, can be removed or added." · "like layers are completely disposable. look at and
        expand the spec as you go".

        This expands §2.1, §2.2 and §2.3. The sections above are kept as written. What is built is said as built, with its evidence in LEDGER.eg;
        the rest is marked.

    - id: s-2-1-expanded-a-ui-file-is-a-field-of-kin
      text: |2+
        ### 2.1, expanded: a UI file is a field of kind scene; each element is a field (DECIDED, his; part built)
        - Every .eg file is a field (Emerge: box = field). A UI file is a field of **kind scene**: Emerge's kind registry
          (`emerge/kinds/scene.eg`, Nexus 0.60.703) hands it to EGX's player. Built (L-059).
        - **Each element is a field that adapts to the page.** A size written in the file is the element's *preferred* size, never fixed. Hard:
          inside its parent, no overlap, no smaller than its smallest usable size. When the page is short, each element gives up what it has above
          its smallest, in proportion. When even the smallest sizes cannot fit, the element that weighs least folds, and the fold is named with its
          cause. Built, first slice (L-062; `tests/fluid.eg`, 10 sizes, 506 checks).
          - Not yet: changing shape (a row becomes a column), and the soft constraints between groups (alignment, signal order).

    - id: s-2-2-expanded-layers-are-disposable-compo
      text: |2+
        ### 2.2, expanded: layers are disposable components on a shell (DECIDED, his; built)
        §2.2 already said the engine must not hard-code layer names. Today that is done like this:
        - **The shell** is the engine and the player: scene → layout → pixels, input, the window. It names no layer above the scene.
        - **Each layer above the scene is a component**: one box file in `egx/components/`, of kind component. It declares its **layer** (depth:
          higher is drawn later), the **hooks** it answers, what it **does**, and its own settings (any other value). Its code is a code box.
          `egx/components/schema.eg` is what every component is checked against. It is data, as Emerge's kind schema is.
        - **Hooks** (the interaction contract between the shell and a layer, §2.3): `over(items, view, conf)`, display items drawn over the scene,
          a layer that takes no clicks; `text(items, view, conf)`, the lines a model reads; `target(items, view, conf, n)`, target n. `view` is
          `{ w, h, px, py, sel, build, overlay }`. A layer reads what is drawn below it and never changes it.
        - **Composed when built:** native Emerge cannot load code while it runs, so `egx/shell/compose.eg` lists the folder and writes
          `build/components.eg`. Each hook there calls every component that declares it, in layer order. Drop a file in, or delete one, then
          compose and build. A file that breaks the schema is skipped and said. With none, the shell runs and the hooks answer nothing. This is
          the pattern of Emerge's kinds (emerge.adaptive.spec AD14, AD9).
        - **Each layer its own surface, composited by depth** (§2.4, his "each layer is a rendered") is not yet built. Today the components' items
          are drawn over the scene in the same framebuffer, in layer order.
        - **Drag and drop:** today a component is added or removed as a file. Dragging one in from the builder (ERAVOS's canvas, "expands when drag
          tools into it using a dag") is phase 11's.

    - id: s-2-3-expanded-the-interaction-field-and-t
      text: |2+
        ### 2.3, expanded: the interaction field and the Nerve, two layers a model reads (built)
        - **The interaction field** (`egx/components/interaction.eg`, layer 30), his name from Clear Glass (`clear-glass/src/page/field.js`).
          Every target is numbered with its centre, size and z, decided as a click is decided. The line is Clear Glass's:
          `#2 button "SEND" (727,536) 69×46 z0 send`. The shell's `--field`, `--press <n>` and `--type "<n> <text>"` let a small model read and drive
          any EGX UI, the builder included, by number. `--overlay` draws the numbers. Built (L-065; `tests/interaction.eg`).
        - **The Nexus Nerve** (`egx/components/nerve.eg`, layer 20), his spec `docs/nexus-nerve.spec` (Nexus): attention at the pointer. Targets
          within `radius` are awake, nearest first; outside is shadow space, dimmed when `shadow` is on. Self-contained: either layer can be
          deleted without the other. Built (`tests/components.eg`).
        - Not yet: the Nerve meeting Nexus's own Nerve (`lib/nerve`, FN2) through Nexus's route; the editor's outline and drag ghost as a
          component; the builder's panel as a scene file (phase 11k), and editors on the canvas (11l).

    - id: later-the-same-day-any-file-an-element-l
      text: |2+
        ### Later the same day: any file an element; layers agents connect to; 3D (his; mapped, not built)
        His words, verbatim: "is it fluid? like ui elements can also be .eg. any file. like image. video. graphic. those layers are also for agents
        to connect with. like virtual inputs. eventually well do 3d objects. like this has enourmous scope."

        - **Is it fluid (the answer given, from LEDGER):** in part. Sizes adapt to the page (shrink to the smallest usable, then fold, named), and a
          drag reflows the page live. Not yet: changing shape (F2b), the soft constraints between groups, motion between one layout and the next
          (§2.6), each layer its own surface (§2.4), and the builder's own panel (still code, 11k).
        - **Any file an element** → Emerge's AD8 ("a node file whose box holds media: an image, an animated image, a video … opened as its media
          kind, it is shown (EmergentGraphics)"), which waits on A_D8 (his, open: ".eg for everything, the kind inside says what it is, or a new
          extension of his"). The coder's reading of "ui elements can also be .eg. any file", his to confirm: A_D8 is answered .eg. An element of a
          scene may be any .eg file, drawn by its kind. The image, video and graphic formats themselves stay his pinned work (ADDENDUM-2026-12-02,
          pin 1). Until then the OS's decoders are the minimal route, as noted there.
        - **Layers agents connect to; virtual inputs** → Clear Glass's interaction field and its `pointer` (click, move, scroll, type by number or
          x, y; `via native` or `via eros`, ErosmancerOS's `/api/input`). EGX has the field and press-by-number for one process at a time
          (`--field`, `--press`). What is missing is a running window's own door: a route on this machine where an agent reads the live field and
          sends virtual input (pointer and keys) into the same event loop a person uses (§2.3, the interaction contract; AXIOMS §5.10).
          Proposed as IF2, a component like the others, so it too can be removed.
        - **3D objects** → recorded as direction. No map yet: it needs the layer surfaces (§2.4) first.

    - id: later-still-2026-12-05-fluid-nothing-les
      text: |2+
        ### Later still, 2026-12-05: fluid, nothing less; open hooks; layers; agents (his; built, first slices)
        His words, verbatim: "fluid. get it fluid nothing less. adding layers to the ui. also the ability to edit it in realtime. remember none of is
        this is close boxes. like we need hooks to connect things. open ended. etc" · "this is also meant to help slms build immensely powerful and
        beautul ui. but also for humans alos."

        - **§2.2, the hooks are open (C5, L-068).** No closed list of hooks. Each hook is data: a file in `egx/hooks/` (or a hook box a component
          carries) with `args`, `combine` (list, text, first, chain) and `order` (up: lowest layer first; down: highest first). The composer writes
          each hook from its file. A component's function takes the hook's args, then its settings last. Add a hook by adding a file; any component
          can answer it. Five today: over, text, target, **input** (a chain from the top layer down: each layer passes an event on, changed or not,
          or takes it) and **events** (virtual input that layers add on a tick).
        - **§2.3, one road for people and agents (C5, IF2; L-068, L-072).** Every event is `{ what, x, y, key, from }`, from a person or an
          agent, and goes down the input hook before the scene sees it. The agent door (`egx/components/agent.eg`, disposable) turns an agent's
          local packets (move, down, up, click, key, type, wheel) into virtual input, tells a model in its text where to connect, and draws where
          the agent points, so a person sees it.
        - **§2.1, elements change shape (F2b, L-069).** Before anything folds, a layout that cannot fit its way at its children's smallest, but can
          the other way, changes shape (a row becomes a column, or back), recorded with why. A written size is preferred, never fixed: a row that
          must become a column asks its parent for the height. `layout.shape = "fixed"` keeps it as written.
        - **§2.6, motion (L-070).** When a layout changes (a drop, the file edited by a person or a model, a reshape, a fold), each item glides from
          where it was drawn to its new place, eased out, interruptible (a new change starts from where things are). `--motion <ms>` (180; 0
          is none). The motion budget is kept: the tick runs at 16 ms only while something glides (Emerge's `surface_rate`, Nexus 0.60.704).
        - **§2.4, each layer its own surface (L-071).** A layer's surface is the pixels it drew, kept with the key of what it drew. While the key
          is the same, it is put back, not drawn again (idle); `unload` frees it. The scene is kept while only the layers over it change. Measuring
          first found the real cost: a ring's empty inside was shaded pixel by pixel. Only its edges are shaded now (same pixels), and the layers over
          the chat went from 152 ms to 27 ms.
        - **Real-time editing** stands on what was built before (the scene file watched four times a second; the builder's live drag), now with
          motion, so an edit by a person or a model is seen as a change, not a jump.
        - Not yet, said plainly: a run in the window on Windows (all of this is checked natively on Linux, and egx.exe compiles); each component's own
          surface with alpha; an answer back to the agent after each act; soft constraints between groups; text that rewraps to give room (the COS
          header still folds at 480 × 320 because its summary is one unwrapped line); any file as an element (A_D8, his to confirm); 3D.

    - id: then-the-pipeline-the-design-faces-parti
      text: |2+
        ### Then: the pipeline, the design, faces, particles, any file adapting (his; mapped and part built)
        His words, verbatim: "it also needs to hook into the pipeline at somepointyes. after you get it fluid the test. then lets test the design.
        also the font dude its not minecraft. like able. like beautiful font. like fantasty font. . also like particles, stuff like this:
        https://rheon.world/projects/raven/ or idearium, or eravos canvas. reactive colors. lots of layers and dynamic canvas components. but this
        will replace that." · "eg can be database files. node files. music files. image. video. they could potentially adapt mid way through a video
        or song. like adaptive and fluid"

        - **The design test (built, L-075).** `scenes/showcase.eg` and `tests/design.eg`, looked at. It found a fault and the fault was fixed:
          an unwrapped line now steps down in size before it is cut.
        - **Faces (built, L-073).** A scene names its face; a face is a .ttf in fonts/. Cinzel, Cinzel Decorative and Cormorant Garamond were added
          (SIL Open Font License).
        - **Particles and reactive colour (built, L-074).** A disposable layer under the elements, alive only while it asks for frames. Two more hooks
          as files: `under` and `frames`. rheon.world could not be reached from here; the first look is Nexus's own home-screen void.
          **It replaces** (his "this will replace that") Nexus's canvas effects in Idearium and the ERAVOS canvas, once EGX runs there. That move is
          not mapped yet: each canvas would become an EGX scene with layers. Lines between near particles (the void has them) wait on a line primitive.
        - **Any file a .eg, adapting mid-stream** → Emerge's A_D8, now answered by him: .eg for everything, the kind inside saying what it is
          (emerge.adaptive.spec, ADDENDUM 2026-12-05 later). AD8 grows: a song or a video is a field whose next part can change while it plays, and a
          database is a kind like the others. For EGX: an element that is a media .eg, drawn by its kind. Not built.
        - **The pipeline, "at some point"** → COS's pipeline canvas (Nexus docs/2026-11-08-pipeline-canvas-phasemap.spec; PC_D10, "the canvas is the
          surface tools are made"). EGX would reach it as any system reaches another: a component that talks to COS's routes, not a link inside the
          shell (AXIOMS §5.9). Mapped as direction, not yet a phase; his "at some point" sets it after fluid and the design.

    - id: then-show-the-fluidity-any-kind-into-any
      text: |2+
        ### Then: show the fluidity; any kind into any other; reactive colour; any platform (his)
        His words, verbatim: "build the chat ui shortcut? font colors, animations, reactions, conditions, spotlight ui. can automate the sums or have
        it change in relation to another. like clicking one button, and suddenly the button suddenly reshapes into something completely else. like a
        suddenly its the back ground or something, moves like a blob" · "adding capabity of, not static replicas but the ability to make anything.
        show me the fluidity, i want to see it transform from one kind to another in a transition" · "this is the reactive color. rebuild it if
        needed. were adding capability and fluid applications. android, windows, apple, any architecture agnostic" · "no do the demo first. .eg can
        also be nodes. database files."

        - **Morphs (built, L-076).** `morph = "<name>"` on elements makes them one thing in two forms; motion carries it between them in
          everything it has, as a blob that springs. Shown in `docs/morph-seal-2026-12-05.gif` (a button becomes the background, and back).
        - **Relations (built, L-076).** `set <name> <value>` from a button; `when` and the scene's variables read it; expressions over it follow.
        - **Reactive colour → ERAVOS Canvas's (his upload, `tools/music/core/sound-css.js`, `canvas/runtime/colour-field.js`, read, not run).**
          Its design: signals (the sound's low end, top, level, hits, hue) move every colour; each colour leans by its own share (a line more than a
          background); modes Off, Static (the light moves, the hue stays), Changing (round the wheel), Custom (colours he picks); an amount; exactly
          back to itself when quiet; a time budget (its own measure: 400 ms a second at full, so it was given one). In EGX it is to be a component
          over a new hook that passes over the scene's colours before they are drawn (a chain, highest layer last), with its signals as values like any
          other. Not built yet: "rebuild it" is the next slice.
        - **Any platform.** Everything above the window is Emerge with no OS in it (the films here are drawn on Linux without a window). Each platform
          needs its surface door in Emerge's runtime (Windows has one; Linux, macOS, Android do not yet), and Android and Apple's ARM machines need
          an ARM backend in Emerge's compiler (x64 only today). Mapped, not built.
        - **.eg as nodes and database files** → recorded with A_D8 (emerge.adaptive.spec, his answer).
        - **"build the chat ui shortcut?"** His shortcut opens build/egx.exe; it shows the new work only once the player is built on his machine.
          The reading (a shortcut that builds, then opens) is his to confirm.


    - id: addendum-2026-12-05-after-nexus-0-60-706
      text: |2+
        ## ADDENDUM 2026-12-05 (after Nexus 0.60.706) — films made by our own, not ffmpeg
        His words, 2026-12-05: "okay that needs to be replaced by our own at some point. like the actual file."
        The seal film was made by tests/morph.eg (EGX's engine, frames as raw pixels) and then joined into a GIF by ffmpeg, an outside tool. That
        step becomes ours: the film is written by Emerge/EGX itself, and the film is a .eg, a media file of Emerge's AD8 (a node file whose box holds
        media, opened as its media; it may adapt while it plays). Pending, "at some point" (his); not built. Where it lands: AD8's media kinds in
        Nexus (emerge.adaptive.spec), with EGX writing the frames and drawing such a file as an element.
    - id: addendum-2026-12-05-one-eg-screen-and-code
      text: |2+
        ## ADDENDUM 2026-12-05 (Nexus 0.60.718) — one .eg: the screen and the code behind it
        His words, 2026-12-05: "think of having the same .eg for everything, could have a ui file showing graphics while being the backend file
        runnning in the same eg… dead simple ui editing."
        A scene file's first box is its scene; after it stand only component boxes, the scene's own code, each answering EGX's hooks as any
        component does. The act hook (egx/hooks/act.eg) is where a scene's code meets its buttons: an action the player does not do itself goes
        to the components, highest layer first, with the values the scene shows, and comes back changed or not. Native Emerge cannot load code
        while it runs, so the code is built in when the player is built: Nexus's scene kind passes the scene to compose and keys the player by
        that code (one player per distinct code; a scene with none shares the plain one). Example: scenes/counter.eg; test: tests/own_code.eg.
        Next on this line: the builder showing and editing the code box beside the screen.
    - id: addendum-2026-12-05-the-drawbridge
      text: |2+
        ## ADDENDUM 2026-12-05 (Nexus 0.60.721) — EGX's way in: its drawbridge, boxes in and out, on CRF-CIE-EG
        His words, 2026-12-05: "no json. emerge.exe that contains both emerges crf-cie-eg and the systems drawbridge version ingrated into one."
        egx.eg (the repository's root) is EGX's service box. The drawbridge layer lists the hooks, one box each with does, needs and answers:
        scenes, check, shot and field. An ask is a box file. CRF-CIE-EG judges it in emerge.exe (the hook declared, its needs carried) and
        writes the verdict to build/drawbridge/egx.ledger, then apps/hooks.eg (bin/egx-hooks.exe) answers with a box on its output.
        Asked from EGX's folder: emerge.exe egx.eg --do hooks · emerge.exe egx.eg --do ask --hook shot --ask <file>. The pipeline, COS and
        Co-pilot reach EGX this way once COS reads <system>.eg (Nexus AD6), which is not built yet.
