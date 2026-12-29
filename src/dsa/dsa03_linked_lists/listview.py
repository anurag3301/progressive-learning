"""Linked-node view for dsa03: replays demo/out/trace.txt (printed by demo/list.rs).

Trace ops (nodes are named by their value, which is unique in the demo):
    new i          node i was allocated (fades in, purple flash)
    link i j       node i's next now points at j (j = None: next is None)
    ptr name i     a variable (head, cur, prev) now points at node i
    cmp i          the walk looked at node i (yellow flash)
    free i         node i was freed (red, then gone with its outgoing link)
Nodes never move: each has a fixed slot, so a reverse shows arrows turning around.
Every mobject is created up front at opacity 0 and lives in this VGroup, and all
animations read state when they start (algo.py's Tint / MoveTo / _Fade), so one
Succession per sentence stays consistent.
"""
import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, CurvedArrow, Rectangle, Succession, Triangle,
    VGroup, Wait, linear,
)

from algo import MoveTo, Tint, _Fade
from kit import BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, T, YELLOW

WEIGHT = {"new": 0.8, "link": 0.9, "ptr": 0.6, "cmp": 0.6, "free": 0.9}
PTR_COLOR = {"head": GREEN, "cur": YELLOW, "prev": PURPLE}
PTR_ROW = {"head": 0, "cur": 1, "prev": 2}


class OpenArrow(CurvedArrow):
    """A curved arrow whose arc is never filled: fades set opacity, which would fill the bow."""
    def set_fill(self, color=None, opacity=None, family=True):
        super().set_fill(color, 0, family=False)
        for m in self.submobjects if family else []:
            m.set_fill(color, opacity, family)
        return self


class ListView(VGroup):
    def __init__(self, ops, order, gap=2.4, w=1.4, h=0.8, size=26):
        super().__init__()
        self.gap, self.w, self.h = gap, w, h
        n = len(order)
        self.pos = {v: np.array([(k - (n - 1) / 2) * gap, 0.0, 0.0]) for k, v in enumerate(order)}
        self.slot = {v: k for k, v in enumerate(order)}
        self.nodes = {}
        for v in order:
            val = Rectangle(width=w * 0.62, height=h).set_stroke(BLUE, 2.5).set_fill(PANEL, 1)
            nxt = Rectangle(width=w * 0.38, height=h).set_stroke(BLUE, 2.5).set_fill(PANEL, 1)
            VGroup(val, nxt).arrange(RIGHT, buff=0)
            lab = T(str(v), size, FG, mono=True).move_to(val)
            dot = T("•", 22, DIM).move_to(nxt)
            g = VGroup(VGroup(val, nxt), lab, dot).move_to(self.pos[v])
            self.nodes[v] = g
            self.add(g)
        self.links, self.nulls = {}, {}
        for o in ops:
            if o["op"] == "link":
                key = (o["i"], o["j"])
                if key not in self.links:
                    self.links[key] = self._link(*key)
                    self.add(self.links[key])
        self.ptrs = {}
        for o in ops:
            if o["op"] == "ptr" and o["name"] not in self.ptrs:
                self.ptrs[o["name"]] = self._pointer(o["name"])
                self.add(self.ptrs[o["name"]])
        self.set_opacity(0)
        self.out = {}            # node -> its current link mobject
        self.at = {}             # pointer -> node or None
        self.alive = set()

    # -- geometry
    def _next_cell(self, v):
        return self.nodes[v][0][1]

    def _link(self, i, j):
        if j is None:
            return T("None", 18, DIM).next_to(self.nodes[i], DOWN, buff=0.12)
        a, b = self.slot[i], self.slot[j]
        nc, tgt = self._next_cell(i), self.nodes[j][0]
        if b == a + 1:
            return Arrow(nc.get_center(), tgt.get_left(), buff=0.0, color=FG, stroke_width=4,
                         max_tip_length_to_length_ratio=0.25)
        # backwards or skipping: curve over the top (backwards) or under (forwards)
        if b < a:
            s, e = nc.get_top() + UP * 0.02, tgt[1].get_top() + UP * 0.02
            ang = 1.6 if b == a - 1 else 1.3
            return OpenArrow(s, e, angle=ang, color=FG, stroke_width=4, tip_length=0.2)
        s, e = nc.get_bottom() + DOWN * 0.02, tgt[0].get_bottom() + DOWN * 0.02
        return OpenArrow(s, e, angle=1.0, color=FG, stroke_width=4, tip_length=0.2)

    def _ptr_point(self, name, v):
        p = self.nodes[v][0].get_center()      # nodes never move after place()
        if name == "head":
            return p + UP * (self.h / 2 + 0.75)
        return p + DOWN * (self.h / 2 + 0.55 + 0.75 * (PTR_ROW[name] - 1))

    def _pointer(self, name):
        c = PTR_COLOR.get(name, YELLOW)
        tri = Triangle(color=c, fill_opacity=1).scale(0.13)
        lab = T(name, 20, c, mono=True)
        if name == "head":
            tri.rotate(np.pi)                       # points down at the node
            g = VGroup(lab, tri).arrange(DOWN, buff=0.06)
        else:
            g = VGroup(tri, lab).arrange(DOWN, buff=0.06)
        return g

    def place(self):
        """Call once after the view is positioned on screen."""
        self._center0 = self.get_center().copy()
        return self

    def _ptr_dest(self, name, v):
        g = self.ptrs[name]
        # put the triangle's tip on the anchor point
        tip = g[1].get_bottom() if name == "head" else g[0].get_top()
        return self._ptr_point(name, v) + (g.get_center() - tip)

    # -- instant state (for scenes that start mid-trace)
    def apply(self, o):
        k = o["op"]
        if k == "new":
            self.nodes[o["i"]].set_opacity(1)
            self.alive.add(o["i"])
        elif k == "link":
            old = self.out.get(o["i"])
            if old is not None:
                old.set_opacity(0)
            m = self.links[(o["i"], o["j"])]
            m.set_opacity(1)
            self.out[o["i"]] = m
        elif k == "ptr":
            p = self.ptrs[o["name"]]
            if o["i"] is None:
                p.set_opacity(0)
            else:
                p.move_to(self._ptr_dest(o["name"], o["i"])).set_opacity(1)
            self.at[o["name"]] = o["i"]
        elif k == "free":
            self.nodes[o["i"]].set_opacity(0)
            if o["i"] in self.out:
                self.out.pop(o["i"]).set_opacity(0)
            self.alive.discard(o["i"])
        return self

    def apply_all(self, ops):
        for o in ops:
            if o["op"] != "note":
                self.apply(o)
        return self

    # -- animations (state read when they start)
    def op(self, o, t):
        k = o["op"]
        if k == "new":
            nd = self.nodes[o["i"]]
            self.alive.add(o["i"])
            return Succession(_Fade(nd, 1.0, run_time=t * 0.5),
                              Tint(nd[0][0], PURPLE, back=True, run_time=t * 0.5), group=self)
        if k == "cmp":
            nd = self.nodes[o["i"]]
            return Succession(Tint(nd[0][0], YELLOW, back=True, run_time=t), group=self)
        if k == "link":
            old = self.out.get(o["i"])
            m = self.links[(o["i"], o["j"])]
            self.out[o["i"]] = m
            parts = [Tint(self._next_cell(o["i"]), YELLOW, back=True, run_time=t)]
            if old is not None and old is not m:
                parts.append(_Fade(old, 0.0, run_time=t * 0.4))
            parts.append(_Fade(m, 1.0, run_time=t * 0.6))
            return _par(parts, t, self)
        if k == "ptr":
            p = self.ptrs[o["name"]]
            was = self.at.get(o["name"])
            self.at[o["name"]] = o["i"]
            if o["i"] is None:
                return _Fade(p, 0.0, run_time=t)
            dest = self._ptr_dest(o["name"], o["i"])
            if was is None:
                p.move_to(dest)
                return _Fade(p, 1.0, run_time=t)
            return MoveTo(p, dest, run_time=t)
        if k == "free":
            nd = self.nodes[o["i"]]
            fades = [_Fade(nd, 0.0, run_time=t * 0.5)]
            if o["i"] in self.out:
                fades.append(_Fade(self.out.pop(o["i"]), 0.0, run_time=t * 0.5))
            self.alive.discard(o["i"])
            return Succession(Tint(nd[0][0], RED, run_time=t * 0.5), _par(fades, t * 0.5, self),
                              group=self)
        raise ValueError(k)

    def replay(self, ops, seconds, max_step=1.3):
        ops = [o for o in ops if o["op"] != "note"]
        w = [WEIGHT[o["op"]] for o in ops]
        scale = min(seconds / sum(w), max_step / max(w))
        anims = [self.op(o, wi * scale) for o, wi in zip(ops, w)]
        used = sum(wi * scale for wi in w)
        if seconds - used > 0.01:
            anims.append(Wait(seconds - used))
        return Succession(*anims, run_time=seconds, rate_func=linear, group=self)

    def hide_ptr(self, name, t=0.5):
        self.at[name] = None
        return _Fade(self.ptrs[name], 0.0, run_time=t)


def _par(anims, t, grp):
    from manim import AnimationGroup
    return AnimationGroup(*anims, run_time=t, group=grp)


def segments(ops):
    """[(note text, ops)] split at each note."""
    segs = []
    for o in ops:
        if o["op"] == "note":
            segs.append((o["text"], []))
        else:
            segs[-1][1].append(o)
    return segs
