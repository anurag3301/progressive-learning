"""rust04 scenes. Terminal text is copied from demo/out.txt (demo/run.sh on a small VPS:
Ubuntu 24.04, rustc 1.75, x86-64). Panels showing part of the output say so. The
thiserror/anyhow code is hand-written and was not compiled (the VPS builds offline)."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, GrowArrow, GrowFromEdge, Indicate,
    LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, arrow, box, chip, code, hl, term,
    title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, rustc 1.75)"
TOP, BOT = 2.55, -2.5


def fit(g, top=TOP, bottom=BOT, w=13.2):
    """Scale g to fit between the title and the subtitle zone, centred on x = 0."""
    s = min(1.0, w / g.width, (top - bottom) / g.height)
    if s < 1:
        g.scale(s)
    g.move_to([0, top - g.height / 2, 0])
    return g


def rs(lines, size=19, head="example (hand-written)"):
    return code(lines, size, head=head, language="rust")


def reveal(tm, upto=0):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def swap(b, new):
    return Transform(b, new)


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  RUST  ·  04", 20, BLUE, weight="BOLD")
        big = T("Error handling", 64, weight="BOLD")
        card = VGroup(kick, big).arrange(DOWN, buff=0.3)
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6).next_to(card, DOWN, buff=0.3)
        prev = chip("rust03: enums, match, Option", DIM, 20).next_to(bar, DOWN, buff=0.4)
        res = T("enum Result<T, E> { Ok(T), Err(E) }", 30, GREEN, mono=True).next_to(prev, DOWN, buff=0.35)
        t1 = VGroup(*[chip(s, PURPLE, 20) for s in ("match + helpers", "unwrap", "the ? operator")]).arrange(RIGHT, buff=0.25)
        t1.next_to(res, DOWN, buff=0.35)
        t2 = VGroup(*[chip(s, YELLOW, 20) for s in ("a config parser", "Box<dyn Error>", "thiserror + anyhow")]).arrange(RIGHT, buff=0.25)
        t2.next_to(t1, DOWN, buff=0.2)
        env = T("small VPS  ·  Ubuntu 24.04  ·  rustc 1.75  ·  std only  ·  all output is real", 20, GREEN)
        env.next_to(t2, DOWN, buff=0.35)
        fit(VGroup(card, bar, prev, res, t1, t2, env), top=3.4)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.2)], [GrowFromEdge(bar, LEFT), FadeIn(prev)])
        self.L(1, FadeIn(res, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t1], lag_ratio=0.3, run_time=1.5))
        self.L(3, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in t2], lag_ratio=0.3, run_time=1.5))
        self.L(4, FadeIn(env, shift=UP * 0.2))


# ---------------------------------------------------------------- two kinds
class TwoKinds(Sec):
    SID = "two_kinds"

    def body(self):
        t = title("Two kinds of failure")
        bug = box("bugs: panic!", 5.6, 1.6, RED, size=26, sub="index out of bounds, broken invariant\nunwind or abort, not meant to be recovered", subsize=17)
        exp = box("expected failures: Result", 5.6, 1.6, GREEN, size=26, sub="missing file, bad number in a config\na value, written in the return type", subsize=17)
        row = VGroup(bug, exp).arrange(RIGHT, buff=0.5)
        noex = chip("no exceptions: nothing is thrown past an unsuspecting caller", YELLOW, 20)
        cmp_ = VGroup(code(["int fd = open(path, O_RDONLY);   // -1 and errno, easy to ignore"], 18, head="C", language="c"),
                      code(["Config load(const std::string& path);   // may throw: not visible"], 18, head="C++"))
        cmp_.arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        fit(VGroup(row, noex, cmp_).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, 0.2)
        self.L(1, FadeIn(bug, shift=UP * 0.2))
        self.L(2, FadeIn(exp, shift=UP * 0.2))
        self.L(3, FadeIn(noex, shift=UP * 0.2))
        self.L(4, FadeIn(cmp_[0], shift=UP * 0.2))
        self.L(5, FadeIn(cmp_[1], shift=UP * 0.2))


# ---------------------------------------------------------------- Result
B1_OUT = ["$ rustc --edition 2021 basics.rs -o basics && ./basics      # first 4 lines",
          "Ok(8080)",
          "Err(ParseIntError { kind: PosOverflow })",
          "Err(ParseIntError { kind: InvalidDigit })",
          "Err(ParseIntError { kind: Empty })"]


class ResultType(Sec):
    SID = "result_type"

    def body(self):
        t = title("Result<T, E>")
        en = rs(["pub enum Result<T, E> {",
                 "    Ok(T),",
                 "    Err(E),",
                 "}"], 20, head="std (core::result), simplified")
        c = rs(['println!("{:?}", "8080".parse::<u16>());',
                'println!("{:?}", "80800".parse::<u16>());',
                'println!("{:?}", "eighty".parse::<u16>());',
                'println!("{:?}", "".parse::<u16>());'], 19, head="demo/basics.rs (excerpt)")
        sig = T("str::parse::<u16>()  ->  Result<u16, ParseIntError>", 22, YELLOW, mono=True)
        tm = term(B1_OUT, 19, head=ENV)
        top = VGroup(en, c).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        fit(VGroup(top, sig, tm).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(en, shift=UP * 0.2))
        self.L(1, Create(hl(en.lines[0], YELLOW)))
        self.L(2, FadeIn(c, shift=UP * 0.2), FadeIn(sig))
        self.L(3, FadeIn(tm), show(tm, 1, 2))
        self.L(4, show(tm, 2, 3), Create(hl(tm.lines[2], RED)))
        self.L(5, show(tm, 3, 5))


# ---------------------------------------------------------------- handling
HD_SRC = ['match "80800".parse::<u16>() {',
          '    Ok(port) => println!("port {port}"),',
          '    Err(e) => println!("error: {e}"),          // Display, for humans',
          "}",
          'let port = "eighty".parse::<u16>().unwrap_or(80);',
          'println!("unwrap_or(80) -> {port}");']
HD_OUT = ["$ ./basics      # lines 5 and 6",
          "error: number too large to fit in target type",
          "unwrap_or(80) -> 80"]


class Handling(Sec):
    SID = "handling"

    def body(self):
        t = title("Handling a Result")
        c = rs(HD_SRC, 19, head="demo/basics.rs (excerpt)")
        tm = term(HD_OUT, 19, head=ENV)
        fam = VGroup(*[chip(s, PURPLE, 18) for s in ("map", "map_err", "and_then", "ok_or", "unwrap_or_else", "unwrap_or_default")]).arrange(RIGHT, buff=0.15)
        nm = T("each one is a short match inside std", 20, DIM)
        fit(VGroup(c, tm, fam, nm).arrange(DOWN, buff=0.28))
        reveal(tm, 1)
        self.add(t)
        b = hl(VGroup(*c.lines[0:4]))
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, FadeIn(tm), show(tm, 1, 2), swap(b, VGroup(hl(c.lines[2], GREEN), hl(tm.lines[1], GREEN))))
        dbg = chip('{:?} = Debug, for programmers', BLUE, 18).next_to(tm, RIGHT, buff=0.3)
        if dbg.get_right()[0] > 6.9:
            dbg.next_to(tm, DOWN, buff=0.1).align_to(tm, RIGHT)
        self.L(2, FadeIn(dbg))
        self.L(3, FadeOut(dbg), show(tm, 2, 3), swap(b, VGroup(hl(c.lines[4], YELLOW), hl(tm.lines[2], YELLOW))))
        self.L(4, FadeOut(b), LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in fam], lag_ratio=0.2, run_time=1.5))
        self.L(5, FadeIn(nm))


# ---------------------------------------------------------------- unwrap
UW_OUT = ["$ ./basics; echo \"exit code $?\"      # last lines",
          "thread 'main' panicked at basics.rs:25:34:",
          "called `Result::unwrap()` on an `Err` value: ParseIntError { kind: PosOverflow }",
          "note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace",
          "exit code 101"]


class UnwrapPanic(Sec):
    SID = "unwrap_panic"

    def body(self):
        t = title("unwrap: the value, or a panic")
        c = rs(['let p: u16 = "80800".parse().unwrap();       // panics: Err is not a u16'], 19, head="demo/basics.rs:25")
        tm = term(UW_OUT, 18, head=ENV)
        ex = rs(['let p: u16 = text.parse().expect("port must be a number 0..65535");'], 19)
        ok = VGroup(chip("fine: tests, prototypes, truly impossible errors", GREEN, 20),
                    chip("not fine: user input, like a config file", RED, 20)).arrange(RIGHT, buff=0.3)
        fit(VGroup(c, tm, ex, ok).arrange(DOWN, buff=0.28))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, FadeIn(tm))
        b = hl(VGroup(*tm.lines[1:3]), RED)
        self.L(2, show(tm, 1, 4), Create(b))
        self.L(3, show(tm, 4, 5), swap(b, hl(tm.lines[4], RED)))
        self.L(4, FadeOut(b), FadeIn(ex, shift=UP * 0.2))
        self.L(5, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in ok], lag_ratio=0.5, run_time=1.5))


# ---------------------------------------------------------------- must_use
MU_OUT = ["$ rustc --edition 2021 mustuse.rs -o mustuse",
          "warning: unused `Result` that must be used",
          " --> mustuse.rs:7:5",
          "  |",
          "7 |     save();                 // warning: unused `Result` that must be used",
          "  |     ^^^^^^",
          "  |",
          "  = note: this `Result` may be an `Err` variant, which should be handled",
          "  = note: `#[warn(unused_must_use)]` on by default"]


class MustUse(Sec):
    SID = "must_use"

    def body(self):
        t = title("Ignoring a Result")
        c = rs(["fn save() -> Result<(), String> {",
                '    Err("disk full".to_string())',
                "}",
                "fn main() {",
                "    save();                 // warning: unused `Result` that must be used",
                "    let _ = save();         // explicitly ignored: no warning",
                "}"], 19, head="demo/mustuse.rs")
        tm = term(MU_OUT, 18, head=ENV)
        fit(VGroup(c, tm).arrange(DOWN, buff=0.28))
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c))
        b = hl(c.lines[4], YELLOW)
        self.L(1, Create(b))
        self.L(2, FadeIn(tm), show(tm, 0, 9), swap(b, hl(VGroup(tm.lines[1], tm.lines[7]), YELLOW)))
        self.L(3, swap(b, hl(tm.lines[8], BLUE)))
        self.L(4, swap(b, hl(c.lines[5], GREEN)))


# ---------------------------------------------------------------- sizes
SZ_OUT = ["$ ./basics      # the size lines",
          "size_of Result<u16, ParseIntError>      = 4",
          "size_of Result<u64, std::io::Error>     = 16",
          "size_of std::io::Error                  = 8",
          "size_of Box<dyn Error>                  = 16",
          "size_of Result<(), Box<dyn Error>>      = 16"]


class Sizes(Sec):
    SID = "sizes"

    def body(self):
        t = title("What a Result costs")
        tm = term(SZ_OUT, 21, head=ENV)
        fat = VGroup(box("data ptr", 2.2, 0.7, BLUE, size=20), box("vtable ptr", 2.2, 0.7, PURPLE, size=20)).arrange(RIGHT, buff=0)
        fl = T("Box<dyn Error>: a fat pointer", 20, DIM).next_to(fat, UP, buff=0.12)
        niche = chip("Ok(()) = null data pointer: no extra tag", GREEN, 20)
        right = VGroup(VGroup(fl, fat), niche).arrange(DOWN, buff=0.3)
        cost = chip("no unwinding tables: a tag check after each call, happy path too", YELLOW, 20)
        fit(VGroup(VGroup(tm, right).arrange(RIGHT, buff=0.5), cost).arrange(DOWN, buff=0.4))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm))
        b = hl(tm.lines[1], GREEN)
        self.L(1, show(tm, 1, 2), Create(b))
        self.L(2, show(tm, 2, 4), swap(b, hl(VGroup(*tm.lines[2:4]), BLUE)))
        self.L(3, show(tm, 4, 5), swap(b, hl(tm.lines[4], PURPLE)), FadeIn(fl), FadeIn(fat))
        self.L(4, show(tm, 5, 6), swap(b, hl(tm.lines[5], GREEN)), FadeIn(niche, shift=UP * 0.2))
        self.L(5, FadeOut(b), FadeIn(cost, shift=UP * 0.2))


# ---------------------------------------------------------------- ?
class Question(Sec):
    SID = "question"

    def body(self):
        t = title("The ? operator")
        a = rs(["let text = fs::read_to_string(path)?;"], 21, head="you write")
        b = rs(["let text = match fs::read_to_string(path) {",
                "    Ok(v) => v,",
                "    Err(e) => return Err(From::from(e)),",
                "};"], 21, head="roughly what it means (simplified)")
        opt = rs(["let (key, value) = line.split_once('=')?;   // in a fn returning Option"], 19)
        note = chip("an early return, visible at every exit point", GREEN, 20)
        only = chip("only in fns returning Result, Option (or another Try type)", BLUE, 20)
        fit(VGroup(a, b, opt, VGroup(note, only).arrange(RIGHT, buff=0.3)).arrange(DOWN, buff=0.28))
        self.add(t)
        self.L(0, FadeIn(a, shift=UP * 0.2))
        self.L(1, FadeIn(b, shift=UP * 0.2), Create(hl(b.lines[1], GREEN)))
        h2 = hl(b.lines[2], RED)
        self.L(2, Create(h2))
        self.L(3, Indicate(b.lines[2], color=YELLOW))
        self.L(4, FadeIn(opt, shift=UP * 0.2))
        self.L(5, FadeIn(note, shift=UP * 0.2))
        self.L(6, FadeIn(only, shift=UP * 0.2))


# ---------------------------------------------------------------- config intro
class ConfigIntro(Sec):
    SID = "config_intro"

    def body(self):
        t = title("Running example: a config parser")
        f = code(["# server config", "name = demo", "port = 8080", "workers = 4", "verbose = true"],
                 22, head="demo/good.conf", language="ini")
        s = rs(["#[derive(Debug)]",
                "struct Config {",
                "    name: String,",
                "    port: u16,",
                "    workers: u32,     // default 1",
                "    verbose: bool,",
                "}"], 21, head="demo/config.rs (excerpt)")
        row = VGroup(f, s).arrange(RIGHT, buff=0.6, aligned_edge=UP)
        sig = T("fn load(path: &str) -> Result<Config, ConfigError>", 22, YELLOW, mono=True)
        bad = VGroup(*[chip(x, RED, 18) for x in ("no file", "no '='", "80800", "unknown key", "missing key")]).arrange(RIGHT, buff=0.2)
        fit(VGroup(row, sig, bad).arrange(DOWN, buff=0.35))
        self.add(t)
        self.L(0, FadeIn(f, shift=UP * 0.2))
        self.L(1, Create(hl(VGroup(*f.lines[1:5]), BLUE)))
        self.L(2, FadeIn(s, shift=UP * 0.2))
        self.L(3, FadeIn(sig, shift=UP * 0.2))
        self.L(4, LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in bad], lag_ratio=0.25, run_time=2.0))


# ---------------------------------------------------------------- error enum
EE_SRC = ["#[derive(Debug)]",
          "enum ConfigError {",
          "    Io { path: String, source: io::Error },",
          "    Syntax { line: usize, text: String },",
          "    BadNumber { line: usize, key: String, source: ParseIntError },",
          "    BadBool { line: usize, source: ParseBoolError },",
          "    UnknownKey { line: usize, key: String },",
          "    Missing(&'static str),",
          "}"]


class ErrorEnum(Sec):
    SID = "error_enum"

    def body(self):
        t = title("An error type is an enum")
        c = rs(EE_SRC, 21, head="demo/config.rs (excerpt)")
        m = rs(["match load(path) {",
                "    Err(ConfigError::Io { .. }) => use_defaults(),",
                "    Err(e) => return Err(e),",
                "    Ok(cfg) => cfg,",
                "}"], 19)
        fit(VGroup(c, m).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[2:4]))
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[4:6]), PURPLE)))
        self.L(3, swap(b, hl(VGroup(*c.lines[6:8]), BLUE)))
        self.L(4, swap(b, hl(c.lines[4], GREEN)))
        self.L(5, FadeOut(b), FadeIn(m, shift=UP * 0.2))


# ---------------------------------------------------------------- Display + source
DS_SRC = ["impl fmt::Display for ConfigError {",
          "    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {",
          "        match self {",
          '            ConfigError::BadNumber { line, key, .. } => write!(f, "line {line}: bad number for {key}"),',
          "            ...",
          "impl Error for ConfigError {",
          "    fn source(&self) -> Option<&(dyn Error + 'static)> {",
          "        match self {",
          "            ConfigError::Io { source, .. } => Some(source),",
          "            ConfigError::BadNumber { source, .. } => Some(source),",
          "            ...",
          "fn report(e: &dyn Error) {",
          '    eprintln!("error: {e}");',
          "    let mut cur = e.source();",
          "    while let Some(cause) = cur {",
          '        eprintln!("  caused by: {cause}");',
          "        cur = cause.source();"]


class DisplaySource(Sec):
    SID = "display_source"

    def body(self):
        t = title("Display, Error and source()")
        c = rs(DS_SRC, 18, head="demo/config.rs (excerpts, closing braces omitted)")
        chain = VGroup(chip("line 3: bad number for port", YELLOW, 18), chip("number too large ...", RED, 18)).arrange(RIGHT, buff=0.6)
        fit(VGroup(c, chain).arrange(DOWN, buff=0.25))
        ar = arrow(chain[0], chain[1], color=DIM)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:4]), YELLOW)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[5:7]), BLUE)))
        self.L(3, swap(b, hl(VGroup(*c.lines[8:10]), RED)))
        self.L(4, FadeIn(chain[0]), GrowArrow(ar), FadeIn(chain[1]))
        self.L(5, swap(b, hl(VGroup(*c.lines[11:17]), GREEN)))


# ---------------------------------------------------------------- parser
PS_SRC = ["for (i, raw) in text.lines().enumerate() {",
          "    let line = i + 1;",
          "    let s = raw.trim();",
          "    if s.is_empty() || s.starts_with('#') { continue; }",
          "    let (key, value) = s",
          "        .split_once('=')",
          "        .ok_or_else(|| ConfigError::Syntax { line, text: s.to_string() })?;",
          "    let bad = |source| ConfigError::BadNumber { line, key: key.to_string(), source };",
          "    match key {",
          '        "port" => port = Some(value.parse::<u16>().map_err(bad)?),',
          "        ...",
          "        _ => return Err(ConfigError::UnknownKey { line, key: key.to_string() }),",
          "    }",
          "}",
          'Ok(Config { name: name.ok_or(ConfigError::Missing("name"))?, ...,',
          "            workers: workers.unwrap_or(1), verbose })",
          "...",
          "let text = fs::read_to_string(path)",
          "    .map_err(|source| ConfigError::Io { path: path.to_string(), source })?;"]


class Parser(Sec):
    SID = "parser"

    def body(self):
        t = title("The parser: every exit is marked")
        c = fit(rs(PS_SRC, 18, head="demo/config.rs: parse() and load() (simplified excerpt)"))
        self.add(t)
        b = hl(VGroup(*c.lines[0:4]))
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(VGroup(*c.lines[4:7]), YELLOW)))
        self.L(2, swap(b, hl(VGroup(c.lines[7], c.lines[9]), PURPLE)))
        self.L(3, swap(b, hl(c.lines[11], RED)))
        self.L(4, swap(b, hl(VGroup(*c.lines[14:16]), BLUE)))
        self.L(5, swap(b, hl(VGroup(*c.lines[17:19]), GREEN)))
        marks = VGroup(*[hl(c.lines[i], RED, buff=0.03) for i in (6, 9, 11, 14, 18)])
        self.L(6, FadeOut(b), LaggedStart(*[Create(m) for m in marks], lag_ratio=0.2, run_time=1.5))


# ---------------------------------------------------------------- config runs
CR_OUT = ["$ ./config good.conf",
          'Config { name: "demo", port: 8080, workers: 4, verbose: true }',
          "demo listens on 8080 with 4 workers",
          "verbose logging on",
          "exit code 0",
          "$ ./config nosuch.conf",
          "error: cannot read nosuch.conf",
          "  caused by: No such file or directory (os error 2)",
          "$ ./config bad_port.conf",
          "error: line 3: bad number for port",
          "  caused by: number too large to fit in target type"]
CR2_OUT = ["$ ./config bad_line.conf",
           'error: line 3: expected key = value, got "port 8080"',
           "$ ./config unknown.conf",
           'error: line 3: unknown key "colour"',
           "$ ./config no_port.conf",
           "error: line 2: bad value for verbose",
           "  caused by: provided string was not `true` or `false`",
           "$ ./config no_port.conf      # after fixing verbose = true",
           'error: missing key "port"',
           "exit code 2"]


class ConfigRuns(Sec):
    SID = "config_runs"

    def body(self):
        t = title("The parser, fed six files")
        a = fit(term(CR_OUT, 19, head=ENV + "  (exit codes of failures omitted: all 2)"))
        b2 = fit(term(CR2_OUT, 19, head=ENV + "  (exit codes omitted except the last)"))
        reveal(a, 1)
        reveal(b2, 0)
        self.add(t)
        b = hl(VGroup(*a.lines[1:5]), GREEN)
        self.L(0, FadeIn(a), show(a, 1, 5), Create(b))
        self.L(1, show(a, 5, 8), swap(b, hl(VGroup(*a.lines[6:8]), RED)))
        self.L(2, show(a, 8, 11), swap(b, hl(VGroup(*a.lines[9:11]), RED)))
        self.L(3, [FadeOut(a), FadeOut(b), FadeIn(b2)], show(b2, 0, 4))
        h = hl(VGroup(*b2.lines[5:7]), YELLOW)
        self.L(4, show(b2, 4, 7), Create(h))
        self.L(5, show(b2, 7, 9), swap(h, hl(b2.lines[8], RED)))
        self.L(6, show(b2, 9, 10), swap(h, hl(b2.lines[9], BLUE)))


# ---------------------------------------------------------------- Box<dyn Error>
DY_SRC = ["fn read_port(path: &str) -> Result<u16, Box<dyn Error>> {",
          "    let text = fs::read_to_string(path)?; // io::Error -> Box<dyn Error>",
          "    let line = text",
          "        .lines()",
          '        .find(|l| l.trim_start().starts_with("port"))',
          '        .ok_or("no port line")?; // &str -> Box<dyn Error>',
          "    let value = line.split_once('=').ok_or(\"no '=' after port\")?.1.trim();",
          "    Ok(value.parse::<u16>()?) // ParseIntError -> Box<dyn Error>",
          "}",
          "fn main() -> Result<(), Box<dyn Error>> {",
          "    let port = read_port(&path)?;     // path from argv, default good.conf",
          '    println!("port = {port}");',
          "    Ok(())",
          "}"]


class DynError(Sec):
    SID = "dyn_error"

    def body(self):
        t = title("The quick way: Box<dyn Error>")
        c = fit(rs(DY_SRC, 19, head="demo/dynerr.rs (one line simplified)"))
        self.add(t)
        b = hl(c.lines[0])
        self.L(0, FadeIn(c, shift=UP * 0.2))
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[1], GREEN)))
        self.L(3, swap(b, hl(c.lines[5], YELLOW)))
        self.L(4, swap(b, hl(c.lines[7], PURPLE)))
        self.L(5, swap(b, hl(VGroup(*c.lines[9:11]), BLUE)))


DR_OUT = ["$ ./dynerr good.conf",
          "port = 8080",
          "exit code 0",
          "$ ./dynerr nosuch.conf",
          'Error: Os { code: 2, kind: NotFound, message: "No such file or directory" }',
          "exit code 1",
          "$ ./dynerr bad_port.conf",
          "Error: ParseIntError { kind: PosOverflow }",
          "exit code 1"]


class DynRuns(Sec):
    SID = "dyn_runs"

    def body(self):
        t = title("What main prints for an Err")
        tm = term(DR_OUT, 20, head=ENV)
        lost = VGroup(chip("which file?", RED, 20), chip("which line?", RED, 20), chip("Debug, not Display", RED, 20)).arrange(RIGHT, buff=0.3)
        dc = chip("matching means downcast_ref::<T>() for every possible T", YELLOW, 20)
        fit(VGroup(tm, lost, dc).arrange(DOWN, buff=0.3))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 1, 3))
        b = hl(tm.lines[4], RED)
        self.L(1, show(tm, 3, 6), Create(b))
        self.L(2, show(tm, 6, 9), swap(b, VGroup(hl(tm.lines[7], RED), hl(tm.lines[5], BLUE), hl(tm.lines[8], BLUE))))
        self.L(3, FadeOut(b), LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in lost], lag_ratio=0.3, run_time=1.5))
        self.L(4, FadeIn(dc, shift=UP * 0.2))


# ---------------------------------------------------------------- context
CX_SRC = ["struct WithContext { msg: String, source: BoxError }",
          "trait Context<T> {",
          "    fn context(self, msg: impl Into<String>) -> Result<T, BoxError>;",
          "}",
          "impl<T, E: Into<BoxError>> Context<T> for Result<T, E> {",
          "    fn context(self, msg: impl Into<String>) -> Result<T, BoxError> {",
          "        self.map_err(|e| Box::new(WithContext { msg: msg.into(), source: e.into() }) as BoxError)",
          "    }",
          "}",
          "...",
          'let text = fs::read_to_string(path).context(format!("reading {path}"))?;',
          'value.parse::<u16>().context(format!("parsing port value {value:?}"))',
          "...",
          'match read_port(&path).context("loading the server config") {']
CX_OUT = ["$ ./context nosuch.conf",
          "Error: loading the server config",
          " ",
          "Caused by:",
          "    0: reading nosuch.conf",
          "    1: No such file or directory (os error 2)",
          "$ ./context bad_port.conf      # exit code 1 both times",
          "Error: loading the server config",
          " ",
          "Caused by:",
          '    0: parsing port value "80800"',
          "    1: number too large to fit in target type"]


class Context(Sec):
    SID = "context"

    def body(self):
        t = title("Adding context (anyhow style, hand-written)")
        c = fit(rs(CX_SRC, 18, head="demo/context.rs (excerpt; an imitation of anyhow's Context)"))
        tm = fit(term(CX_OUT, 20, head=ENV))
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[1:9]), PURPLE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(c.lines[0], c.lines[6]), YELLOW)))
        self.L(3, swap(b, hl(VGroup(c.lines[10], c.lines[11], c.lines[13]), GREEN)))
        self.L(4, [FadeOut(c), FadeOut(b), FadeIn(tm)], show(tm, 1, 6))
        self.L(5, show(tm, 6, 12), Create(hl(VGroup(*tm.lines[10:12]), RED)))


# ---------------------------------------------------------------- crates
TE_SRC = ["#[derive(Debug, thiserror::Error)]",
          "enum ConfigError {",
          '    #[error("cannot read {path}")]',
          "    Io { path: String, source: io::Error },",
          '    #[error("line {line}: bad number for {key}")]',
          "    BadNumber { line: usize, key: String, source: ParseIntError },",
          '    #[error("missing key {0:?}")]',
          "    Missing(&'static str),",
          "}"]
AH_SRC = ["fn main() -> anyhow::Result<()> {",
          '    let text = fs::read_to_string(&path).with_context(|| format!("reading {path}"))?;',
          '    if text.is_empty() { anyhow::bail!("{path} is empty"); }',
          "    ...",
          "}"]


class Crates(Sec):
    SID = "crates"

    def body(self):
        t = title("thiserror and anyhow")
        warn = chip("hand-written from the crates' docs, not compiled here (offline VPS)", DIM, 18)
        te = rs(TE_SRC, 19, head="example (hand-written): ConfigError with thiserror")
        ah = rs(AH_SRC, 19, head="example (hand-written): an application with anyhow")
        narrow = chip("anyhow::Error: one word (docs); Box<dyn Error>: two", BLUE, 20)
        rule = chip("libraries: typed errors (thiserror) · applications: anyhow + context", GREEN, 20)
        g1 = fit(VGroup(warn, te).arrange(DOWN, buff=0.25))
        g2 = fit(VGroup(ah, narrow, rule).arrange(DOWN, buff=0.3))
        self.add(t)
        self.L(0, FadeIn(warn))
        self.L(1, FadeIn(te, shift=UP * 0.2), Create(hl(VGroup(te.lines[2], te.lines[4], te.lines[6]), YELLOW)))
        self.L(2, Indicate(te.lines[0], color=GREEN))
        self.L(3, Indicate(te.lines[3], color=PURPLE))
        self.L(4, [FadeOut(g1)], FadeIn(ah, shift=UP * 0.2))
        self.L(5, FadeIn(narrow, shift=UP * 0.2))
        self.L(6, FadeIn(rule, shift=UP * 0.2))


# ---------------------------------------------------------------- C++ comparison
class CppCompare(Sec):
    SID = "cpp_compare"

    def body(self):
        t = title("Compared with C++")
        rows = [("exceptions", "no checks on the happy path; invisible in signatures", RED),
                ("error codes", "visible, but easy to ignore (unless [[nodiscard]])", YELLOW),
                ("std::expected (C++23)", "close to Result; propagation stays manual", GREEN),
                ("Rust Result + ?", "visible, must be handled, short to propagate", BLUE)]
        g = VGroup()
        for n, d, col in rows:
            r = VGroup(box(n, 4.2, 0.75, col, size=21), T(d, 21, FG))
            r[1].next_to(r[0], RIGHT, buff=0.35)
            g.add(r)
        g.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        nx = chip("C++ track: cpp21 exceptions, cpp22 errors without exceptions", PURPLE, 20)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.4))
        self.add(t)
        self.L(0, FadeIn(g[3], shift=RIGHT * 0.2))
        self.L(1, FadeIn(g[0], shift=RIGHT * 0.2))
        self.L(2, FadeIn(g[1], shift=RIGHT * 0.2))
        self.L(3, FadeIn(g[2], shift=RIGHT * 0.2))
        self.L(4, FadeIn(nx, shift=UP * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        rows = [("Result", "bugs panic; expected failures are Ok or Err", BLUE),
                ("handling", "match, unwrap_or, map_err; unwrap panics (exit 101)", YELLOW),
                ("?", "early return on Err, converted with From", GREEN),
                ("own error", "enum + Display + Error, causes via source()", PURPLE),
                ("crates", "Box<dyn Error> quick; thiserror + anyhow", RED)]
        g = VGroup()
        for n, d, col in rows:
            r = VGroup(box(n, 2.4, 0.7, col, size=22), T(d, 22, FG))
            r[1].next_to(r[0], RIGHT, buff=0.4)
            g.add(r)
        g.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        nx = chip("Next  ·  rust05: traits and generics", BLUE, 22)
        fit(VGroup(g, nx).arrange(DOWN, buff=0.4))
        self.add(t)
        for k in range(5):
            self.L(k, FadeIn(g[k], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nx, shift=UP * 0.2))
