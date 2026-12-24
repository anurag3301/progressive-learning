"""Binary search tree view: replays the TRACE lines printed by demo/bst.rs.

Every key has a fixed column (its rank among all keys), so "in order" is simply left to
right and a node only ever moves up or down. One TreePlay animation covers a whole list of
ops and computes the picture from its progress alone (no updaters, no successions).

Ops: cmp(key, at), look(node), visit(node), link(parent|null, child), free(node).
"""
import numpy as np
from manim import DOWN, RIGHT, UP, Animation, Circle, Line, VGroup, interpolate_color, linear
from manim.utils.color import ManimColor

from kit import BLUE, DIM, FG, GREEN, PANEL, PURPLE, RED, T, YELLOW

W = {"cmp": 1.0, "look": 0.8, "visit": 0.8, "link": 1.3, "free": 1.0}
FLASH = {"cmp": YELLOW, "look": YELLOW, "visit": GREEN, "link": PURPLE, "free": RED}


class TreeView(VGroup):
    def __init__(self, keys, width=11.0, top=2.2, level=0.95, r=0.32, x=0.0, size=22):
        super().__init__()
        self.keys = sorted(keys)
        self.top, self.level, self.r = top, level, r
        dx = width / len(self.keys)
        self.xs = {k: x - width / 2 + dx * (i + 0.5) for i, k in enumerate(self.keys)}
        self.edges, self.nodes = {}, {}
        for k in self.keys:
            e = Line(UP * 0.01, DOWN * 0.01, color=DIM, stroke_width=3)
            self.edges[k] = e
            self.add(e)
        for k in self.keys:
            c = Circle(radius=r).set_stroke(BLUE, 3).set_fill(PANEL, 1)
            n = VGroup(c, T(str(k), size, FG, mono=True).move_to(c))
            self.nodes[k] = n
            self.add(n)
        self.probe = Circle(radius=r + 0.1).set_stroke(YELLOW, 4).set_fill(opacity=0)
        self.add(self.probe)
        self.state = {"parent": {}, "root": None, "depth": {k: 0 for k in self.keys},
                      "alpha": {k: 0.0 for k in self.keys}, "color": {k: BLUE for k in self.keys},
                      "probe": None}
        self.draw(self.state, self.state, 1.0, None, None)

    # ---------------------------------------------------------- the model
    def _depths(self, st):
        """Depth of every node reachable from the root; the others stay where they are."""
        for k in self.keys:
            if st["alpha"][k] == 0:
                continue
            d, n, seen = 0, k, 0
            while n != st["root"] and n in st["parent"] and seen < 99:
                n = st["parent"][n]
                d, seen = d + 1, seen + 1
            if n == st["root"]:
                st["depth"][k] = d

    def apply(self, st, o):
        new = {k: (dict(v) if isinstance(v, dict) else v) for k, v in st.items()}
        kind = o["op"]
        if kind == "cmp":
            new["probe"] = o["at"]
        elif kind in ("look", "visit"):
            new["probe"] = o["node"]
            if kind == "visit":
                new["color"][o["node"]] = GREEN
        elif kind == "link":
            c, p = o["child"], o["parent"]
            new["alpha"][c] = 1.0
            if p is None:
                new["root"] = c
                new["parent"].pop(c, None)
            else:
                new["parent"][c] = p
            new["probe"] = None
            self._depths(new)
        elif kind == "free":
            k = o["node"]
            new["alpha"][k] = 0.0
            new["parent"].pop(k, None)
            new["probe"] = None
            self._depths(new)
        return new

    def point(self, st, k):
        return np.array([self.xs[k], self.top - self.level * st["depth"][k], 0.0])

    # ---------------------------------------------------------- drawing
    def draw(self, a, b, t, flash, kind):
        """The picture at progress t (0..1) of the step from state a to state b."""
        pos = {}
        for k in self.keys:
            pb = self.point(b, k)
            pa = self.point(a, k) if a["alpha"][k] > 0 else pb + UP * 0.5
            pos[k] = pa + (pb - pa) * t
            al = a["alpha"][k] + (b["alpha"][k] - a["alpha"][k]) * t
            c, lab = self.nodes[k]
            self.nodes[k].move_to(pos[k])
            col = interpolate_color(ManimColor(a["color"][k]), ManimColor(b["color"][k]), t)
            if k == flash:
                col = interpolate_color(col, ManimColor(FLASH[kind]), np.sin(np.pi * min(t, 1.0)))
            c.set_stroke(col, 3, opacity=al)
            c.set_fill(interpolate_color(ManimColor(PANEL), col, 0.25), opacity=al)
            lab.set_opacity(al)
        for k in self.keys:
            e = self.edges[k]
            pa, pb = a["parent"].get(k), b["parent"].get(k)
            oa = a["alpha"][k] if pa is not None else 0.0
            ob = b["alpha"][k] if pb is not None else 0.0
            op = oa + (ob - oa) * t
            if op < 0.01:
                e.set_stroke(opacity=0)
                continue
            src = pos[pb if pa is None else pa] if pa is None or pb is None else pos[pa] + (pos[pb] - pos[pa]) * t
            v = pos[k] - src
            n = float(np.linalg.norm(v))
            if n < 2 * self.r + 0.02:
                e.set_stroke(opacity=0)
                continue
            u = v / n
            e.put_start_and_end_on(src + u * self.r, pos[k] - u * self.r)
            hot = PURPLE if (k == flash and kind == "link") else DIM
            e.set_stroke(hot if t < 0.9 else DIM, 3, opacity=op)
        qa, qb = a["probe"], b["probe"]
        if qb is None:
            if qa is None or t >= 1:
                self.probe.set_stroke(opacity=0)
            else:
                self.probe.move_to(pos[qa]).set_stroke(YELLOW, 4, opacity=1 - t)
        elif qa is None:
            self.probe.move_to(pos[qb]).set_stroke(YELLOW, 4, opacity=t)
        else:
            m = min(1.0, t * 2.5)       # jump early, then rest on the node
            self.probe.move_to(pos[qa] + (pos[qb] - pos[qa]) * m).set_stroke(YELLOW, 4, opacity=1)

    # ---------------------------------------------------------- playing
    def jump(self, ops):
        """Apply ops at once, without animation."""
        for o in ops:
            self.state = self.apply(self.state, o)
        self.state["probe"] = None
        self.draw(self.state, self.state, 1.0, None, None)
        return self

    def calm(self):
        """State change only: forget the probe and the visit colours before the next replay."""
        self.state = dict(self.state, probe=None, color={k: BLUE for k in self.keys})
        return self

    def replay(self, ops, seconds, max_step=1.6):
        steps = []
        for o in ops:
            new = self.apply(self.state, o)
            who = o.get("at", o.get("node", o.get("child")))
            steps.append((self.state, new, who, o["op"], W[o["op"]]))
            self.state = new
        return TreePlay(self, steps, min(seconds, max_step * sum(s[4] for s in steps)))


class TreePlay(Animation):
    """All steps, one after the other, drawn from the animation's progress."""

    def __init__(self, view, steps, run_time):
        self.steps, self.total = steps, sum(s[4] for s in steps)
        super().__init__(view, run_time=run_time, rate_func=linear)

    def create_starting_mobject(self):
        return self.mobject         # never copied: every frame is computed from scratch

    def interpolate(self, alpha):
        x = min(max(alpha, 0.0), 1.0) * self.total
        for a, b, who, kind, w in self.steps:
            if x <= w + 1e-9:
                t = x / w
                break
            x -= w
        else:
            t = 1.0
        s = t * t * (3 - 2 * t)
        self.mobject.draw(a, b, s, who, kind)


def label(text, at, color=DIM, size=18):
    return T(text, size, color).next_to(at, RIGHT, buff=0.2)
