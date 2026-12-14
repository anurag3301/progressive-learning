"""dsa06: Sorting I, insertion sort and merge sort. Implemented from scratch in Rust
(demo/sort.rs, std only); every animated step replays the program's own trace
(demo/out/ins.txt and demo/out/merge.txt). All output is real (demo/run.sh on a small VPS:
Ubuntu 24.04, rustc 1.75, 2 vCPU Xeon E5-2680 v4; captured in demo/out.txt).
Std facts are from the rustc 1.75.0 source (library/alloc/src/slice.rs, the doc comment
of sort: "an adaptive, iterative merge sort inspired by timsort ... allocates temporary
storage half the size of self, but for short slices a non-allocating insertion sort is
used instead"; library/core/src/slice/sort.rs: pattern-defeating quicksort with
MAX_INSERTION = 20) and from the comparison counts the demo measured. From memory,
hedged in the narration: Python's list.sort is Timsort, libstdc++'s std::sort is
introsort finished by insertion sort, the Linux kernel's sort() is a heapsort."""

SCENES = [
    ("intro", [
        "Sorting is everywhere: database indexes, search results, file listings, the merge step of every build tool.",
        "Today we start the sorting algorithms, with the two classic ones: insertion sort and merge sort.",
        "One is quadratic, one is n log n, and the standard library uses both of them.",
        "We will write both in Rust, watch them run from their own traces, count every comparison, and time them against the standard library.",
        "Along the way: loop invariants, and a property that matters more than people expect, stability.",
        "Everything runs on a small VPS with rustc 1.75. All output is real.",
    ]),
    ("setup", [
        "Our running example is eight numbers: 5, 2, 9, 1, 7, 3, 8, 6.",
        "Each bar's height is its value, and the number under it is its index.",
        "As always in this track, the colours carry meaning.",
        "Yellow is a comparison. Red is a swap. Purple is a write. Green means the element is in its final place.",
        "Every animation you will see is replayed from what the Rust program actually did, step by step.",
    ]),
    ("ins_idea", [
        "Insertion sort works the way most people sort a hand of cards.",
        "The left part of the array is already sorted. Take the next element, and slide it left until the one before it is not bigger.",
        "That gives the loop invariant: before step i, the slice from 0 up to i is sorted.",
        "At the start, i is 1, and a slice of one element is trivially sorted.",
        "Each step grows the sorted part by one. When i reaches n, the whole array is sorted.",
        "An invariant like this is how you convince yourself, and a reviewer, that a loop is correct.",
    ]),
    ("ins_code", [
        "Here is the Rust code, with the trace calls left out.",
        "The outer loop runs i from 1 to the end of the slice.",
        "The inner loop starts at j equals i, and compares the element at j with the one before it.",
        "If it is not smaller, it stops. Note the not: on equal values it stops too. That detail will matter later.",
        "Otherwise it swaps them, and moves j one step left.",
        "The function is generic over the element type, and takes a less-than closure, so it can sort anything.",
    ]),
    ("ins_run_a", [
        "Now the real trace. The pointer i marks the element being inserted.",
        "i equals 1: the 2 is compared with the 5. It is smaller, so it swaps left. The first two are sorted.",
        "i equals 2: the 9 is compared with the 5. It is bigger, so it stays. One comparison, no swap.",
        "i equals 3: the 1 is smaller than everything before it. It swaps three times, all the way to the front.",
        "i equals 4: the 7 passes the 9, then stops at the 5.",
    ]),
    ("ins_run_b", [
        "i equals 5: the 3 sinks past the 9, the 7 and the 5, and stops at the 2.",
        "i equals 6: the 8 passes the 9, and stops at the 7.",
        "i equals 7: the 6 sinks past the 9, the 8 and the 7, and stops at the 5.",
        "The sorted prefix now covers the whole array. Every element is in its final place.",
        "The program reports 17 comparisons and 12 swaps.",
        "12 is exactly the number of inversions in the input: pairs of values that start in the wrong order. Each adjacent swap fixes exactly one.",
    ]),
    ("ins_extremes", [
        "Insertion sort's work depends heavily on its input. Here are two runs side by side, both eight values.",
        "On the left, a reversed input: 8 down to 1. Every new element has to travel all the way to the front.",
        "On the right, a nearly sorted input, where only the 5 and the 4 are out of place.",
        "The right side finishes almost at once: 8 comparisons and a single swap.",
        "The left side keeps going: 28 comparisons and 28 swaps. That is every one of the 28 pairs of eight values.",
        "Same size, same code, more than three times the comparisons, and twenty-eight times the swaps.",
    ]),
    ("ins_cost", [
        "So the cost of insertion sort depends on the input, not just its size.",
        "The demo counted comparisons for a thousand values. Already sorted: 999 comparisons, one per element, and no swaps.",
        "Reversed: 499500 comparisons. That is n times n minus 1 over 2, every possible pair.",
        "Random: 252393, close to n squared over 4, because on average half of all pairs are inversions.",
        "At ten thousand random values, it needed 25 million comparisons. Ten times the input, a hundred times the work.",
        "Quadratic in general, but linear on sorted or nearly sorted data, and with a tiny constant. Remember that for later.",
    ]),
    ("merge_idea", [
        "Merge sort takes a completely different approach: divide and conquer.",
        "Split the array into two halves. Sort each half, recursively. Then merge the two sorted halves into one.",
        "The recursion stops at one element, which is always sorted.",
        "Merging is the real work. Look at the front of both runs, take the smaller one, and repeat.",
        "The invariant of the merge: the output so far holds the smallest elements seen, in sorted order.",
        "Each comparison places one element, so merging two runs of total length n takes at most n minus 1 comparisons.",
    ]),
    ("merge_code", [
        "Here is the merge from our Rust code, again without the trace calls.",
        "First it copies the range into a buffer, because the output overwrites the array it reads from.",
        "Then i walks the left run, and j walks the right run, both inside the buffer.",
        "When one run is used up, the rest of the other is taken without comparing.",
        "Otherwise it compares the two fronts. On a tie it takes the left element. That one rule makes merge sort stable.",
        "And the recursion around it is three lines: sort the left half, sort the right half, merge.",
    ]),
    ("merge_run_a", [
        "Now the merge sort trace. The top row is the array, and the bottom row is the buffer.",
        "The first merge joins two runs of one element: the 5 and the 2. Both are copied down, compared, and written back in order.",
        "The next merge does the same with the 9 and the 1.",
        "Now two runs of two: 2, 5 and 1, 9. The 1 wins first, then the 2, then the 5, and the 9 comes last without a comparison.",
        "The left half is sorted: 1, 2, 5, 9. Notice that the right half has not been touched yet.",
    ]),
    ("merge_run_b", [
        "The right half goes the same way. The 7 and the 3 become 3, 7.",
        "The 8 and the 6 become 6, 8.",
        "Then 3, 7 merges with 6, 8, into 3, 6, 7, 8.",
        "The final merge: 1, 2, 5, 9 against 3, 6, 7, 8. The fronts are compared again and again, and the smaller one goes up.",
        "When the 8 has been placed, the right run is used up, and the 9 is copied without a comparison.",
        "Done. 17 comparisons, the same as insertion sort on this input, but 48 writes: every level copies everything into the buffer and back.",
    ]),
    ("merge_cost", [
        "Why is merge sort n log n?",
        "Each level of the recursion merges all n elements once, and halving n until it reaches 1 takes log base 2 of n levels.",
        "The counts agree. For a thousand random values: 8699 comparisons, below n log 2 n, which is about 9966.",
        "For ten thousand: 120 thousand comparisons, against 25 million for insertion sort.",
        "The price is memory: a buffer as big as the input. And it is not adaptive: an already sorted input still costs 4932 comparisons.",
        "Insertion sort needed only 999 for that same sorted input.",
    ]),
    ("race", [
        "Now both sorts side by side, on the same twelve values, replayed from their traces at the same time.",
        "Insertion sort on the left works from left to right, growing its sorted prefix.",
        "Merge sort on the right sorts small pieces first, and builds bigger runs out of them.",
        "Each run is stretched to the same length here, so this is not a speed race. Count the work instead.",
        "Insertion sort made 46 comparisons and 37 swaps. Merge sort made only 30 comparisons, but 88 writes.",
        "At twelve elements, merge sort already compares less, but moves data much more. For small inputs, that copying is what makes insertion sort competitive.",
    ]),
    ("stability", [
        "Now stability. A sort is stable if elements with equal keys keep their original order.",
        "The demo sorts eight records by a number only. The letter shows where each record started.",
        "Both of our sorts give 0d, 0g, then 1b, 1e, 1h, then 2a, 2c, 2f. Within each key, the letters stay in input order.",
        "Insertion sort is stable because it stops at an equal element. Merge sort is stable because a tie takes the left element.",
        "It matters whenever you sort by one key after another: sort emails by date, then stably by sender, and each sender's mail stays in date order.",
        "On ten thousand records with ten keys, std sort_by_key kept the order. sort_unstable_by_key did not, and the name warns you.",
    ]),
    ("timing", [
        "Comparisons are one thing. What about time? The demo times both sorts, and the standard library, on random 64-bit integers.",
        "Measured on a small VPS: at a thousand values, insertion sort took 1.17 milliseconds, merge sort 0.13.",
        "At fifty thousand, insertion sort took almost one and a half seconds. Merge sort took 9 milliseconds.",
        "The standard library's stable sort took 4 milliseconds there, and sort_unstable under 2.",
        "At a million values, our merge sort needed 388 milliseconds, std sort 188, and sort_unstable 73.",
        "So our textbook merge sort is the right shape, but the standard library is tuned further. Let us see how.",
    ]),
    ("std_sort", [
        "The Rust 1.75 source documents its stable sort as an adaptive, iterative merge sort inspired by timsort.",
        "It finds runs that are already sorted, and merges those, with a buffer half the size of the slice.",
        "And for short slices, the comment says, a non-allocating insertion sort is used instead.",
        "Our counts confirm it. On the eight-value example, std sort_by made 17 comparisons, and on the twelve values 46: exactly like our insertion sort.",
        "On a sorted thousand, std made 999 comparisons, like insertion sort, because the whole slice is one run. On a reversed thousand, only 1861: it spots the descending run and reverses it.",
        "sort_unstable is a pattern-defeating quicksort, and it too switches to insertion sort for slices of up to 20 elements.",
    ]),
    ("real_world", [
        "This hybrid is the norm, not an exception.",
        "Python's list sort is Timsort: merge sort over natural runs, with insertion sort for short runs.",
        "In C++, libstdc++'s std sort is introsort, a quicksort that finishes small ranges with insertion sort. std stable_sort is a merge sort.",
        "The Linux kernel's sort function is a heapsort: no recursion and no buffer, which suits kernel stacks.",
        "The lesson: big-O picks the strategy for large n, and insertion sort's small constant wins below a few dozen elements.",
    ]),
    ("recap", [
        "Let us recap.",
        "Insertion sort keeps a sorted prefix. Quadratic in general, linear on sorted input, stable, and no extra memory.",
        "Its swaps equal the number of inversions: 12 on our example.",
        "Merge sort splits, sorts both halves and merges. n log n always, stable, but it needs a buffer.",
        "Stability means equal keys keep their order. Both of ours are stable, and sort_unstable is not.",
        "Rust's sort is a run-adaptive merge sort with insertion sort for short slices, and the comparison counts show it.",
    ]),
    ("next", [
        "Next in this track: Sorting part two.",
        "Quicksort and partitioning, what a bad pivot does to it, heapsort, and how introsort combines them.",
        "Again replayed from a real trace, with a benchmark against the standard library.",
        "All the code from today is on the course page, with the commands and their real output.",
        "Thanks for watching.",
    ]),
]
