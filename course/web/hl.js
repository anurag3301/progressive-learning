// Small syntax highlighter for the code slides: no dependencies, no build step.
// highlight(code, lang) -> HTML (escaped) with <span class="t-..."> tokens.
// Languages: c/cpp, rust, python, sh, asm (AT&T, objdump), and "output", which marks
// compiler diagnostics, valgrind prefixes and shell prompts inside program output.
(() => {
  const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const words = (s) => new Set(s.split(/\s+/).filter(Boolean));

  const C_KW = words(`alignas alignof asm break case catch class co_await co_return co_yield concept const consteval
    constexpr constinit const_cast continue decltype default delete do dynamic_cast else enum explicit export extern
    false final for friend goto if inline mutable namespace new noexcept nullptr operator override private protected
    public register reinterpret_cast requires return sizeof static static_assert static_cast struct switch template
    this thread_local throw true try typedef typeid typename union using virtual volatile while restrict _Thread_local
    _Static_assert _Noreturn _Alignas _Atomic`);
  const C_TY = words(`void bool char char8_t char16_t char32_t wchar_t short int long float double signed unsigned auto
    size_t ssize_t ptrdiff_t intptr_t uintptr_t off_t pid_t int8_t int16_t int32_t int64_t uint8_t uint16_t uint32_t
    uint64_t FILE std string string_view vector array map unordered_map set unique_ptr shared_ptr weak_ptr optional
    variant span thread mutex atomic pair tuple function`);
  const RS_KW = words(`as async await break const continue crate dyn else enum extern false fn for if impl in let loop
    match mod move mut pub ref return self Self static struct super trait true type unsafe use where while`);
  const RS_TY = words(`i8 i16 i32 i64 i128 isize u8 u16 u32 u64 u128 usize f32 f64 bool char str String Vec Option
    Result Box Rc Arc RefCell Cell HashMap HashSet Some None Ok Err`);
  const PY_KW = words(`and as assert async await break class continue def del elif else except False finally for from
    global if import in is lambda None nonlocal not or pass raise return True try while with yield`);
  const PY_TY = words(`int float str bytes bool list dict set tuple object len print range open self`);

  // identifier classifier shared by the C-like languages
  const ident = (kw, ty, macro) => [/[A-Za-z_]\w*/y, (m, src, end) => {
    if (kw.has(m)) return "kw";
    if (ty.has(m)) return "ty";
    if (macro && src[end] === "!" && src[end + 1] !== "=") return "mac";
    if (/^[A-Z][a-z0-9]\w*$/.test(m)) return "ty";
    const start = end - m.length;
    // "Type name(\"x\")" declares a variable; "name(...)" otherwise is a call or a function
    if (/^\s*\(/.test(src.slice(end, end + 40)) &&
        !(/^\s*\(\s*["'\d{]/.test(src.slice(end, end + 40)) && /[\w>*&]\s+$/.test(src.slice(Math.max(0, start - 40), start))
          && !/\b(?:return|new|throw|co_return)\s+$/.test(src.slice(Math.max(0, start - 40), start)))) return "fn";
    if (/^[A-Z][A-Z0-9_]{2,}$/.test(m)) return "con";
    return null;
  }];
  const NUM = [/(?:0[xX][\da-fA-F']+|0[bB][01']+|\d[\d']*\.?[\d']*(?:[eE][+-]?\d+)?)[uUlLfFzZ]*(?:_?[iu](?:8|16|32|64|128|size)|_?f(?:32|64))?\b/y, "num"];

  const LANGS = {
    c: [
      [/\/\/.*/y, "com"], [/\/\*[\s\S]*?(?:\*\/|$)/y, "com"],
      [/^[ \t]*#[ \t]*(?:include)[ \t]*(?:<[^>\n]*>|"[^"\n]*")?/my, "pre"],
      [/^[ \t]*#[ \t]*\w+/my, "pre"],
      [/(?:u8|[uUL])?R"([^(\s]*)\([\s\S]*?\)\1"/y, "str"],
      [/(?:u8|[uUL])?"(?:\\.|[^"\\\n])*"?/y, "str"], [/(?:u8|[uUL])?'(?:\\.|[^'\\\n])+'/y, "str"],
      NUM, ident(C_KW, C_TY, false),
    ],
    rust: [
      [/\/\/.*/y, "com"], [/\/\*[\s\S]*?(?:\*\/|$)/y, "com"], [/#!?\[[^\]\n]*\]/y, "pre"],
      [/b?r(#*)"[\s\S]*?"\1/y, "str"], [/b?"(?:\\.|[^"\\])*"?/y, "str"],
      [/b?'(?:\\.|[^'\\\n])'/y, "str"], [/'[A-Za-z_]\w*/y, "lt"],
      NUM, ident(RS_KW, RS_TY, true),
    ],
    python: [
      [/#.*/y, "com"], [/[rbfRBF]{0,2}("""|''')[\s\S]*?(?:\1|$)/y, "str"],
      [/[rbfRBF]{0,2}"(?:\\.|[^"\\\n])*"?/y, "str"], [/[rbfRBF]{0,2}'(?:\\.|[^'\\\n])*'?/y, "str"],
      [/@[\w.]+/y, "pre"], NUM, ident(PY_KW, PY_TY, false),
    ],
    sh: [
      [/(^|(?<=\s))#.*/my, "com"], [/'[^']*'?/y, "str"], [/"(?:\\.|[^"\\])*"?/y, "str"],
      [/\$(?:\{[^}]*\}|\w+|[?#@*$!0-9])/y, "var"],
      [/(?<![\w-])\d*(?:>>?|<)&?\d*(?![\w])/y, "op"],     // redirections: 2>&1, >/dev/null's ">", <
      // a command word: at line start, or after | & ; ( or a leading "$ " prompt
      [/(?:(?<=^|[|&;(]\s*)|(?<=^\$\s+))(?:sudo\s+)?(?:\.{0,2}\/)?[\w.+-][\w./+-]*/my, "fn"],
      [/(?<=\s)--?[\w-]+(?:=[^\s]*)?/y, "flag"], [/[|&;]+|[<>]+/y, "op"],
    ],
    asm: [
      [/#.*|\/\/.*|;.*/y, "com"], [/^\s*[\da-f]+:/my, "addr"], [/^[\da-f]{8,}\s+<[^>]*>:/my, "fn"],
      [/<[^>\n]*>/y, "fn"], [/%\w+/y, "ty"], [/\$-?(?:0x[\da-f]+|\d+)/iy, "num"],
      [/(?<=^\s*(?:[\da-f]+:\s*)?)[a-z][\w.]*/my, "kw"], [/-?0x[\da-f]+|\b\d+\b/iy, "num"],
    ],
  };
  const ALIAS = { cpp: "c", "c++": "c", cc: "c", h: "c", hpp: "c", rs: "rust", py: "python",
    bash: "sh", shell: "sh", console: "sh", zsh: "sh", s: "asm", nasm: "asm", objdump: "asm" };

  function tokenize(src, rules) {
    let out = "", i = 0, plain = "";
    const flush = () => { if (plain) { out += esc(plain); plain = ""; } };
    outer: while (i < src.length) {
      for (const [re, cls] of rules) {
        re.lastIndex = i;
        const m = re.exec(src);
        if (!m || m.index !== i || !m[0]) continue;
        const end = i + m[0].length;
        const c = typeof cls === "function" ? cls(m[0], src, end) : cls;
        flush();
        out += c ? `<span class="t-${c}">${esc(m[0])}</span>` : esc(m[0]);
        i = end;
        continue outer;
      }
      plain += src[i++];
    }
    flush();
    return out;
  }

  // program output: only mark what helps reading it, the rest stays plain
  function output(src) {
    return src.split("\n").map((line) => {
      let m;
      if ((m = line.match(/^(\$ )(.*)$/))) return `<span class="t-op">$ </span>${tokenize(m[2], LANGS.sh)}`;
      if ((m = line.match(/^([^\s:]+:\d+:\d+: |[^\s:]+: )(warning|error|fatal error|note)(:.*)$/)))
        return `<span class="t-loc">${esc(m[1])}</span><span class="t-${m[2] === "note" ? "note" : m[2] === "warning" ? "warn" : "err"}">${esc(m[2])}</span>${esc(m[3])}`;
      if ((m = line.match(/^(\s*\| )(\s*[\^~][\^~\s]*)$/))) return `<span class="t-com">${esc(m[1])}</span><span class="t-caret">${esc(m[2])}</span>`;
      if ((m = line.match(/^(\s*\d+ \| )(.*)$/))) return `<span class="t-com">${esc(m[1])}</span>${tokenize(m[2], LANGS.c)}`;
      if ((m = line.match(/^(\s+[\da-f]+: )(R_\w+)(\s+)(\S+)$/)))
        return `<span class="t-addr">${esc(m[1])}</span><span class="t-com">${m[2]}</span>${m[3]}<span class="t-fn">${esc(m[4])}</span>`;
      if (/^\s+[\da-f]+:\t/.test(line) || /^[\da-f]{8,} <.*>:$/.test(line)) return tokenize(line, LANGS.asm);
      if ((m = line.match(/^(==\d+==)(.*)$/))) {
        const rest = m[2].replace(/^(\s*)([A-Z][A-Z ]+:)/, "$1\u0000$2\u0001");
        const body = esc(rest).replace("\u0000", '<span class="t-kw">').replace("\u0001", "</span>")
          .replace(/(definitely lost|ERROR SUMMARY: [1-9]\d* errors?)/g, '<span class="t-err">$1</span>')
          .replace(/\(([\w./-]+:\d+)\)/g, '(<span class="t-loc">$1</span>)');
        return `<span class="t-com">${m[1]}</span>${body}`;
      }
      return esc(line);
    }).join("\n");
  }

  window.highlight = (code, lang) => {
    lang = (lang || "").toLowerCase();
    if (lang === "output" || lang === "text") return output(code);
    const rules = LANGS[ALIAS[lang] || lang];
    return rules ? tokenize(code, rules) : esc(code);
  };
})();
