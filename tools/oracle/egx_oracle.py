#!/usr/bin/env python3
"""
EmergentGraphics (formerly Looking Glass) cross-check oracle — NOT part of the product, NOT the implementation.

The product is Emerge (egx/core/*.eg). This file is an independent re-statement of the same integer math in Python, so the
golden values in tests/ come from a second implementation instead of from the code under test. It exists because no Emerge
toolchain was available when the golden values were made; once `eg` runs tests/core.eg, that run is the real evidence, and this
file is only the thing it is compared with.

Scope: geom, color, vars.eval, scene layout+flatten, raster, fb, bmp. Not ported: scene.validate (its messages are checked by
hand-traced cases in tests/core.eg). Python's // floors, like the idiv the Emerge sources assume; tests/core.eg checks that.
"""
import hashlib, math, sys

# ── color ────────────────────────────────────────────────────────────────────
def pack(r, g, b): return (r << 16) | (g << 8) | b
def red(c): return (c >> 16) & 255
def green(c): return (c >> 8) & 255
def blue(c): return c & 255
def blend_ch(d, s, a): return (d * (255 - a) + s * a + 127) // 255
def blend(dst, src, a):
    if a <= 0: return dst
    if a >= 255: return src
    return pack(blend_ch(red(dst), red(src), a), blend_ch(green(dst), green(src), a), blend_ch(blue(dst), blue(src), a))
def mix_ch(a, b, t, of): return (a * (of - t) + b * t + of // 2) // of
def mix(c0, c1, t, of):
    if of < 1: raise ValueError("color.mix: 'of' must be at least 1")
    u = max(0, min(t, of))
    return pack(mix_ch(red(c0), red(c1), u, of), mix_ch(green(c0), green(c1), u, of), mix_ch(blue(c0), blue(c1), u, of))
def parse(v, path):
    if not isinstance(v, list) or len(v) not in (3, 4): raise ValueError(f"{path}: bad color {v!r}")
    for i, n in enumerate(v):
        if not isinstance(n, int) or n < 0 or n > 255: raise ValueError(f"{path}[{i}]: bad channel {n!r}")
    return {"c": pack(v[0], v[1], v[2]), "a": v[3] if len(v) == 4 else 255}

# ── geom ─────────────────────────────────────────────────────────────────────
def clamp(v, lo, hi): return max(lo, min(v, hi))
def sd_round_box(px, py, cx, cy, hx, hy, r):
    qx = abs(px - cx) - (hx - r)
    qy = abs(py - cy) - (hy - r)
    ox, oy = max(qx, 0), max(qy, 0)
    if ox > 0 and oy > 0: outside = math.isqrt(ox * ox + oy * oy)
    elif ox > 0: outside = ox
    else: outside = oy
    return outside + min(max(qx, qy), 0) - r

# ── framebuffer ──────────────────────────────────────────────────────────────
class FB:
    def __init__(self, w, h, bg):
        if w < 1 or h < 1 or w * h > 16777216: raise ValueError("fb.init: bad size")
        self.w, self.h, self.px = w, h, [bg] * (w * h)
    def get(self, x, y):
        if x < 0 or y < 0 or x >= self.w or y >= self.h: raise IndexError("fb.get outside")
        return self.px[y * self.w + x]
    def put(self, x, y, c):
        if x < 0 or y < 0 or x >= self.w or y >= self.h: raise IndexError("fb.put outside")
        self.px[y * self.w + x] = c
    def bmp(self):
        wd, ht = self.w, self.h
        row = ((wd * 3 + 3) // 4) * 4
        size = 54 + row * ht
        le16 = lambda n: [n & 255, (n >> 8) & 255]
        le32 = lambda n: [n & 255, (n >> 8) & 255, (n >> 16) & 255, (n >> 24) & 255]
        head = [0x42, 0x4D] + le32(size) + le32(0) + le32(54) + le32(40) + le32(wd) + le32(ht) + le16(1) + le16(24) + le32(0) + le32(row * ht) + le32(2835) + le32(2835) + le32(0) + le32(0)
        out = bytearray(size)
        out[:len(head)] = bytes(head)
        for y in range(ht):
            at = 54 + (ht - 1 - y) * row
            for x in range(wd):
                c = self.get(x, y)
                out[at + x * 3], out[at + x * 3 + 1], out[at + x * 3 + 2] = c & 255, (c >> 8) & 255, (c >> 16) & 255
        return bytes(out)
    def checksum(self):
        """Adler-32 style over r,g,b bytes of every pixel, row by row — the same fold tests/core.eg computes."""
        a, b = 1, 0
        for c in self.px:
            for v in (red(c), green(c), blue(c)):
                a = (a + v) % 65521
                b = (b + a) % 65521
        return b * 65536 + a

# ── raster ───────────────────────────────────────────────────────────────────
def scale(a, b): return (a * b + 127) // 255
def cover(d): return (clamp(8 - d, 0, 16) * 255 + 8) // 16
def corner16(it): return min(it["radius"] * 16, min(it["w"], it["h"]) * 8)
def fill_at(it, x, y):
    f = it["fill"]
    if f["kind"] == "solid": return f["c"], f["a"]
    if f["dir"] == "v": t, of = (y - it["y"]) * 2 + 1, it["h"] * 2
    else: t, of = (x - it["x"]) * 2 + 1, it["w"] * 2
    return mix(f["c0"], f["c1"], t, of), mix_ch(f["a0"], f["a1"], max(0, min(t, of)), of)

def draw_shadow(fb, it):
    s = it["shadow"]
    pad = s["blur"] + 1
    x0 = max(min(it["x"], it["x"] + s["dx"]) - pad, 0)
    x1 = min(max(it["x"] + it["w"], it["x"] + it["w"] + s["dx"]) + pad, fb.w)
    y0 = max(min(it["y"], it["y"] + s["dy"]) - pad, 0)
    y1 = min(max(it["y"] + it["h"], it["y"] + it["h"] + s["dy"]) + pad, fb.h)
    r16 = corner16(it); hx, hy = it["w"] * 8, it["h"] * 8
    cx, cy = (2 * it["x"] + it["w"]) * 8, (2 * it["y"] + it["h"]) * 8
    b16 = s["blur"] * 16
    for y in range(y0, y1):
        for x in range(x0, x1):
            ds = sd_round_box(x * 16 + 8, y * 16 + 8, cx + s["dx"] * 16, cy + s["dy"] * 16, hx, hy, r16)
            if b16 == 0: a = cover(ds)
            else:
                t = clamp(b16 // 2 - ds, 0, b16)
                b3 = b16 ** 3
                a = (t * t * (3 * b16 - 2 * t) * 255 + b3 // 2) // b3
            if a > 0:
                own = cover(sd_round_box(x * 16 + 8, y * 16 + 8, cx, cy, hx, hy, r16))
                k = scale(scale(scale(a, 255 - own), s["a"]), it["opacity"])
                if k > 0: fb.put(x, y, blend(fb.get(x, y), s["c"], k))

def draw_rect(fb, it):
    if it["shadow"] is not None: draw_shadow(fb, it)
    if it["fill"] is None and it["border"] is None: return
    r16 = corner16(it); hx, hy = it["w"] * 8, it["h"] * 8
    cx, cy = (2 * it["x"] + it["w"]) * 8, (2 * it["y"] + it["h"]) * 8
    bw16 = it["border"]["width"] * 16 if it["border"] is not None else 0
    for y in range(max(it["y"] - 1, 0), min(it["y"] + it["h"] + 1, fb.h)):
        for x in range(max(it["x"] - 1, 0), min(it["x"] + it["w"] + 1, fb.w)):
            d = sd_round_box(x * 16 + 8, y * 16 + 8, cx, cy, hx, hy, r16)
            if d < 8:
                a_out = cover(d)
                a_in = cover(d + bw16) if bw16 > 0 else a_out
                c = fb.get(x, y)
                if it["fill"] is not None:
                    fc, fa = fill_at(it, x, y)
                    k = scale(scale(a_in, fa), it["opacity"])
                    if k > 0: c = blend(c, fc, k)
                if bw16 > 0:
                    k = scale(scale(max(a_out - a_in, 0), it["border"]["a"]), it["opacity"])
                    if k > 0: c = blend(c, it["border"]["c"], k)
                fb.put(x, y, c)

def draw(fb, it):
    if it["type"] == "rect": return draw_rect(fb, it)
    if it["type"] == "group": return
    raise ValueError(f"raster: no painter for item type {it['type']}")

# ── vars + scene flatten ─────────────────────────────────────────────────────
EXPRS = ("var", "map_range", "clamp", "mix")
def is_expr(v): return isinstance(v, dict) and len(v) == 1 and next(iter(v)) in EXPRS
def whole(v, path):
    if not isinstance(v, int) or isinstance(v, bool): raise ValueError(f"{path}: expected a whole number, got {v!r}")
    return v
def ev(v, vars_, path):
    if isinstance(v, list): return [ev(e, vars_, f"{path}[{i}]") for i, e in enumerate(v)]
    if not is_expr(v): return v
    k = next(iter(v)); a = v[k]
    if k == "var":
        if a not in vars_: raise ValueError(f'{path}: unknown variable "{a}"')
        return vars_[a]
    if k == "map_range":
        x = whole(ev(a["v"], vars_, path), path); f = ev(a["from"], vars_, path); t = ev(a["to"], vars_, path)
        if f[0] == f[1]: raise ValueError(f"{path}.map_range: empty range")
        return t[0] + ((x - f[0]) * (t[1] - t[0])) // (f[1] - f[0])
    if k == "clamp":
        x, lo, hi = (whole(ev(a[n], vars_, path), path) for n in ("v", "lo", "hi"))
        if lo > hi: raise ValueError(f"{path}.clamp: lo above hi")
        return max(lo, min(x, hi))
    t = whole(ev(a["t"], vars_, path), path); of = whole(ev(a["of"], vars_, path), path)
    if of < 1: raise ValueError(f"{path}.mix: of must be at least 1")
    u = max(0, min(t, of)); x = ev(a["a"], vars_, path); y = ev(a["b"], vars_, path)
    if isinstance(x, list) and isinstance(y, list):
        return [mix_ch(whole(x[i], path), whole(y[i], path), u, of) for i in range(len(x))]
    return mix_ch(whole(x, path), whole(y, path), u, of)
def num_of(v, vars_, path): return whole(ev(v, vars_, path), path)
def ranged(v, lo, hi, path):
    if v < lo or v > hi: raise ValueError(f"{path}: {v} is outside {lo}..{hi}")
    return v

def make_item(el, x, y, w, h, vars_, path):
    radius = ranged(num_of(el["radius"], vars_, path), 0, 65536, path) if "radius" in el else 0
    opacity = ranged(num_of(el["opacity"], vars_, path), 0, 255, path) if "opacity" in el else 255
    fill = None
    if "fill" in el:
        f = ev(el["fill"], vars_, path)
        if isinstance(f, list):
            p = parse(f, path); fill = {"kind": "solid", "c": p["c"], "a": p["a"]}
        elif isinstance(f, dict) and "gradient" in f:
            g = f["gradient"]
            p0 = parse(ev(g["from"], vars_, path), path); p1 = parse(ev(g["to"], vars_, path), path)
            fill = {"kind": "gradient", "c0": p0["c"], "c1": p1["c"], "a0": p0["a"], "a1": p1["a"], "dir": g.get("dir", "v")}
        else: raise ValueError(f"{path}.fill: neither a color nor a gradient")
    border = None
    if "border" in el:
        p = parse(ev(el["border"]["color"], vars_, path), path)
        border = {"width": ranged(num_of(el["border"]["width"], vars_, path), 0, 256, path), "c": p["c"], "a": p["a"]}
    shadow = None
    if "shadow" in el:
        s = el["shadow"]; p = parse(ev(s["color"], vars_, path), path)
        shadow = {"dx": ranged(num_of(s["dx"], vars_, path), -1024, 1024, path), "dy": ranged(num_of(s["dy"], vars_, path), -1024, 1024, path),
                  "blur": ranged(num_of(s["blur"], vars_, path), 0, 256, path), "c": p["c"], "a": p["a"]}
    return {"type": "rect", "id": el["id"], "x": x, "y": y, "w": w, "h": h, "radius": radius, "opacity": opacity,
            "fill": fill, "border": border, "shadow": shadow, "maps": el.get("maps")}

def lay_children(items, el, x, y, w, h, vars_, path):
    lay = el["layout"]; col_dir = lay["dir"] == "col"
    spacing = num_of(lay["gap"], vars_, path) if "gap" in lay else 0
    pad = num_of(lay["pad"], vars_, path) if "pad" in lay else 0
    align = lay.get("align", "start")
    kids = el["children"]; n = len(kids)
    ix, iy = x + pad, y + pad
    iw, ih = max(w - 2 * pad, 0), max(h - 2 * pad, 0)
    inner_main, inner_cross, mk, ck = (ih, iw, "h", "w") if col_dir else (iw, ih, "w", "h")
    main, weight, fixed, total_w, last_grow = [], [], 0, 0, -1
    for i, k in enumerate(kids):
        if "grow" in k:
            g = num_of(k["grow"], vars_, path)
            main.append(None); weight.append(g); total_w += g; last_grow = i
        else:
            m = ranged(num_of(k[mk], vars_, path), 0, 65536, path)
            main.append(m); weight.append(0); fixed += m
    free = max(inner_main - fixed - spacing * max(n - 1, 0), 0)
    given = 0
    for i in range(n):
        if main[i] is None:
            share = (free * weight[i]) // total_w
            if i == last_grow: share = free - given
            main[i] = share; given += share
    cursor = 0
    for i, k in enumerate(kids):
        cs = inner_cross if align == "stretch" else ranged(num_of(k[ck], vars_, path), 0, 65536, path)
        off = (inner_cross - cs) // 2 if align == "center" else (inner_cross - cs if align == "end" else 0)
        if col_dir: place(items, k, ix + off, iy + cursor, cs, main[i], vars_, path)
        else: place(items, k, ix + cursor, iy + off, main[i], cs, vars_, path)
        cursor += main[i] + spacing

def place(items, el, x, y, w, h, vars_, path):
    if el["type"] == "rect": items.append(make_item(el, x, y, w, h, vars_, path))
    else: items.append({"type": "group", "id": el["id"], "x": x, "y": y, "w": w, "h": h, "maps": el.get("maps")})
    if "children" in el:
        if "layout" in el: lay_children(items, el, x, y, w, h, vars_, path)
        else:
            for k in el["children"]:
                kx, ky = num_of(k["x"], vars_, path), num_of(k["y"], vars_, path)
                place(items, k, x + kx, y + ky, num_of(k["w"], vars_, path), num_of(k["h"], vars_, path), vars_, path)

def render(scene, overrides=None):
    vars_ = dict(scene.get("vars", {}))
    for k, v in (overrides or {}).items():
        if k not in vars_: raise ValueError(f'override "{k}": the scene declares no such variable')
        vars_[k] = v
    items = []
    r = scene["root"]
    place(items, r, num_of(r["x"], vars_, "") if "x" in r else 0, num_of(r["y"], vars_, "") if "y" in r else 0,
          num_of(r["w"], vars_, "") if "w" in r else scene["size"]["w"], num_of(r["h"], vars_, "") if "h" in r else scene["size"]["h"], vars_, "/root")
    bg = parse(ev(scene["background"], vars_, "scene.background"), "scene.background")
    if bg["a"] != 255: raise ValueError("scene.background: alpha")
    fb = FB(scene["size"]["w"], scene["size"]["h"], bg["c"])
    for it in items: draw(fb, it)
    return fb, items

# ── the two scenes in scenes/*.eg, restated as dicts ─────────────────────────
RECT = {"egx": 1, "size": {"w": 64, "h": 48}, "background": [16, 20, 28], "vars": {"accent": [64, 160, 255]},
        "root": {"id": "root", "type": "group", "children": [
            {"id": "box", "type": "rect", "x": 8, "y": 8, "w": 48, "h": 32, "radius": 8, "fill": {"var": "accent"},
             "border": {"width": 2, "color": [255, 255, 255]}}]}}
PANEL = {"egx": 1, "size": {"w": 160, "h": 120}, "background": [10, 12, 18], "vars": {"accent": [64, 160, 255], "level": 50},
         "root": {"id": "root", "type": "group", "layout": {"dir": "col", "gap": 6, "pad": 8, "align": "stretch"}, "children": [
             {"id": "header", "type": "rect", "h": 20, "radius": 6, "fill": {"gradient": {"from": [30, 40, 70], "to": {"var": "accent"}, "dir": "h"}}},
             {"id": "body", "type": "rect", "grow": 1, "radius": 6, "fill": [24, 28, 40], "border": {"width": 1, "color": [70, 80, 110]},
              "shadow": {"dx": 0, "dy": 3, "blur": 6, "color": [0, 0, 0, 160]}},
             {"id": "footer", "type": "group", "h": 16, "layout": {"dir": "row", "gap": 4, "align": "stretch"}, "children": [
                 {"id": "bar", "type": "rect", "grow": 1, "radius": 4, "fill": [40, 46, 64]},
                 {"id": "meter", "type": "rect", "w": {"map_range": {"v": {"var": "level"}, "from": [0, 100], "to": [0, 60]}}, "radius": 4, "fill": {"var": "accent"}}]}]}}

if __name__ == "__main__":
    for name, sc, probes in (("rect", RECT, [(0, 0), (32, 24), (8, 8), (9, 9), (12, 12), (8, 24), (31, 8), (7, 24), (55, 24), (56, 24)]),
                             ("panel", PANEL, [(0, 0), (80, 18), (10, 10), (80, 60), (20, 110), (150, 110), (80, 72)])):
        fb, items = render(sc)
        print(f"{name}: {fb.w}x{fb.h} items={len(items)} checksum={fb.checksum()} bmp_sha256={hashlib.sha256(fb.bmp()).hexdigest()}")
        for (x, y) in probes: print(f"  px({x},{y}) = 0x{fb.get(x, y):06X}")
        for it in items: print("  item", it["type"], it["id"], it["x"], it["y"], it["w"], it["h"])
        if len(sys.argv) > 1 and sys.argv[1] == "--write":
            open(f"{name}.bmp", "wb").write(fb.bmp())
