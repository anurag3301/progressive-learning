"""Red-black tree view: replays the TRACE lines printed by demo/rb.rs. Same idea as avlview.py of
dsa10, with a colour per node instead of a balance number.

Every key has a fixed column (its rank among all keys), so a rotation is only a vertical move.
One TreePlay animation covers a whole list of ops and computes the picture from its progress alone.

Ops: cmp(key, at), link(parent|null, child), color(node, "Red"|"Black"),
rot(parent|null, down, top, moved|null). A linked node starts red.
"""
import numpy as np
from manim import DOWN, UP, Animation, Circle, Line, VGroup, interpolate_color, linear
from manim.utils.color import ManimColor

from kit import DIM, FG, MONO, PURPLE, RED, T, YELLOW  # noqa: F401

W = {"cmp": 0.8, "link": 1.2, "color": 1.0, "rot": 2.4}
STROKE = {"Red": ManimColor(RED), "Black": ManimColor("#c9ced6")}
FILL = {"Red": ManimColor("#a32f2f"), "Black": ManimColor("#050608")}


class RbView(VGroup):
    def __init__(self, keys, width=11.0, top=2.0, level=0.95, r=0.34, x=0.0, size=22):
        super().__init__()
        self.keys = sorted(keys)
        self.top, self.level, self.r = top, level, r
        dx = width / len(self.keys)
        self.xs = {k: x - width / 2 + dx * (i + 0.5) for i, k in enumerate(self.keys)}
        self.edges, self.nodes = {}, {}
        for k in self.keys:
            self.edges[k] = Line(UP * 0.01, DOWN * 0.01, color=DIM, stroke_width=3)
            self.add(self.edges[k])
        for k in self.keys:
            c = Circle(radius=r).set_stroke(RED, 3).set_fill(FILL["Red"], 1)
            self.nodes[k] = VGroup(c, T(str(k), size, FG, mono=True, weight="BOLD").move_to(c))
            self.add(self.nodes[k])
        self.probe = Circle(radius=r + 0.09).set_stroke(YELLOW, 4).set_fill(opacity=0)
        self.add(self.probe)
        self.state = {"parent": {}, "root": None, "depth": {k: 0 for k in self.keys},
                      "alpha": {k: 0.0 for k in self.keys}, "color": {k: "Red" for k in self.keys}, "probe": None}
        self.draw(self.state, self.state, 1.0, (), None)

    # ---------------------------------------------------------- the model
    def _depths(self, st):
        for k in self.keys:
            if st["alpha"][k] == 0:
                continue
            d, n = 0, k
            while n != st["root"] and n in st["parent"] and d < 99:
                n = st["parent"][n]
                d += 1
            if n == st["root"]:
                st["depth"][k] = d

    @staticmethod
    def _hang(st, parent, child):
        if parent is None:
            st["root"] = child
            st["parent"].pop(child, None)
        else:
            st["parent"][child] = parent

    def apply(self, st, o):
        new = {k: (dict(v) if isinstance(v, dict) else v) for k, v in st.items()}
        kind = o["op"]
        new["probe"] = o["at"] if kind == "cmp" else None
        if kind == "color":
            new["color"][o["node"]] = o["to"]
        elif kind == "link":
            new["alpha"][o["child"]] = 1.0
            self._hang(new, o["parent"], o["child"])
        elif kind == "rot":
            self._hang(new, o["parent"], o["top"])
            new["parent"][o["down"]] = o["top"]
            if o["moved"] is not None:
                new["parent"][o["moved"]] = o["down"]
        self._depths(new)
        return new

    def point(self, st, k):
        return np.array([self.xs[k], self.top - self.level * st["depth"][k], 0.0])

    # ---------------------------------------------------------- drawing
    def draw(self, a, b, t, flash, kind):
        """The picture at progress t (0..1) of the step from state a to state b."""
        pos = {}
        glow = np.sin(np.pi * min(t, 1.0))
        for k in self.keys:
            pb = self.point(b, k)
            pa = self.point(a, k) if a["alpha"][k] > 0 else pb + UP * 0.5
            pos[k] = pa + (pb - pa) * t
            al = a["alpha"][k] + (b["alpha"][k] - a["alpha"][k]) * t
            c, lab = self.nodes[k]
            self.nodes[k].move_to(pos[k])
            ca, cb = a["color"][k], b["color"][k]
            col = interpolate_color(STROKE[ca], STROKE[cb], t)
            if k in flash:
                col = interpolate_color(col, ManimColor(PURPLE if kind == "rot" else YELLOW), glow)
            c.set_stroke(col, 3 + (3 * glow if k in flash else 0), opacity=al)
            c.set_fill(interpolate_color(FILL[ca], FILL[cb], t), opacity=al)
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
            hot = PURPLE if pa != pb and kind in ("link", "rot") else DIM
            e.set_stroke(hot if t < 0.95 else DIM, 3, opacity=op)
        qa, qb = a["probe"], b["probe"]
        if qb is None:
            if qa is None or t >= 1:
                self.probe.set_stroke(opacity=0)
            else:
                self.probe.move_to(pos[qa]).set_stroke(YELLOW, 4, opacity=1 - t)
        elif qa is None:
            self.probe.move_to(pos[qb]).set_stroke(YELLOW, 4, opacity=t)
        else:
            m = min(1.0, t * 2.5)
            self.probe.move_to(pos[qa] + (pos[qb] - pos[qa]) * m).set_stroke(YELLOW, 4, opacity=1)

    # ---------------------------------------------------------- playing
    def jump(self, ops):
        """Apply ops at once, without animation."""
        for o in ops:
            self.state = self.apply(self.state, o)
        self.state["probe"] = None
        self.draw(self.state, self.state, 1.0, (), None)
        return self

    def replay(self, ops, seconds, max_step=1.5):
        steps = []
        for o in ops:
            new = self.apply(self.state, o)
            who = {"cmp": lambda: (o["at"],), "color": lambda: (o["node"],), "link": lambda: (o["child"],),
                   "rot": lambda: (o["top"], o["down"])}[o["op"]]()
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
        self.mobject.draw(a, b, t * t * (3 - 2 * t), who, kind)
