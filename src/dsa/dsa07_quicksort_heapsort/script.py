"""dsa07: Sorting II, quicksort, heapsort and introsort. Implemented from scratch in Rust
(demo/sort2.rs, std only); every animated step replays the program's own trace
(demo/out/quick.txt, quick_sorted.txt, med3_sorted.txt, heap.txt). All output is real
(demo/run.sh on a small VPS: Ubuntu 24.04, rustc 1.75, 2 vCPU Xeon E5-2680 v4; captured
in demo/out.txt).
Std facts are from the rustc 1.75.0 source: library/core/src/slice/mod.rs (doc of
sort_unstable: based on pattern-defeating quicksort, "combines the fast average case of
randomized quicksort with the fast worst case of heapsort"; O(n log n) worst case, in place)
and library/core/src/slice/sort.rs (limit = usize::BITS - len.leading_zeros(), "Limit the
number of imbalanced partitions to floor(log2(len)) + 1", then heapsort; MAX_INSERTION = 20;
median of three, medians of medians from SHORTEST_MEDIAN_OF_MEDIANS = 50; partition_equal
for many equal keys; break_patterns; BLOCK = 128 in partition_in_blocks).
libstdc++ and kernel facts: see scenes.py header."""

SCENES = [
    ("intro", [
        "Last time we built insertion sort and merge sort. Today, part two of sorting.",
        "Quicksort, the algorithm behind most standard library sorts. Heapsort, the one with a guarantee. And introsort, which combines them.",
        "We will write all three in Rust, and replay their real traces, step by step.",
        "Then we break quicksort on purpose: sorted input, and input where every key is equal.",
        "And we open the Rust 1.75 source, to see what sort_unstable really does.",
        "Everything runs on a small VPS with rustc 1.75. All output is real.",
    ]),
    ("where_we_are", [
        "Where we left off: insertion sort is simple and fast on tiny or nearly sorted inputs, but quadratic in general.",
        "Merge sort is n log n in every case, but it needs a buffer as big as the input.",
        "Today's question: can we sort in n log n time, in place, with no buffer at all?",
        "Quicksort gets there on average, and heapsort gets there always. Neither is perfect alone.",
        "The colours mean the same as before. Yellow is a comparison, red is a swap, purple marks the pivot, and green means final place.",
    ]),
    ("quick_idea", [
        "Quicksort is also divide and conquer, but it does the work in the opposite order from merge sort.",
        "Pick one element, the pivot. Then partition: move everything smaller than the pivot to its left, and everything else to its right.",
        "After that, the pivot is in its final place. It will never move again.",
        "Now sort the left part and the right part, recursively, and you are done. There is no merge step at all.",
        "Merge sort splits blindly and does the work when it merges. Quicksort does the work first, and then splits wherever the pivot landed.",
        "That last part is the catch: the split is only as good as the pivot.",
    ]),
    ("lomuto_code", [
        "Here is the partition from our Rust code, with the trace calls left out. This scheme is called the Lomuto partition.",
        "The pivot is the last element of the range, at index hi minus 1.",
        "The index i marks the end of the small part. j scans every other element, from left to right.",
        "If the element at j is smaller than the pivot, it is swapped to position i, and i moves one step right.",
        "The invariant: everything before i is smaller than the pivot, and everything from i up to j is not.",
        "At the end, one last swap puts the pivot at i, between the two parts. That index is returned.",
        "And quicksort itself is three lines: partition, then recurse on the left of the pivot, and on the right.",
    ]),
    ("quick_run_a", [
        "Now the real trace, on the same eight values as last time: 5, 2, 9, 1, 7, 3, 8, 6.",
        "The pivot is the last element, 6. The 5 and the 2 are smaller, so i simply moves past them.",
        "The 9 is bigger, so it stays, and i stays behind it. Then the 1 is smaller, and it swaps with the 9.",
        "The 7 stays. The 3 is smaller, and swaps with the 9 again.",
        "The 8 stays. Finally the pivot swaps into position i. The 6 is home, at index 4.",
    ]),
    ("quick_run_b", [
        "Now the left part, 5, 2, 1, 3, with the 3 as its pivot. The 2 and the 1 move left, and the 3 lands at index 2.",
        "Then the 2 and the 1, with the 1 as the pivot. One comparison, one swap, and both are done. So is the 5.",
        "Then the right part: 9, 8, 7, with the 7 as its pivot. Both others are bigger, so the 7 swaps to the front of the range.",
        "And the last pair, 8 and 9. The 8 is smaller, and nothing needs to move.",
        "Sorted. 14 comparisons, 8 swaps, and the recursion went 3 levels deep.",
    ]),
    ("quick_cost", [
        "Why is quicksort fast? Look at the recursion as a tree.",
        "Each level of the tree partitions every element at most once, so one level costs about n comparisons.",
        "If every pivot splits its range in half, there are log 2 of n levels, and the total is n log n, just like merge sort.",
        "The splits do not have to be perfect. Even if every pivot lands at one quarter, the depth is still proportional to log n.",
        "On random input, a random-looking element is usually a decent pivot. For ten thousand random values, the demo counted 145792 comparisons.",
        "That is only about ten percent above n log 2 n, with no buffer, and with a tight inner loop.",
    ]),
    ("bad_pivot", [
        "Now let us break it. Same code, but the input is already sorted: 1 to 8.",
        "On the left, our pivot rule: take the last element. On the right, a better rule: the median of the first, middle and last element.",
        "Watch the left side. The pivot is always the largest value in its range. Everything lands left of it, and the right part is empty.",
        "Each partition removes just one element. The recursion is a long chain, not a tree.",
        "Left: 28 comparisons, every pair of the eight values, and 7 levels of recursion.",
        "Right: the median of three picks a middle value, and the splits stay balanced. 22 comparisons, 3 levels.",
    ]),
    ("bad_cost", [
        "At ten thousand values, the difference is dramatic.",
        "With the last element as pivot, sorted input needs almost 50 million comparisons, instead of about 145 thousand.",
        "That is n squared over 2. Reversed input is just as bad.",
        "And look at the depth: 9941 nested calls. Recursion depth is stack space. At a few million elements, this would overflow the stack and crash.",
        "Median of three fixes both sorted and reversed input: 126 thousand comparisons and 13 levels for sorted, 225 thousand for reversed.",
        "Sorted and reversed input are not exotic. Real data is often nearly sorted, which is exactly why the last-element rule is a trap.",
    ]),
    ("equal_keys", [
        "But look at the last row. Every key is equal, and both versions are quadratic, at 50 million comparisons.",
        "Median of three does not help here. Every candidate is the same value.",
        "The reason is the Lomuto test: an element moves left only if it is strictly smaller than the pivot. An equal key never is, so all of them land on one side.",
        "Two classic fixes. Hoare's original partition scans from both ends and stops on equal keys, so equal keys split evenly.",
        "Or a three-way partition: smaller, equal, and larger. The equal block is final, and never recursed into.",
        "And even with a good pivot rule, an adversary who knows the rule can build an input that makes it quadratic. A guarantee needs something else.",
    ]),
    ("heap_idea", [
        "That something is heapsort. It starts with a data structure: the binary max-heap.",
        "A heap is a complete binary tree, stored in a plain array with no pointers at all.",
        "The children of slot i live in slots 2 i plus 1 and 2 i plus 2. Its parent is i minus 1, over 2.",
        "The heap property: every parent is at least as big as its children. So the maximum is always at the root, slot 0.",
        "The tree has log 2 of n levels, because every level doubles in size.",
    ]),
    ("heap_code", [
        "The core operation is sift down. Here it is, without the trace calls.",
        "Start at a node, and find its children at 2 root plus 1 and 2 root plus 2.",
        "If the right child is bigger, take that one. We always compare against the bigger child.",
        "If the parent is not smaller than that child, the heap property holds, and we stop.",
        "Otherwise swap them, and continue one level down. At most log n levels, so at most log n swaps.",
        "Heapsort is two loops around it: first sift down every parent, from the last one back to the root, to build the heap.",
        "Then n minus 1 times: swap the root, the maximum, to the end of the array, shrink the heap by one, and sift the new root down.",
    ]),
    ("heap_build", [
        "Here is the trace. The row of boxes is the array. Above it is the same array, drawn as the tree.",
        "Building the heap starts at the last parent, slot 3. Its 1 is smaller than its child, the 6, so they swap.",
        "Slot 2 holds the 9, already bigger than both children. Then the 2 at slot 1 sinks below its bigger child, the 7.",
        "Finally the root. The 5 swaps with the 9, and then keeps sinking, past the 8.",
        "The array is now a max-heap: 9, 7, 8, 6, 2, 3, 5, 1. The maximum is at the root.",
    ]),
    ("heap_pop_a", [
        "Now the second loop. The 9 at the root swaps to the last slot. It is in its final place.",
        "The 1 that came up is far too small for the root. It sinks past the 8 and the 5.",
        "The new maximum, the 8, swaps to slot 6. The 1 comes up again and sinks past the 7 and the 6.",
        "The 7 goes to slot 5. This time the 3 sinks one level, past the 6.",
    ]),
    ("heap_pop_b", [
        "The 6 goes to slot 4, the 5 to slot 3. Each time the heap shrinks, and the sorted tail grows from the right.",
        "The last few steps are tiny, because the heap is tiny.",
        "Sorted. 26 comparisons and 18 swaps.",
        "That is more than quicksort's 14 on the same input. Heapsort does more work, but it never does much more.",
        "In the worst case, each sift down costs about 2 log n comparisons, and there are n of them. So n log n, for every input, in place, with no recursion.",
    ]),
    ("heap_cost", [
        "Here is the same table, with heapsort added.",
        "For ten thousand values, heapsort needs between 226 and 245 thousand comparisons, whether the input is random, sorted or reversed.",
        "With equal keys, only 29994: every sift down stops at once.",
        "But on random input that is 60 percent more comparisons than quicksort's 145 thousand.",
        "And the memory access pattern is worse. Sift down jumps from slot i to slot 2 i, so in a big array almost every step is a different cache line.",
        "Quicksort scans its range from left to right, which is exactly what caches and prefetchers like. So in practice heapsort is the slower one.",
    ]),
    ("introsort", [
        "So we have a sort that is fast on average, and a sort that is safe in the worst case. Introsort uses both.",
        "It was described by David Musser in 1997. Run quicksort, but count the recursion depth.",
        "If the depth passes a limit, about 2 log 2 of n, the pivots have clearly gone wrong. Hand that range to heapsort.",
        "And ranges of 16 or fewer elements are left alone, and one pass of insertion sort finishes everything at the end.",
        "Our introsort deliberately keeps the bad last-element pivot, to show the safety net working.",
        "On sorted input, the depth reached 28, heapsort took over once, and the cost fell from 50 million comparisons to 533 thousand.",
        "Equal keys, too: one handover to heapsort, and 320 thousand comparisons instead of 50 million.",
    ]),
    ("timing", [
        "Now wall-clock time, measured on a small VPS. Timings there vary from run to run, so look at the ratios.",
        "A million random integers. Our quicksort with median of three: 215 milliseconds. Heapsort: 302, slower despite the same big-O.",
        "Our introsort: 208, about the same as plain quicksort. On random input, the safety net costs almost nothing.",
        "The standard library's stable sort took 162, and sort_unstable just 63 milliseconds. More than three times faster than our introsort.",
        "On sorted input, sort_unstable took under 4 milliseconds. It noticed the input was already sorted.",
        "On a million equal keys, our introsort took 402 milliseconds: 40 nearly useless partition passes before the safety net fired. sort_unstable took 5.",
    ]),
    ("std_unstable", [
        "So what is sort_unstable? The Rust 1.75 documentation says: it is based on pattern-defeating quicksort, by Orson Peters.",
        "It combines the fast average case of randomized quicksort with the fast worst case of heapsort. In other words, an introsort, with extras.",
        "In the source, slices of up to 20 elements go to insertion sort.",
        "It limits the number of unbalanced partitions to the floor of log 2 of n, plus 1. After that, heapsort.",
        "The pivot is a median of three, or from 50 elements on, a median of medians. With many keys equal to the pivot, a separate partition gathers them in one block.",
        "After an unbalanced split, it swaps a few elements to break up patterns. And partitioning runs over blocks of 128 elements, with branch-free comparisons.",
        "Our count shows the pattern detection: on sorted, reversed and all-equal input, it needed only 10011 comparisons for ten thousand values.",
    ]),
    ("stability", [
        "One property all of today's sorts share: none of them is stable.",
        "The demo sorts the same eight records as last time, by their number only.",
        "Quicksort puts 0g before 0d, and 2a ends up last among the twos. Heapsort reverses 1h, 1e, 1b.",
        "Both swap elements over long distances, jumping over equal keys. That is what makes them fast, and in place.",
        "That is why Rust calls it sort_unstable. When order among equal keys matters, use sort, which is a stable merge sort.",
    ]),
    ("real_world", [
        "This design is everywhere.",
        "In C++, libstdc++'s std sort is an introsort: median-of-three quicksort, a depth limit of 2 log 2 of n, heapsort as the fallback, and a final insertion sort.",
        "Rust's sort_unstable is pdqsort, and in Go 1.21, sort dot Sort calls pdqsort too.",
        "The Linux kernel's sort function is a plain heapsort. No recursion and no allocation, which suits small kernel stacks.",
        "And the heap itself is a data structure in its own right. That is next.",
    ]),
    ("recap", [
        "Let us recap.",
        "Quicksort partitions around a pivot, and recurses. n log n on average, in place, and fast in practice.",
        "Bad pivots make it quadratic: sorted input with the last-element rule, or equal keys with a strict less-than partition.",
        "Heapsort: build a max-heap, then pop the maximum to the end, n times. n log n always, in place, but slower in practice.",
        "Introsort runs quicksort, and switches to heapsort when the recursion gets too deep. Insertion sort finishes small ranges.",
        "Rust's sort_unstable is pdqsort, an introsort that also spots sorted runs and equal keys. None of these sorts is stable.",
    ]),
    ("next", [
        "Next in this track: binary heaps and priority queues.",
        "Today the heap was a tool inside a sort. Next time it is the main character.",
        "Sift up and sift down, building a heap in linear time, Rust's BinaryHeap, and the top k elements of a stream.",
        "All the code from today is on the course page, with the commands and their real output.",
        "Thanks for watching.",
    ]),
]
