"""DSA animation kit: replay what the Rust implementation actually did.

The Rust demo prints one trace line per step (see trace.rs next to this file):

    TRACE {"op":"cmp","i":3,"j":4}
    TRACE {"op":"swap","i":3,"j":4}
    TRACE {"op":"set","i":2,"v":17}
    TRACE {"op":"ptr","name":"lo","i":5}
    TRACE {"op":"mark","i":7,"tag":"done"}
    TRACE {"op":"note","text":"partition around 42"}

`load_trace()` reads those lines from the captured demo output (other lines are
ignored), and `Array.replay(ops, seconds)` turns them into one Animation that fits
a sentence's time budget:

    from algo import Array, load_trace, chunks
    ops = load_trace("demo/out/insertion.txt")
    arr = Array([5, 2, 9, 1, 7], style="bars").move_to(UP * 0.4)
    parts = chunks(ops, 3)                       # spread over 3 sentences
    self.L(2, FadeIn(arr), arr.replay(parts[0], 4.5))

All animations here read the mobject's state when they start (not when they are
built), so a long Succession of moves and recolours stays consistent. Positions
are tracked as slots: `arr.order[k]` is the element now shown in slot k.
"""
import json
from pathlib import Path

import numpy as np
from manim import (
    DOWN, UP, Animation, AnimationGroup, Circle, Line,
    Rectangle, Succession, Triangle, VGroup, Wait, interpolate_color,
    there_and_back, linear,
)
from manim.utils.color import ManimColor

from kit import BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, T, YELLOW  # noqa: F401

# what each op means on screen
COLORS = {
    "base": BLUE, "cmp": YELLOW, "swap": RED, "set": PURPLE,
    "done": GREEN, "pivot": PURPLE, "active": YELLOW, "dim": DIM,
}
# relative weight of each op when a trace is fitted into a time budget
WEIGHT = {"cmp": 0.5, "swap": 1.0, "set": 0.8, "ptr": 0.45, "mark": 0.45,
          "note": 0.6, "unmark": 0.35}


# ---------------------------------------------------------------- trace I/O
def load_trace(path, prefix="TRACE "):
    """Ops (dicts) from a demo's captured output; non-trace lines are skipped."""
    ops = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith(prefix):
            ops.append(json.loads(line[len(prefix):]))
    if not ops:
        raise ValueError(f"no '{prefix.strip()}' lines in {path}")
    return ops


def chunks(ops, n):
    """Split a trace into n consecutive parts of similar on-screen weight."""
    total = sum(WEIGHT.get(o["op"], 0.5) for o in ops)
    out, cur, acc = [], [], 0.0
    for o in ops:
        cur.append(o)
        acc += WEIGHT.get(o["op"], 0.5)
        if acc >= total * (len(out) + 1) / n and len(out) < n - 1:
            out.append(cur)
            cur = []
    out.append(cur)
    return out


def count(ops, op):
    return sum(1 for o in ops if o["op"] == op)


# ------------------------------------------------ state-reading animations
class MoveTo(Animation):
    """Move to a point along an arc (angle in radians, 0 = straight)."""

    def __init__(self, mob, point, angle=0.0, **kw):
        # point may be a _SlotRef, resolved when the animation starts
        self.target, self.angle = point, angle
        super().__init__(mob, **kw)

    def begin(self):
        self.start = self.mobject.get_center().copy()
        t = self.target
        self.dest = t.resolve(self.mobject) if isinstance(t, _SlotRef) else np.array(t, dtype=float)
        super().begin()

    def interpolate_mobject(self, alpha):
        a = self.rate_func(alpha)
        p = self.start + (self.dest - self.start) * a
        if self.angle:
            d = self.dest - self.start
            normal = np.array([-d[1], d[0], 0.0])
            p = p + normal * np.sin(np.pi * a) * np.tan(self.angle / 2) / 2
        self.mobject.move_to(p)


class Tint(Animation):
    """Recolour a shape's fill+stroke; with back=True it returns to where it began."""

    def __init__(self, shape, color, back=False, fill=0.35, **kw):
        self.to, self.fill = ManimColor(color), fill
        if back:
            kw.setdefault("rate_func", there_and_back)
        super().__init__(shape, **kw)

    def begin(self):
        self.c0 = self.mobject.get_stroke_color()
        self.f0 = self.mobject.get_fill_color()
        self.o0 = self.mobject.get_fill_opacity()
        super().begin()

    def interpolate_mobject(self, alpha):
        a = self.rate_func(alpha)
        self.mobject.set_stroke(interpolate_color(self.c0, self.to, a))
        fill = interpolate_color(self.f0, interpolate_color(ManimColor(PANEL), self.to, self.fill), a)
        self.mobject.set_fill(fill, opacity=self.o0)


class Relabel(Animation):
    """Swap a label's text at the midpoint, with a small pop."""

    def __init__(self, label, text, size, **kw):
        self.text, self.size = text, size
        super().__init__(label, **kw)

    def begin(self):
        self.done = False
        self.h0 = self.mobject.height
        super().begin()

    def interpolate_mobject(self, alpha):
        if alpha >= 0.5 and not self.done:
            c = self.mobject.get_center()
            self.mobject.become(T(self.text, self.size, FG, mono=True).move_to(c))
            self.done = True


class Grow(Animation):
    """Change a bar's height, keeping its bottom edge fixed."""

    def __init__(self, rect, height, **kw):
        self.h1 = max(height, 0.02)
        super().__init__(rect, **kw)

    def begin(self):
        self.h0, self.bottom = self.mobject.height, self.mobject.get_bottom().copy()
        super().begin()

    def interpolate_mobject(self, alpha):
        h = self.h0 + (self.h1 - self.h0) * self.rate_func(alpha)
        self.mobject.stretch_to_fit_height(h).move_to(self.bottom, aligned_edge=DOWN)


# ----------------------------------------------------------------- the view
class Array(VGroup):
    """An array shown as bars (heights = values) or cells (boxes with numbers),
    optionally with a binary-tree view of the same slots (heaps).

    style   "bars" or "cells"
    width   total width on screen
    height  tallest bar (bars style)
    index   show slot numbers underneath
    tree    also draw the slots as an implicit binary tree above the array
    """

    def __init__(self, values, style="bars", width=10.0, height=3.0, index=True,
                 tree=False, size=None, tree_height=2.6, **kw):
        super().__init__(**kw)
        self.values = list(values)
        self.style, self.n = style, len(self.values)
        self.slot_w = width / max(self.n, 1)
        self.max_v = max([abs(v) for v in self.values] + [1])
        self.bar_h = height
        self.size = size or int(max(14, min(26, self.slot_w * 34)))
        self.items, self.order = VGroup(), list(range(self.n))
        x0 = -width / 2 + self.slot_w / 2
        self.slots = [np.array([x0 + k * self.slot_w, 0.0, 0.0]) for k in range(self.n)]
        for k, v in enumerate(self.values):
            self.items.add(self._item(v).move_to(self._anchor(k), aligned_edge=DOWN))
        self.add(self.items)
        self.idx = VGroup()
        if index:
            for k in range(self.n):
                self.idx.add(T(str(k), max(12, self.size - 8), DIM, mono=True)
                             .move_to(self.slots[k] + DOWN * 0.3))
            self.add(self.idx)
        self.ptrs = {}
        self.tree = None
        if tree:
            self._build_tree(width, tree_height)
        self.caption = None

    # -- construction
    def _shape_h(self, v):
        return max(0.06, self.bar_h * abs(v) / self.max_v)

    def _item(self, v):
        w = self.slot_w * (0.78 if self.style == "bars" else 1.0)
        if self.style == "bars":
            r = Rectangle(width=w, height=self._shape_h(v))
        else:
            r = Rectangle(width=w, height=min(0.75, self.slot_w * 0.9))
        r.set_stroke(BLUE, 2.5).set_fill(PANEL, 1)
        lab = T(str(v), self.size, FG, mono=True)
        if self.style == "bars":
            lab.next_to(r, UP, buff=0.08)
        else:
            lab.move_to(r)
        return VGroup(r, lab)

    def _anchor(self, k):
        return self.slots[k]

    def _build_tree(self, width, h):
        levels = int(np.floor(np.log2(self.n))) + 1 if self.n else 1
        self.tree_pos = []
        for k in range(self.n):
            lv = int(np.floor(np.log2(k + 1)))
            pos_in = k + 1 - 2 ** lv
            span = width / 2 ** lv
            x = -width / 2 + span * (pos_in + 0.5)
            y = h if levels == 1 else h - lv * (h - 0.4) / (levels - 1)
            self.tree_pos.append(np.array([x, y + 0.9, 0.0]))
        edges = VGroup(*[Line(self.tree_pos[(k - 1) // 2], self.tree_pos[k], color=DIM, stroke_width=2.5)
                         for k in range(1, self.n)])
        r = min(0.32, width / 2 ** (levels) * 0.42)
        self.node_size = max(13, int(r * 52))
        self.nodes = VGroup()
        for k, v in enumerate(self.values):
            c = Circle(radius=r).set_stroke(BLUE, 2.5).set_fill(PANEL, 1)
            self.nodes.add(VGroup(c, T(str(v), self.node_size, FG, mono=True)).move_to(self.tree_pos[k]))
        self.tree = VGroup(edges, self.nodes)
        self.add(self.tree)

    def _offset(self):
        """Where slot 0's anchor is now (the group may have been moved)."""
        return self.idx[0].get_center() + UP * 0.3 - self.slots[0] if len(self.idx) else \
            self.items[self.order[0]].get_bottom() - self.slots[0]

    def slot_point(self, k):
        return self.slots[k] + self._offset()

    def item_at(self, k):
        return self.items[self.order[k]]

    def node_at(self, k):
        return self.nodes[self.order[k]]

    # -- primitive animations (each reads state when it starts)
    def cmp(self, i, j=None, t=0.5):
        ks = [i] if j is None else [i, j]
        anims = [Tint(self.item_at(k)[0], COLORS["cmp"], back=True, run_time=t) for k in ks]
        if self.tree:
            anims += [Tint(self.node_at(k)[0], COLORS["cmp"], back=True, run_time=t) for k in ks]
        return AnimationGroup(*anims, run_time=t, group=self)

    def swap(self, i, j, t=0.8):
        a, b = self.item_at(i), self.item_at(j)
        ang = 1.2 if i < j else -1.2
        anims = [MoveTo(a, _SlotRef(self, j), angle=ang, run_time=t),
                 MoveTo(b, _SlotRef(self, i), angle=ang, run_time=t),
                 Tint(a[0], COLORS["swap"], back=True, run_time=t),
                 Tint(b[0], COLORS["swap"], back=True, run_time=t)]
        if self.tree:
            na, nb = self.node_at(i), self.node_at(j)
            anims += [_NodeSwap(na, nb, self, i, j, run_time=t),
                      Tint(na[0], COLORS["swap"], back=True, run_time=t),
                      Tint(nb[0], COLORS["swap"], back=True, run_time=t)]
        self.order[i], self.order[j] = self.order[j], self.order[i]
        self.values[i], self.values[j] = self.values[j], self.values[i]
        return AnimationGroup(*anims, run_time=t, group=self)

    def set(self, i, v, t=0.6):
        self.values[i] = v
        it = self.item_at(i)
        anims = [Tint(it[0], COLORS["set"], back=True, run_time=t),
                 _Retext(it, self, v, run_time=t)]
        if self.style == "bars":
            anims.append(Grow(it[0], self._shape_h(v), run_time=t))
        if self.tree:
            nd = self.node_at(i)
            anims += [Tint(nd[0], COLORS["set"], back=True, run_time=t),
                                Relabel(nd[1], str(v), self.node_size, run_time=t)]
        return AnimationGroup(*anims, run_time=t, group=self)

    def mark(self, i, tag="done", t=0.4):
        anims = [Tint(self.item_at(i)[0], COLORS.get(tag, tag), run_time=t)]
        if self.tree:
            anims.append(Tint(self.node_at(i)[0], COLORS.get(tag, tag), run_time=t))
        return AnimationGroup(*anims, run_time=t, group=self)

    def unmark(self, i, t=0.3):
        return self.mark(i, "base", t)

    def pointer(self, name, i=0, color=YELLOW):
        """A labelled arrow under slot i, part of the Array (visible at once).
        A 'ptr' op for an unknown name creates one hidden and fades it in."""
        tri = Triangle(color=color, fill_opacity=1).scale(0.12)
        lab = T(name, 18, color, mono=True).next_to(tri, DOWN, buff=0.06)
        p = VGroup(tri, lab)
        # stack pointers that share a slot below each other
        depth = len(self.ptrs)
        p.move_to(self.slot_point(i) + DOWN * (0.75 + 0.45 * (depth % 3)))
        p.slot_row = depth  # not .depth: that is a Manim property (z extent)
        self.ptrs[name] = p
        self.add(p)
        return p

    def ptr(self, name, i, t=0.45):
        if name not in self.ptrs:
            p = self.pointer(name, i).set_opacity(0)
            return _Fade(p, 1.0, run_time=t)
        p = self.ptrs[name]
        dest = _SlotRef(self, i, ptr=p)
        return MoveTo(p, dest, run_time=t)

    def note(self, text, t=0.6):
        """A one-line caption above the array (replaces the previous one)."""
        new = T(text, 22, YELLOW)
        top = self.items.get_top()[1] if not self.tree else self.tree.get_top()[1]
        new.move_to([self.get_center()[0], min(top + 0.45, 3.1), 0])
        old, self.caption = self.caption, new
        self.add(new.set_opacity(0))
        if old is None:
            return _Fade(new, 1.0, run_time=t)
        return AnimationGroup(_Fade(old, 0.0, run_time=t), _Fade(new, 1.0, run_time=t),
                              run_time=t, group=self)

    # -- replay a trace
    def op(self, o, t=None):
        kind = o["op"]
        t = t or WEIGHT.get(kind, 0.5)
        if kind == "cmp":
            return self.cmp(o["i"], o.get("j"), t)
        if kind == "swap":
            return self.swap(o["i"], o["j"], t)
        if kind == "set":
            return self.set(o["i"], o["v"], t)
        if kind == "ptr":
            return self.ptr(o["name"], o["i"], t)
        if kind == "mark":
            return self.mark(o["i"], o.get("tag", "done"), t)
        if kind == "unmark":
            return self.unmark(o["i"], t)
        if kind == "note":
            return self.note(o["text"], t)
        raise ValueError(f"unknown trace op {kind!r}")

    def replay(self, ops, seconds, max_step=1.1):
        """One Animation that plays the ops in order and lasts `seconds`
        (pass it to self.L(k, ...)). If the ops are few, each step is capped at
        max_step seconds and the rest of the budget is a pause at the end."""
        ops = list(ops)
        w = [WEIGHT.get(o["op"], 0.5) for o in ops]
        scale = seconds / sum(w) if ops else 0
        scale = min(scale, max_step / max(w) if w else 1)
        anims = [self.op(o, wi * scale) for o, wi in zip(ops, w)]
        used = sum(wi * scale for wi in w)
        if seconds - used > 0.01:
            anims.append(Wait(seconds - used))
        return Succession(*anims, run_time=seconds, rate_func=linear, group=self)


# ---------------------------------------------------------------- internals
class _SlotRef:
    """A slot position resolved when the animation starts (the array may have
    moved since the animation was built)."""

    def __init__(self, arr, k, ptr=None):
        self.arr, self.k, self.ptr = arr, k, ptr

    def resolve(self, mob):
        base = self.arr.slot_point(self.k)
        if self.ptr is not None:
            return base + DOWN * (0.75 + 0.45 * (self.ptr.slot_row % 3))
        # items are anchored by the bottom edge of their shape
        return base + UP * (mob.get_center()[1] - mob[0].get_bottom()[1])


class _NodeSwap(Animation):
    """Swap two tree nodes along arcs (positions read at start)."""

    def __init__(self, a, b, arr, i, j, **kw):
        self.b = b
        super().__init__(VGroup(a, b), **kw)

    def begin(self):
        a, b = self.mobject[0], self.mobject[1]
        self.pa, self.pb = a.get_center().copy(), b.get_center().copy()
        super().begin()

    def interpolate_mobject(self, alpha):
        a, b = self.mobject[0], self.mobject[1]
        x = self.rate_func(alpha)
        d = self.pb - self.pa
        bulge = np.array([-d[1], d[0], 0.0]) * np.sin(np.pi * x) * 0.3
        a.move_to(self.pa + d * x + bulge)
        b.move_to(self.pb - d * x - bulge)


class _Retext(Animation):
    """Change a cell/bar label to a new value at the midpoint."""

    def __init__(self, item, arr, v, **kw):
        self.arr, self.v = arr, v
        super().__init__(item, **kw)

    def begin(self):
        self.done = False
        super().begin()

    def interpolate_mobject(self, alpha):
        if alpha >= 0.5 and not self.done:
            r, lab = self.mobject[0], self.mobject[1]
            new = T(str(self.v), self.arr.size, FG, mono=True)
            if self.arr.style == "bars":
                new.next_to(r, UP, buff=0.08)
            else:
                new.move_to(r)
            lab.become(new)
            self.done = True
        elif self.done and self.arr.style == "bars":
            self.mobject[1].next_to(self.mobject[0], UP, buff=0.08)


class _Fade(Animation):
    """Fade a part of the Array to an opacity, from wherever it is when it starts."""

    def __init__(self, mob, to, **kw):
        self.to = to
        super().__init__(mob, **kw)

    def begin(self):
        self.o0 = 0.0 if self.to > 0.5 else 1.0
        super().begin()

    def interpolate_mobject(self, alpha):
        self.mobject.set_opacity(self.o0 + (self.to - self.o0) * self.rate_func(alpha))
