"""Rewrite rules applied to narration before TTS (regex, replacement), in order.

Write sentences clean in script.py (RAII, C++, 0x7F) and add a rule here when
Piper mispronounces something. Subtitles show the original text.
"""
import re

WORDS = [
    # toolchain words (before the generic C++ / underscore rules); longer tokens first
    (r"\bld\.so\.preload\b", "L D dot so dot preload"),
    (r"\blibstdc\+\+", "lib standard C plus plus"),
    (r"\bc\+\+filt\b", "C plus plus filt"),
    (r"\bg\+\+", "G plus plus"),
    (r"_Z5greetPKc", "underscore Z, five, greet, P K C"),
    (r"__printf_chk", "print F check"),
    (r"\b_start\b", "underscore start"),
    (r"\bcc1plus\b", "C C one plus"),
    (r"\bcollect2\b", "collect two"),
    (r"\bld-linux\b", "L D Linux"),
    (r"\bldd\b", "L D D"),
    (r"\bld\b", "L D"),
    (r"\bnm\b", "N M"),
    (r"\bobjdump\b", "obj dump"),
    (r"\blibc\b", "lib C"),
    (r"\blibgcc\b", "lib G C C"),
    (r"\bGCC\b", "G C C"),
    (r"\bScrt1\b", "S C R T one"),
    (r"\bcrti\b", "C R T I"),
    (r"\bcrtbegin\b", "C R T begin"),
    (r"\biostream\b", "I O stream"),
    (r"\bprintf\b", "print F"),
    (r"\bELF\b", "elf"),
    (r"\bO2\b", "O two"),
    (r"\bstrace\b", "S trace"),
    (r"\bvDSO\b", "V D S O"),
    (r"\berrno\b", "error number"),
    (r"\bENOENT\b", "E no ent"),
    (r"\bglibc\b", "G lib C"),
    (r"\bx86-64\b", "x86 64"),
    # registers and syscall vocabulary
    (r"\b(rax|rdi|rsi|rdx|rcx)\b", lambda m: " ".join(m.group(1).upper())),
    (r"\br(8|9|10|11)\b", lambda m: "R " + {"8": "eight", "9": "nine", "10": "ten", "11": "eleven"}[m.group(1)]),
    (r"\bx8\b", "X eight"),
    (r"\bEL([01])\b", lambda m: "E L " + ("zero" if m.group(1) == "0" else "one")),
    (r"\bsvc\b", "S V C"),
    (r"/proc/self/maps", "slash proc slash self slash maps"),
    (r"\blinux-vdso\.so\.1\b", "linux V D S O dot so dot one"),
    (r"\bSYS_write\b", "sys write"),
    (r"\bexecve\b", "exec V E"),
    (r"\bmmap\b", "M map"),
    (r"\bmprotect\b", "M protect"),
    (r"\barch_prctl\b", "arch P R C T L"),
    (r"\bgetppid\b", "get P P I D"),
    (r"\bclock_gettime\b", "clock get time"),
    (r"\bfflush\b", "F flush"),
    (r"\bstdio\b", "standard I O"),
    (r"\bopenat\b", "open at"),
    (r"\bWSL\b", "W S L"),
    (r"\bC\+\+(\d\d)\b", r"C plus plus \1"),
    (r"\bC\+\+", "C plus plus"),
    (r"\bRAII\b", "R A I I"),
    (r"\bstd::", "standard "),
    (r"::", " "),
    (r"\bunique_ptr\b", "unique pointer"),
    (r"\bshared_ptr\b", "shared pointer"),
    (r"\bfopen\b", "F open"),
    (r"\bfclose\b", "F close"),
    (r"\bFILE\*", "file pointer"),
    (r"\bECU\b", "E C U"),
    (r"\bBSP\b", "B S P"),
    (r"\bUDS\b", "U D S"),
    (r"\bDoIP\b", "D O I P"),
    (r"\bSOME/IP\b", "some I P"),
    (r"\bIPC\b", "I P C"),
    (r"\bAPI\b", "A P I"),
    (r"\bCPU\b", "C P U"),
    (r"\bOS\b", "O S"),
    (r"\b0x([0-9A-Fa-f]+)\b", r"hex \1"),
    (r"_", " "),
]


def speakable(text: str) -> str:
    for pat, rep in WORDS:
        text = re.sub(pat, rep, text)
    return text
