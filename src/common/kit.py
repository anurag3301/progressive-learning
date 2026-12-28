"""Shared Manim kit: palette, text/box/arrow/cells/code helpers and the Sec base.

Frame is +-7.1 x +-4. Keep content within y 3.3 .. -2.6; the subtitle bar
lives below -2.6. No LaTeX: use Text only (T()), never Tex/MathTex.
"""
import os
import textwrap
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Code, MarkupText, Paragraph, Rectangle,
    RoundedRectangle, Scene, SurroundingRectangle, Text, VGroup, config,
)

import pace
from paths import durations

config.background_color = "#14161b"

BG = "#14161b"
FG = "#e6e6e6"
DIM = "#8a8f98"
BLUE = "#5aa9ff"
GREEN = "#6bd68a"
RED = "#ff6b6b"
YELLOW = "#ffd166"
PURPLE = "#c792ea"
PANEL = "#1f232b"

SANS = "Noto Sans"
MONO = "DejaVu Sans Mono"
NBSP = " "


def T(s, size=28, color=FG, mono=False, weight="NORMAL", **kw):
    """Text that keeps leading spaces (indented code survives)."""
    lines = [NBSP * (len(l) - len(l.lstrip(" "))) + l.lstrip(" ") for l in s.split("\n")]
    return Text("\n".join(lines), font=MONO if mono else SANS, font_size=size,
                color=color, weight=weight, **kw)


def title(s, sub=None):
    g = VGroup(T(s, 40, weight="BOLD"))
    if sub:
        g.add(T(sub, 24, DIM))
    g.arrange(DOWN, buff=0.2).to_edge(UP, buff=0.45)
    return g


def box(label, w=3.0, h=1.0, color=BLUE, size=24, sub=None, subsize=16):
    r = RoundedRectangle(width=w, height=h, corner_radius=0.12, color=color,
                         fill_color=PANEL, fill_opacity=1, stroke_width=3)
    t = VGroup(T(label, size))
    if sub:
        t.add(T(sub, subsize, DIM))
    t.arrange(DOWN, buff=0.08).move_to(r)
    return VGroup(r, t)


def chip(s, color=BLUE, size=22):
    """One-line label in a rounded box, width fitted to the text."""
    return box(s, max(1.6, 0.16 * len(s) * size / 22 + 0.6), 0.6, color, size=size)


def arrow(a, b, color=DIM, how="auto", **kw):
    """Build only after both ends are at their final positions.
    how: "right" (a.right -> b.left), "down" (a.bottom -> b.top), "up", or "auto"
    (vertical when the vertical gap dominates, else horizontal)."""
    if how == "auto":
        dx, dy = b.get_x() - a.get_x(), b.get_y() - a.get_y()
        how = ("down" if dy < 0 else "up") if abs(dy) > abs(dx) * 0.6 else "right"
    if how == "down":
        s, e = a.get_bottom(), b.get_top()
    elif how == "up":
        s, e = a.get_top(), b.get_bottom()
    elif a.get_x() <= b.get_x():
        s, e = a.get_right(), b.get_left()
    else:
        s, e = a.get_left(), b.get_right()
    return Arrow(s, e, buff=0.1, color=color, stroke_width=4, **kw)


def cells(values, w=0.7, h=0.6, color=BLUE, size=20):
    g = VGroup()
    for v in values:
        r = Rectangle(width=w, height=h, color=color, fill_color=PANEL, fill_opacity=1)
        g.add(VGroup(r, T(str(v), size, mono=True).move_to(r)))
    return g.arrange(RIGHT, buff=0)


def code(lines, size=22, head=None, language="cpp", style="one-dark", max_w=13.0, max_h=5.2):
    """Syntax-highlighted code panel (Manim Code, window style, keeps indentation).
    Returns VGroup(header?, panel); panel.lines[i] is source line i, so you can
    highlight single lines with hl(). Keep lines <= ~62 chars at size 22."""
    # an empty line makes Pango emit an empty SVG and Code crashes: pad with a space
    c = Code(code_string="\n".join(l if l.strip() else " " for l in lines) + "\n", language=language, formatter_style=style,
             background="window", add_line_numbers=False,
             paragraph_config={"font": MONO, "font_size": size},
             background_config={"fill_color": "#0d0f13", "stroke_color": DIM, "stroke_width": 1.5})
    g = VGroup()
    if head:
        g.add(T(head, 16, DIM, mono=True))
    g.add(c).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
    if g.width > max_w:         # long lines would clip at the frame edge
        g.scale_to_fit_width(max_w)
    if g.height > max_h:        # content area is y 3.3 .. -2.6 minus a title
        g.scale_to_fit_height(max_h)
    g.lines = c.code_lines
    return g


def term(lines, size=20, head="bash  (WSL Ubuntu 24.04, GCC 13.3)", **kw):
    """Terminal panel: lines starting with '$ ' are commands, the rest is output.
    Use real output only; mark shortened output with '...' and say so in head."""
    return code(lines, size=size, head=head, language="console", **kw)


def picture(path, height=4.0, credit=None, border=True):
    """Image from the video's assets/ dir (PNG/JPG), with an optional credit line
    under it (required for web images, see SKILL.md). Returns Group(image, credit?)."""
    from manim import Group, ImageMobject
    im = ImageMobject(str(path)).set_height(height)
    g = Group(im)
    if border:
        g.add(SurroundingRectangle(im, color=DIM, buff=0.02, stroke_width=1.5))
    if credit:
        g.add(T(credit, 13, DIM).next_to(im, DOWN, buff=0.1))
    return g


def hl(mob, color=YELLOW, buff=0.07):
    """Outline one line or a group of lines."""
    return SurroundingRectangle(mob, color=color, buff=buff, corner_radius=0.06, stroke_width=3)


class Sec(Scene):
    """One section of narration. Subclasses set SID and implement body()."""
    SID = None
    PAD = pace.PAD

    def construct(self):
        self._sents = durations(Path.cwd())[self.SID]
        self._k = 0
        self._sub = None
        self.body()
        self.wait(pace.SCENE_PAD)          # a breath before the next idea
        if self._k != len(self._sents):
            print(f"OVERRUN-CHECK {self.SID}: used {self._k} of {len(self._sents)} sentences")

    def _subtitle(self, text):
        wrapped = "\n".join(textwrap.wrap(text, 78))
        t = T(wrapped, 22, FG, line_spacing=0.8)
        t.to_edge(DOWN, buff=0.3)
        return t

    def L(self, k, *steps):
        """Narrate sentence k while playing steps (Animation, list = parallel,
        number = wait), then pad to the audio length."""
        assert k == self._k, f"{self.SID}: L({k}) out of order, expected {self._k}"
        s = self._sents[k]
        self._k += 1
        start = self.renderer.time
        self.add_sound(s["file"])
        sub = self._subtitle(s["text"])
        if self._sub is None:
            self.add(sub)
        else:
            self.remove(self._sub)
            self.add(sub)
        self._sub = sub
        planned = sum(_step_time(st) for st in steps)
        for st in steps:
            if isinstance(st, (int, float)):
                self.wait(st)
            elif isinstance(st, (list, tuple)):
                self.play(*st)
            else:
                self.play(st)
        used = self.renderer.time - start
        target = s["dur"] + self.PAD
        # in skip/dry-run mode (the VPS lint) the clock does not advance, so also check
        # the time the animations ask for; a full render then cannot overrun either
        if max(used, planned) > target + 0.05:
            print(f"OVERRUN {self.SID}[{k}] animations {max(used, planned):.2f}s > audio {target:.2f}s")
        elif target - used > 0.01:
            self.wait(target - used)
        if LINT:
            self._lint(k)

    # ---- layout lint (LAYOUT_LINT=1, used by `python video.py lint <id>`) ----
    def _lint(self, k):
        """After sentence k, report what a human would catch on a contact sheet:
        text off-frame, content in the subtitle band, and overlapping text."""
        texts, seen = [], set()
        for top in self.mobjects:
            if top is self._sub:
                continue
            fam = top.get_family()
            if top.get_bottom()[1] < CONTENT_BOTTOM - 0.05 and _visible(top):
                self._lint_msg(k, "SUBTITLE-ZONE", top, f"bottom y={top.get_bottom()[1]:.2f}")
            for m in fam:
                if id(m) in seen or not isinstance(m, _TEXT_TYPES) or not _visible(m):
                    continue
                for sub in m.get_family():
                    seen.add(id(sub))
                # a Paragraph (also every Code panel) is checked line by line, so a
                # label beside a short code line is not an "overlap" with the block
                parts = list(m.submobjects) if isinstance(m, Paragraph) else [m]
                for p in parts:
                    if p.width < 1e-3 or not _visible(p):
                        continue
                    l, r = p.get_left()[0], p.get_right()[0]
                    b, t = p.get_bottom()[1], p.get_top()[1]
                    if l < -FRAME_X or r > FRAME_X or t > FRAME_Y:
                        self._lint_msg(k, "OFF-FRAME", m, f"x {l:.2f}..{r:.2f} top {t:.2f}")
                    texts.append((p if p is m else m, l, r, b, t))
        for i in range(len(texts)):
            a, al, ar, ab, at = texts[i]
            for j in range(i + 1, len(texts)):
                c, cl, cr, cb, ct = texts[j]
                w = min(ar, cr) - max(al, cl)
                h = min(at, ct) - max(ab, cb)
                if w <= 0 or h <= 0:
                    continue
                small = min((ar - al) * (at - ab), (cr - cl) * (ct - cb))
                if small > 0 and w * h > 0.25 * small:
                    self._lint_msg(k, "TEXT-OVERLAP", a, f"with '{_snip(c)}'")

    def _lint_msg(self, k, kind, m, detail):
        print(f"LAYOUT {self.SID}[{k}] {kind}: '{_snip(m)}' {detail}", flush=True)


def _anim_time(a):
    """Duration Manim will give one animation (or an .animate builder)."""
    rt = getattr(a, "run_time", None)
    if rt is None:                                    # mob.animate... builder
        rt = getattr(a, "anim_args", {}).get("run_time", 1.0)     # Manim's default run_time
    return float(rt)


def _step_time(st):
    """Seconds one L() step takes: number = wait, list = parallel (longest), else one play."""
    if isinstance(st, (int, float)):
        return float(st)
    if isinstance(st, (list, tuple)):
        return max((_anim_time(a) for a in st), default=0.0)
    return _anim_time(st)


LINT = os.environ.get("LAYOUT_LINT") == "1"
FRAME_X, FRAME_Y, CONTENT_BOTTOM = 7.11, 4.0, -2.6
_TEXT_TYPES = (Text, MarkupText, Paragraph)


def _visible(m):
    try:
        return max(m.get_fill_opacity(), m.get_stroke_opacity()) > 0.05
    except Exception:  # noqa: BLE001
        return True


def _snip(m):
    s = getattr(m, "text", None) or getattr(m, "original_text", None) or type(m).__name__
    s = " ".join(str(s).split())
    return s[:40] + ("..." if len(s) > 40 else "")
