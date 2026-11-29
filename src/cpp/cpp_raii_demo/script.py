"""Demo video: RAII in about one minute. Pipeline smoke test, not a full lesson."""

SCENES = [
    ("intro", [
        "RAII in C++, explained in about a minute.",
        "The idea: tie a resource to an object, so its destructor always cleans up.",
    ]),
    ("problem", [
        "Here is a function that opens a file with fopen.",
        "If the header check fails, it returns early.",
        "That early return skips fclose, so the file handle leaks.",
    ]),
    ("fix", [
        "Now wrap the handle in a std::unique_ptr with fclose as its deleter.",
        "When the function returns, from any path, the destructor runs.",
        "The destructor calls fclose for us, so nothing leaks.",
    ]),
    ("recap", [
        "Recap: acquire in the constructor, release in the destructor.",
        "The same pattern covers locks, sockets, and memory.",
    ]),
]
