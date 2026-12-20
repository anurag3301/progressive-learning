"""dsa08: Binary heaps and priority queues. Implemented from scratch in Rust
(demo/heap.rs, std only); every animated step replays the program's own trace
(demo/out/push.txt, heapify.txt, pop.txt, topk.txt). All output is real (demo/run.sh on a
small VPS: Ubuntu 24.04, rustc 1.75, 2 vCPU Xeon E5-2680 v4; captured in demo/out.txt).
Std facts are from the rustc 1.75.0 source, library/alloc/src/collections/binary_heap/mod.rs:
"This will be a max-heap"; the table push O(1)~ (expected), pop O(log n), peek O(1);
Reverse or a custom Ord for a min-heap; changing an item's ordering while it is in the heap
is a logic error (unspecified, not UB); sift_up uses a Hole ("Using a hole reduces the
constant factor compared to using swaps, which involves twice as many moves"); pop calls
sift_down_to_bottom ("move it all the way down the heap, then sift it up"); From<Vec> calls
rebuild (sift_down from len/2 - 1 to 0, "in-place, O(n)"); rebuild_tail chooses between
rebuild and repeated sift_up; PeekMut sifts down on drop; into_sorted_vec is an in-place
heapsort. Real-world uses: see scenes.py header."""

SCENES = [
    ("intro", [
        "Last time, the heap was a tool inside heapsort. Today it is the main character.",
        "A binary heap is the usual way to build a priority queue: a queue where the most important item always comes out first.",
        "We will write one from scratch in Rust, with push, pop, and a linear-time build, and replay every step from its real trace.",
        "Then we count comparisons on a million values, and open the Rust 1.75 source to see what BinaryHeap does differently.",
        "And we finish with the classic use: the top k elements of a stream, in a fraction of the time a sort would take.",
        "Everything runs on a small VPS with rustc 1.75. All output is real.",
    ]),
    ("pq", [
        "First, the problem. A priority queue has three operations.",
        "Push an item. Pop the item with the highest priority. And peek at that item without removing it.",
        "Option one: an unsorted vector. Push is a cheap append, but every pop has to scan everything to find the maximum. That is order n.",
        "Option two: keep the vector sorted. Now pop is cheap, from the end, but every push has to shift elements to make room. Order n again.",
        "A heap sits in between. It is only partly sorted, just enough that both push and pop cost order log n, and peek is free.",
    ]),
    ("shape", [
        "Quick reminder of the shape, from last time.",
        "A heap is a complete binary tree, stored level by level in a plain array. No pointers, no allocation per node.",
        "The children of slot i are at 2 i plus 1 and 2 i plus 2. The parent of slot i is at i minus 1, over 2, rounded down.",
        "The heap property: every parent is at least as large as its children. So the maximum always sits at slot 0.",
        "Note what the property does not say. Siblings can be in any order, and the array as a whole is not sorted.",
    ]),
    ("heap_struct", [
        "Here is our heap in Rust. It holds a vector, and a less function, so the same code can be a max-heap or a min-heap.",
        "Passing a less than b gives a max-heap. Flipping it to a greater than b gives a min-heap, which we need later for top k.",
        "Every operation is built from two helpers: sift up, and sift down. Both repair the heap property along one path of the tree.",
        "The colours mean the same as before. Yellow is a comparison, red is a swap, purple is a write, and green means final place.",
    ]),
    ("sift_up_code", [
        "Push first. Append the new item at the end of the array. That is the next free leaf of the tree, so the shape stays complete.",
        "But the new leaf may be bigger than its parent. So we sift it up.",
        "Compare the item with its parent. If the parent is not smaller, the heap property holds, and we stop.",
        "Otherwise swap them, move up to the parent's slot, and repeat.",
        "The item climbs at most to the root, so a push costs at most log 2 of n comparisons and swaps.",
        "Often it stops much earlier. Half of all slots are leaves, and a random new item rarely belongs near the top.",
    ]),
    ("push_run_a", [
        "Now the real trace. We push 5, 2, 9, 1, 7, 3, 8 and 6, one at a time. The grey slots are not in the heap yet.",
        "The 5 is alone, so it is the root. The 2 joins as its left child, and one comparison shows it is smaller. Nothing moves.",
        "The 9 joins as the right child. It is bigger than the 5, so they swap, and the 9 becomes the root.",
        "The 1 joins under the 2. One comparison, and it stays.",
        "The 7 joins under the 2 as well. It beats the 2 and climbs, but the 9 above stops it.",
    ]),
    ("push_run_b", [
        "The 3 joins under the 5, and stays where it is.",
        "The 8 beats the 5 and climbs one level. The 9 stops it again.",
        "The last value, 6, beats the 1 and climbs to slot 3. The 7 above it is bigger.",
        "Done: 9, 7, 8, 6, 2, 3, 5, 1. A valid max-heap, after 10 comparisons and 4 swaps.",
        "Most pushes needed one comparison or none. On random input, that is the expected case.",
    ]),
    ("pop_code", [
        "Now pop. The maximum is at the root, but we cannot just delete slot 0, because that leaves a hole at the top of the tree.",
        "Instead, swap the root with the last element, and shrink the array by one. The maximum leaves from the end, which is cheap.",
        "Now a small value sits at the root. So we sift it down.",
        "Compare the two children, and pick the bigger one. Then compare the parent with that child. If the parent is not smaller, stop.",
        "Otherwise swap, and continue one level down. That is up to two comparisons per level, so about 2 log n per pop.",
    ]),
    ("pop_run", [
        "Here is the trace of three pops from our heap.",
        "First pop: the 9 swaps with the last element, the 1, and leaves. The 1 sinks below the 8, and then below the 5.",
        "Second pop: the 8 leaves. The 1 comes up again, and sinks past the 7 and the 6.",
        "Third pop: the 7 leaves. This time the 3 comes up, and sinks one level, below the 6.",
        "The pops returned 9, 8 and 7, in order. 21 comparisons and 9 swaps.",
        "Notice that the element moved to the root is almost always small, because it came from the bottom. It nearly always sinks all the way back down.",
    ]),
    ("heapify_idea", [
        "Next: building a heap from n values you already have.",
        "The obvious way is n pushes. Each push costs up to log n, so the worst case is n log n.",
        "Robert Floyd found a better way in 1964. Treat the array as a tree that is wrong everywhere, and fix it from the bottom up.",
        "The leaves, which are half the slots, are already tiny heaps of one element. So start at the last parent, and sift down every parent, back to the root.",
        "Why is that linear? A node can only sink as far as its height. Half the nodes have height zero, a quarter have height one, an eighth have height two, and so on.",
        "That sum adds up to about n swaps in total, and at most 2 n comparisons. Most of the work happens near the leaves, where the paths are short.",
    ]),
    ("heapify_run", [
        "Here is heapify on the same eight values. The last parent is slot 3.",
        "Slot 3 holds the 1. Its only child is the 6, which is bigger, so they swap.",
        "Slot 2 holds the 9, already bigger than both children. Two comparisons, no swap. Then the 2 at slot 1 sinks below the 7.",
        "Finally the root. The 5 sinks below the 9, and then below the 8.",
        "The same heap as the push version, by coincidence: 9, 7, 8, 6, 2, 3, 5, 1. 9 comparisons instead of 10.",
    ]),
    ("build_cost", [
        "Eight values is too small to see the difference. Here are real counts, up to a million values.",
        "On random input, pushing one by one costs about 2.3 comparisons per element, and heapify about 1.9. Both linear in practice.",
        "But sorted input is the worst case for pushing: every new value is the largest so far, and climbs all the way to the root.",
        "For a million sorted values, that is almost 18 million comparisons, which is n log n.",
        "Heapify stays below 2 n on every input: 1999974 comparisons for a million sorted values.",
        "So when you have all the values up front, build the heap in one go. In Rust, that is BinaryHeap from a vector.",
    ]),
    ("bottom_up", [
        "Now a trick from the standard library. Remember: the element moved to the root usually sinks all the way back to the bottom.",
        "So why check the parent at every level? The Rust 1.75 pop calls sift down to bottom instead.",
        "It walks the hole all the way down to a leaf, comparing only the two children at each level. That is one comparison per level, not two.",
        "Then it sifts the element up from that leaf. Because the element is small, this almost always stops after a step or two.",
        "Our demo implements both. Popping a million values took 34.9 million comparisons the classic way, and 18.6 million with the bottom-up way.",
        "The source says it plainly: this is faster when the element is known to be large, which in a max-heap means close to the bottom.",
    ]),
    ("std_heap", [
        "What else is in Rust's BinaryHeap? Here is what the 1.75 source says.",
        "It is a max-heap. The documented costs: push is order 1 expected, pop is order log n, and peek is order 1.",
        "The push cost is expected, averaged over random input. We just saw the bad case: sorted pushes climb all the way up.",
        "Sift up does not swap. It lifts the item out, leaving a hole, moves parents down into the hole, and writes the item once at the end. The comment says a swap would be twice as many moves.",
        "From a vector, it calls rebuild, which is the same bottom-up loop as our heapify: sift down from n over 2, back to 0.",
    ]),
    ("std_api", [
        "peek mut gives you a mutable reference to the top. When that reference is dropped, the heap sifts the root down again.",
        "So replacing the top is one sift down, instead of a pop and a push. Our top k demo uses exactly that.",
        "into sorted vec is an in-place heapsort: swap the root to the end, shrink, sift down. The code from last time.",
        "And for a min-heap, wrap each item in Reverse, which flips the ordering. Or implement Ord yourself.",
    ]),
    ("ties", [
        "Here is BinaryHeap used as a task queue, from the demo. Six jobs, each with a priority from 1 to 3.",
        "With plain priority and name tuples, ties are broken by comparing names. page fault beats keypress only because p comes after k.",
        "A heap is not stable: it does not remember insertion order. Among equal priorities, the order you get back is just whatever the comparisons produce.",
        "The fix is a sequence number. Push priority, then Reverse of a counter, then the job. Equal priorities now come out first in, first out.",
        "The same Reverse trick makes a whole min-heap: peek returns 1, and after pushing 0, pop returns 0.",
    ]),
    ("topk_idea", [
        "Now the classic use. Find the k largest values in a stream that is far too big to sort, or never ends.",
        "Keep the best k seen so far in a heap of size k. But use a min-heap, not a max-heap.",
        "The root of that min-heap is the smallest of the current top k. It is the one to beat.",
        "For each new value: if it is not bigger than the root, throw it away. One comparison, done.",
        "If it is bigger, it replaces the root, and one sift down repairs the heap. That costs at most log k.",
        "The total is order n log k time, and order k memory. For k equals 10, log k is tiny.",
    ]),
    ("topk_run_a", [
        "The trace: a stream of twelve values, and k equals 4. The first four, heapified as a min-heap, are 7, 18, 93 and 42.",
        "Next is 64. It beats the root, 7, so it replaces it, and sinks below the 18 and then below the 42.",
        "Next is 3. It does not beat the root, 18. One comparison, and it is gone.",
        "Next is 77. It replaces the 18, and sinks two levels.",
        "Then 51 replaces the 42, and stays at the root. 29 does not beat 51, and is dropped.",
    ]),
    ("topk_run_b", [
        "88 replaces the 51 at the root, and sinks below the 64 and the 77.",
        "12 is dropped at once. And finally 70 replaces the 64 at the root.",
        "The heap now holds the top four: 93, 88, 77 and 70, in heap order. Sorting four values at the end costs nothing.",
        "25 comparisons in total. Three of the eight values were rejected with a single comparison each.",
    ]),
    ("timing", [
        "Now wall-clock time, measured on a small VPS. Timings there vary from run to run, so look at the ratios.",
        "Building a heap of a million random values: pushing one by one took 47 milliseconds with our heap, and 28 with std.",
        "Heapify took 36 with ours, and 14 with std's from vector. Std's hole instead of swaps is one likely reason it is more than twice as fast.",
        "Popping all million values: 231 milliseconds for our classic sift down, but 178 for our bottom-up version. Fewer comparisons, fewer mispredicted branches.",
        "Std's pop took 177 in this run, the same as our bottom-up version.",
        "And the top 10 of a million values: 4.2 milliseconds with a min-heap of size 10, against 63 to sort everything. About fifteen times faster, with almost no memory.",
    ]),
    ("pitfalls", [
        "Three mistakes to avoid.",
        "One: iterating over a BinaryHeap does not give sorted order. Only pop does, or into sorted vec. The array is only partly ordered.",
        "Two: never change an item's priority while it is inside the heap, for example through a RefCell. The docs call it a logic error. Not undefined behaviour, but the results are unspecified.",
        "And BinaryHeap has no decrease key operation. The common workaround is lazy deletion: push the item again with its new priority, and skip stale entries when they pop.",
        "Three: a heap is not stable. If equal priorities must come out in order, add a sequence number, as we did.",
    ]),
    ("real_world", [
        "Where do heaps show up?",
        "Shortest paths: Dijkstra's algorithm pops the nearest unvisited node from a min-heap, again and again.",
        "Event loops: libuv, under Node, keeps its timers in a binary min-heap, so the next deadline is always at the root.",
        "Merging k sorted files, as in an external sort: a heap of k heads picks the smallest next line in log k.",
        "In C++, std priority queue is a max-heap built on push heap and pop heap. Python has the heapq module, a min-heap on a list.",
        "Not everything is a heap, though. Linux keeps its high-resolution timers in a red-black tree, which also supports fast removal of any timer.",
    ]),
    ("recap", [
        "Let us recap.",
        "A binary heap is a complete tree in an array. Children at 2 i plus 1 and 2 i plus 2, and every parent at least as big as its children.",
        "Push appends and sifts up. Pop swaps the root to the end and sifts down. Both order log n. Peek is order 1.",
        "Heapify sifts down every parent from the bottom up. Under 2 n comparisons, on any input.",
        "Rust's BinaryHeap is a max-heap. It uses a hole instead of swaps, and pops bottom-up. Use Reverse for a min-heap, and a sequence number for ties.",
        "Top k of a stream: a min-heap of size k. Order n log k time, order k memory.",
    ]),
    ("next", [
        "Next in this track: binary search trees.",
        "A heap only knows where the maximum is. A search tree keeps everything in order, so you can find any key, or walk them all sorted.",
        "Insert, search, and the tricky delete with two children, plus what sorted input does to an unbalanced tree.",
        "All the code from today is on the course page, with the commands and their real output.",
        "Thanks for watching.",
    ]),
]
