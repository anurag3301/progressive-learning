"""tools08: Warnings and static analysis. One hand-written C file with 13 planted bugs
(demo/buggy.c), checked by GCC 13.3 and clang 18 warnings, gcc -fanalyzer, clang --analyze
and ASan/UBSan; demo/fixed.c passes them all. All output is real (demo/run.sh on a small
VPS: Ubuntu 24.04, GCC 13.3.0, Ubuntu clang 18.1.3; captured in demo/out.txt).
clang-tidy is not installed on that VPS (and installs are not allowed there), so
demo/tidy.sh and demo/.clang-tidy were written but not run; the video says so.
Facts from the local GCC 13 man page: -fanalyzer "performs coverage-guided symbolic
execution", "is neither sound nor complete", "is only suitable for use on C code in this
release"; "some warning flags are not implied by -Wall"; -Wuse-after-free=2 is in -Wall.
gcc -Q --help=warnings on this machine shows -Wformat=1 and -Wformat-security enabled with
no flags (Ubuntu's default). clang -cc1 -help: "-analyzer-max-loop <value> The maximum
number of times the analyzer will go through a loop" (default 4 is from memory)."""

SCENES = [
    ("intro", [
        "This is the eighth video of the tooling track. Today: compiler warnings and static analysis.",
        "Tools that read your code and point at bugs before the program ever runs.",
        "We take one small C file with thirteen planted bugs, and run every tool we have over it.",
        "GCC and clang warnings at different levels, GCC's analyzer, clang's static analyzer, and a sanitizer at run time.",
        "Then we fill in a table: which tool found which bug, and which bugs no tool found.",
        "Everything runs on a small VPS with Ubuntu 24.04, GCC 13 and clang 18. All output is real.",
    ]),
    ("why", [
        "Why bother? Because a bug found by the compiler is the cheapest bug there is.",
        "It costs you a few seconds while you are still looking at the code. The same bug found in production costs a crash report, a debugging session, and maybe a security advisory.",
        "There are three layers of defence. Compiler warnings are fast, and they look at one function at a time.",
        "Static analyzers follow paths through the code, across function calls. They are slower, and they find different bugs.",
        "And at run time, sanitizers and tests check what actually happens, but only on the paths you execute.",
    ]),
    ("the_file", [
        "Here is the victim: buggy dot c, a tiny record parser in about seventy lines. Every bug is marked with a comment, B1 to B13.",
        "Some are classic typos: a missing return, a switch case that falls through, an assignment where a comparison was meant.",
        "Some are about types: a signed and unsigned comparison, a double silently turned into an int, and a printf format that does not match its argument.",
        "Some are about memory: a malloc that is never checked for null, a leak on an error path, a use after free, and a loop that writes one element past the end of an array.",
        "And one is about input: an index that comes straight from the command line, and is never checked.",
        "The program compiles, and on the right input it even runs. That is the point. None of these bugs stops the build.",
    ]),
    ("default_flags", [
        "First, GCC with no flags at all.",
        "One warning: the printf format. A percent d for a size t.",
        "That one is only on because Ubuntu's GCC enables format warnings by default. gcc dash Q shows Wformat and Wformat security switched on.",
        "In upstream GCC, the format warning is part of dash Wall. Without any flags, you get almost nothing.",
        "So the first rule: never compile without warning flags.",
    ]),
    ("wall", [
        "Now dash Wall. Four warnings.",
        "The format string again. The assignment used as a truth value, which is bug B11. The missing return in the grade function, B1.",
        "And the use after free, B12. GCC 12 added that warning, and the man page says level 2 of it is included in dash Wall.",
        "Despite the name, dash Wall does not mean all warnings. The GCC manual says it plainly: some warning flags are not implied by dash Wall.",
        "On this GCC, dash Wall turns on 156 warning options.",
        "The ones it leaves out are judged too noisy, or too likely to fire on correct code.",
    ]),
    ("wextra", [
        "Next, add dash Wextra. 172 options are now on.",
        "Two new findings. The comparison between a signed int and an unsigned size t, B4.",
        "In that comparison, minus 1 is converted to a huge unsigned number, so minus 1 is not less than 4. A range check that silently accepts nothing negative, and rejects it for the wrong reason.",
        "And the implicit fall through in the switch, B2. Case 0 sets the string, and then falls into case 1, which overwrites it.",
        "If a fall through is intended, say so in the code, with the fallthrough attribute or a comment GCC recognises, and the warning goes away.",
    ]),
    ("optimizer", [
        "Now the same flags, but compiled with dash O2. Three more warnings appear.",
        "The loop that writes scores of 4, B9. GCC reports it twice: iteration 4 invokes undefined behaviour, and array subscript 4 is above array bounds.",
        "And level may be used uninitialized, B3.",
        "Why only with optimisation? These warnings come from the optimiser's own analysis: value ranges, loop trip counts, and inlining. Without dash O, that analysis never runs.",
        "Notice the strange location of the uninitialized warning: a line in a glibc header. Inlining moved the code, and the warning followed it.",
        "So build with warnings in your optimised configuration too, not only in debug builds.",
    ]),
    ("extra_flags", [
        "Two more flags that are in neither dash Wall nor dash Wextra: dash Wshadow and dash Wconversion.",
        "Wshadow finds B7. A loop declares its own sum, which hides the outer one. The outer sum stays zero.",
        "Wconversion finds B8: the average, a double, is stored into an int, and the fraction is thrown away without a word.",
        "These two are noisy in old code bases. Wconversion in particular fires on many harmless conversions.",
        "A good compromise: turn them on for new code from day one, where the cost of keeping them clean is low.",
        "So far, GCC's warnings have found 10 of the 13 bugs. Still hidden: the unchecked malloc, the leak, and the unchecked index.",
    ]),
    ("clang", [
        "Now clang 18 with dash Wall and dash Wextra. Five warnings, and not the same five.",
        "Clang finds the uninitialized level without any optimisation. Its warning is precise: used uninitialized whenever the if condition is false.",
        "But clang misses the array overrun in the loop, which GCC found at dash O2.",
        "It does not report the fall through, because in clang that warning is not part of dash Wextra for C.",
        "And it says nothing about the use after free. Clang has no such compiler warning.",
        "Two compilers really are two opinions. Building with both in CI is one of the cheapest ways to find more bugs.",
    ]),
    ("weverything", [
        "Clang also has dash Weverything: literally every warning it knows.",
        "On our file, that adds the fall through, the shadowing and the float conversion.",
        "But also six unsafe buffer usage warnings, two about declarations after statements, and one about a switch without a default.",
        "Those are style rules for particular projects, not bugs. On a real code base, Weverything produces thousands of them.",
        "Use it to discover warnings worth enabling, then enable those by name. Do not use it as your baseline.",
    ]),
    ("werror", [
        "What about dash Werror, which turns every warning into an error?",
        "With dash Wall dash Werror, the build fails. The four warnings are now errors, and GCC says: all warnings being treated as errors.",
        "That is exactly what you want in CI. A warning that does not fail anything is soon ignored, and then there are hundreds.",
        "But do not ship dash Werror in the build files your users run. The next compiler version adds new warnings, and your release stops building for everyone.",
        "A middle way is dash Werror equals a specific warning. For example, Werror equals return type, for the warnings you never want to see.",
        "And when a warning is a false positive, silence it locally, at that one line, with a comment that says why. Not globally.",
    ]),
    ("analyzers", [
        "Warnings look at one function at a time, with simple rules. Static analyzers go further.",
        "They follow paths through the program, across function calls, and track what is known about each value: allocated or freed, null or not, initialized or not.",
        "The GCC manual describes its analyzer as coverage-guided symbolic execution, and adds that it is neither sound nor complete.",
        "In plain words: it can report bugs that cannot happen, and it can miss bugs that do. It is a bug finder, not a proof.",
        "And it is much more expensive than ordinary warnings, so it usually runs in a separate CI job.",
    ]),
    ("fanalyzer", [
        "GCC's analyzer is switched on with dash fanalyzer.",
        "It finds the uninitialized level, B3, and tells you which path leads there.",
        "It finds the unchecked malloc, B5. If malloc returns null, the very next line writes through a null pointer. No warning found that one.",
        "And it finds the use after free, B12, again, with a CWE number attached.",
        "But it misses the leak on the error path, B6, which is exactly the kind of bug it was built for.",
        "And one warning from the GCC 13 manual: the analyzer is only suitable for use on C code in this release. For C++, it is not ready yet.",
    ]),
    ("clang_analyze", [
        "Clang's static analyzer runs with clang dash dash analyze. It is also the engine behind clang-tidy's clang analyzer checks.",
        "Three findings. A value stored to s is never read: that is the fall through bug, B2, found from a different angle.",
        "Undefined or garbage value returned to caller: the uninitialized level, B3.",
        "And a potential leak of memory pointed to by r: the leak on the error path, B6, which GCC's analyzer missed.",
        "But no use after free, even though GCC's plain dash Wall found it.",
    ]),
    ("loop_limit", [
        "Why did clang miss the use after free? The loop that overruns the array is the clue.",
        "To keep the search finite, the analyzer only goes through a loop a few times. Its help text calls this the maximum number of times the analyzer will go through a loop.",
        "Our loop runs five times. Paths that need more iterations than the limit are dropped, so the analyzer never reaches the code after the loop.",
        "Raise the limit to 6, and the use after free appears, at line 70.",
        "And the leak warning disappears. Now make is analyzed inside main, called with the name ada, and on that path the leaking branch cannot happen.",
        "The lesson: an analyzer's silence proves nothing. Different settings, different tools, and different call sites give different answers.",
    ]),
    ("clang_tidy", [
        "clang-tidy is the other big tool from the LLVM project. It is not installed on our VPS, and installing packages there is not allowed. So this part was not run.",
        "Its checks come in families. bugprone for likely bugs, cert for the CERT secure coding rules, clang analyzer for the static analyzer, performance, modernize and readability.",
        "A dot clang-tidy file in your project chooses the checks. Here: disable everything, then enable four families, and turn the analyzer checks into errors.",
        "clang-tidy needs the exact compile flags for each file. After a double dash on the command line, or from compile commands dot json.",
        "CMake writes that file when you set CMAKE EXPORT COMPILE COMMANDS. That fits the CMake setup from the previous tooling video.",
        "Since it includes the clang analyzer, expect at least what clang dash dash analyze found, plus findings from the other families.",
    ]),
    ("runtime", [
        "Now the third layer: the same file, built with address and undefined behaviour sanitizers, and run.",
        "AddressSanitizer stops at once: a stack buffer overflow, a write of size 4, at line 63. That is the loop, B9, caught with certainty this time.",
        "Sanitizers have no false positives of this kind, but they only see the code that runs, with the input you give it. And this run stopped at the first error.",
        "Which leaves B13: the bonus table index that comes from the command line. Not a single static tool flagged it.",
        "It is perfectly fine for index 1, and reads out of bounds for index 7. Only a run with bad input can show it, which is what tests and fuzzing are for.",
        "That is why the earlier tooling videos on Valgrind, sanitizers and fuzzing are not replaced by static analysis. They complement it.",
    ]),
    ("matrix", [
        "Here is the full table. Each column is a tool, each row is a planted bug.",
        "Plain dash Wall plus dash Wextra found six. With dash O2 and the two extra flags, GCC's warnings reached ten.",
        "The analyzers found the memory bugs that warnings cannot see: the unchecked malloc, and the leak.",
        "Clang's analyzer found the leak, and GCC's analyzer found the null pointer. Neither found both.",
        "Every bug was found by at least one tool, except B13, which needs a test with bad input.",
        "No single tool came close to finding everything. Layers are the point.",
    ]),
    ("fixed", [
        "Finally, the fixed version, fixed dot c.",
        "A default return, explicit cases, an initialized level, a range check that handles negative numbers, a checked malloc, and the length checked before allocating.",
        "It builds with GCC at dash O2, all four warning flags, dash Werror and the analyzer, without a single message. Clang's warnings and analyzer are clean as well.",
        "Under the sanitizers it runs cleanly. Index 1 prints the bonus, and index 7 is rejected with bad index 7.",
        "Getting to zero warnings on a small file takes minutes. Keeping it at zero is the real policy.",
    ]),
    ("policy", [
        "So what should a project actually do? Here is a reasonable setup.",
        "Every build: dash Wall dash Wextra. For new code, add dash Wshadow and dash Wconversion, and a few more as you learn them.",
        "In CI: build with both GCC and clang, with dash Werror, and in the optimised configuration too.",
        "Run the analyzers, dash fanalyzer for C, and clang-tidy or clang dash dash analyze, in a separate job, nightly if they are slow.",
        "Run the tests under the sanitizers, and fuzz the code that parses input.",
        "And never ship dash Werror to your users.",
    ]),
    ("recap", [
        "Let us recap.",
        "Warnings are free static analysis. dash Wall is not all, dash Wextra adds more, and some important ones, like Wshadow and Wconversion, are in neither.",
        "Some GCC warnings only appear with optimisation. GCC and clang find different bugs, so use both.",
        "dash Werror belongs in CI, not in the build files you ship. Silence false positives locally, with a reason.",
        "Analyzers follow paths and find memory bugs warnings cannot, but they are neither sound nor complete, and limits like the loop count hide bugs.",
        "And bugs that depend on input need tests, sanitizers and fuzzing. No single tool found all thirteen.",
    ]),
    ("next", [
        "Next in this track: reading compiler output.",
        "x86-64 basics for C and C++ programmers: registers, calls, loads and stores, and what dash O2 changes compared to dash O0.",
        "All the code from today is on the course page, with the commands and their real output.",
        "Thanks for watching.",
    ]),
]
