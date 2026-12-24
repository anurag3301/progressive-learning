"""dsa09: Binary search trees. All output is real (demo/run.sh on a small VPS: Ubuntu 24.04,
rustc 1.75, 2 vCPU Xeon E5-2680 v4; captured in demo/out.txt). The tree animations replay the
TRACE lines in demo/out/*.txt.
Sources: rust 1.75.0 library/alloc/src/collections/btree/map.rs (struct docs: a binary search
tree is "the optimal choice for a sorted map" in theory, but every element is "stored in its
own individually heap-allocated node"; B-tree nodes hold "B-1 to 2B-1 elements in a contiguous
array"; "performs naive linear search") and node.rs (B = 6, CAPACITY = 11). Random insertion:
expected depth at most 2 ln n + O(1), height about 4.311 ln n (Wikipedia, Random binary tree).
From memory and hedged: the kernel's red-black tree users."""

SCENES = [
    ("intro", [
        "In the last video of this track, a heap knew the maximum, and not much else. Today's structure keeps everything in order.",
        "A binary search tree. It can find, insert and delete a key by walking down one path from the root.",
        "We write it in Rust, with a trace line for every comparison and every pointer change, and replay those traces.",
        "The interesting part is deletion, and one case in particular: a node with two children.",
        "Then we feed the tree sorted input, and watch it fall apart into a linked list.",
        "All the numbers come from a small VPS, with Rust 1.75 and nothing but the standard library.",
    ]),
    ("problem", [
        "Why do we need another structure? Look at what we have.",
        "A sorted Vec finds a key fast, with binary search. But inserting in the middle shifts everything after it.",
        "A hash table is fast at both. But it has no order. Ask for the smallest key, or for all keys between 40 and 60, and it has to look at everything.",
        "What we want is a sorted collection that is cheap to change.",
        "The idea: keep the decisions of a binary search, but store them as pointers. Then an insert only changes one pointer, and nothing has to shift.",
    ]),
    ("invariant", [
        "Here is the example we use for the whole video. Ten keys, with 50 at the root.",
        "One rule holds at every node. Everything in the left subtree is smaller, and everything in the right subtree is larger.",
        "Everything in the subtree, not just the child. 45 is three levels down, but it is still smaller than 50.",
        "I draw every key in its own column, sorted from left to right. So a node in this picture only ever moves up or down.",
        "The colours: yellow is a comparison, purple is a pointer that changes, green is a visited node, and red is a node being freed.",
    ]),
    ("node", [
        "In Rust, a node is a key and two links. A link is an optional box: either nothing, or an owned node on the heap.",
        "Each node has exactly one owner, the link above it. That fits a tree perfectly, and there is no reference counting.",
        "The tree itself is the root link, plus a counter for comparisons and our tracer.",
        "The price is one heap allocation for every key. Remember that for the benchmark.",
    ]),
    ("insert_code", [
        "Insert walks down with one variable called link. It is a mutable reference to a link, not to a node.",
        "While the link holds a node, compare. Smaller: go to the left link. Larger: go to the right link.",
        "Equal means that the key is already there, so we return false. This tree is a set.",
        "When the loop ends, link refers to an empty slot, and that is exactly the place where the new key belongs. One assignment, and we are done.",
        "Because we hold the slot itself, the empty tree is not a special case. The root is just another link.",
    ]),
    ("build_run", [
        "Now the replay. 50 becomes the root. 30 is smaller and goes left, 70 is larger and goes right.",
        "20, 40, 60 and 80 each need two comparisons. The third level is full now.",
        "35 goes left at 50, right at 30, and left at 40.",
        "45 takes the same path, but ends on the right side of 40. And 65 goes below 60.",
        "Ten nodes, 19 comparisons, and a height of 4. No node ever moved. A new key always becomes a leaf.",
    ]),
    ("search_run", [
        "Search is the same walk without the assignment. Let's look for 45.",
        "50, 30, 40, 45. Found, after four comparisons. Each step to the next node discarded a whole subtree.",
        "Now 62, which is not in the tree. 50, 70, 60, 65, and then an empty link. So the answer is no.",
        "Also four comparisons. The cost of any operation is the length of the path, so the height of the tree is the number that matters.",
        "And one more thing. The empty link where a search fails is exactly where that key would be inserted.",
    ]),
    ("walk_run", [
        "Now the feature a hash table cannot offer. Visit the left subtree, then the node, then the right subtree. This is the in-order traversal.",
        "The recursion goes down to the leftmost node first, and then the keys come out one by one.",
        "20, 30, 35, 40, 45, 50, 60, 65, 70, 80. In sorted order, without sorting anything.",
        "In our picture that is simply left to right. Each node is visited once, so the whole walk costs O of n.",
    ]),
    ("range_run", [
        "A small change turns this into a range query. Give me all keys from 42 to 66.",
        "At each node, go left only if smaller keys can still be in the range, and right only if larger ones can.",
        "At 30, everything on the left is too small, so 20 is never touched. At 40, the same happens to 35. And at 70, nothing on the right is looked at.",
        "Four results, and we looked at seven of the ten nodes. In a big tree the saving is far larger: about the height, plus the number of results.",
        "This is what a database index does for a query with between, although with a different kind of tree.",
    ]),
    ("remove_cases", [
        "Deleting is harder, because the node may have children, and they must go somewhere. There are three cases.",
        "No children: the link above it becomes empty.",
        "One child: the child takes the node's place, and brings its whole subtree along.",
        "Two children: there are two subtrees, but only one link above. We need a key that can stand between them.",
        "That is the next larger key, the in-order successor. It is the smallest key of the right subtree: go right once, then left as far as possible.",
        "It is larger than everything on the left, and smaller than everything else on the right. And it has no left child, so it is easy to take out.",
    ]),
    ("remove_code", [
        "In the code, link again refers to the slot that owns the node, and take pulls the node out and leaves nothing behind.",
        "Then one match on both children covers all the cases.",
        "Nothing on either side: the slot stays empty. One child: put it into the slot.",
        "Two children: take min detaches the smallest node of the right subtree, and also returns what is left of that subtree.",
        "That node adopts both subtrees, and goes into the slot. No key is copied. We move the boxes themselves.",
        "In C, this function is a famous source of bugs: a lost subtree, or a node freed twice. Here, the compiler checks that each box has exactly one owner.",
    ]),
    ("remove_run_a", [
        "Replay the easy cases. Remove 20: two steps down, and it is a leaf, so it just disappears.",
        "Remove 30. It has only a right child now, 40. The link from 50 is changed to point to 40, and the subtree moves up one level.",
        "35 and 45 came along without being touched. One pointer changed, and three nodes are one step closer to the root.",
    ]),
    ("remove_run_b", [
        "Now remove 50, the root, with two children.",
        "Find the successor: right to 70, then left to 60. 60 has no left child, so it is the smallest key on that side.",
        "60 may still have a right child, and here it does. So 65 takes the place of 60, below 70.",
        "Then 60 becomes the root, and adopts 40 on the left and 70 on the right. Finally, 50 is freed.",
        "In order, the keys are still sorted: 35, 40, 45, 60, 65, 70, 80. Four pointer changes, whatever the size of the tree.",
    ]),
    ("order", [
        "So every operation costs one path. But how long is a path?",
        "Take the keys 1 to 7, and insert 4 first, then 2 and 6, then the rest.",
        "A perfect tree. Height 3, and 10 comparisons in total.",
        "Now the same keys in sorted order: 1, 2, 3, 4, and so on. Each new key is larger than everything before it, so it always goes to the far right.",
        "Height 7, and 21 comparisons. This is still a valid search tree, but it is also a linked list.",
        "The shape depends only on the insertion order. And sorted input is not exotic: think of timestamps, or ids from a counter.",
    ]),
    ("sorted_cost", [
        "How bad is it? Insert n keys, once shuffled, and once sorted.",
        "With 20,000 shuffled keys, the tree is built in 4.6 milliseconds. With the same keys sorted, it takes 3.8 seconds.",
        "And it grows quadratically. When n doubles, the sorted case takes about four times as long, or more once the list falls out of the fast caches.",
        "There is a second danger. Dropping a Box drops its children recursively, one stack frame per level. A tree that is a hundred thousand levels deep can overflow the stack.",
        "That is why our tree has its own Drop, with an explicit list of links instead of recursion.",
    ]),
    ("depth", [
        "And with random input? Here is the shape for a thousand up to a million shuffled keys.",
        "At a million keys, the height is 53, and the average depth is 26.6.",
        "A perfect tree would need about 20 levels. So the average path is only a third longer than ideal.",
        "This matches the theory: for random insertion, the expected depth is about 2 times the natural logarithm of n, which is 1.39 times log 2 of n.",
        "So a plain search tree is fine on average. But the promise only holds if the input really is random, and nobody guarantees that.",
    ]),
    ("time", [
        "Now against the standard library. Half a million lookups in a million keys, measured on a small VPS.",
        "Our tree needs 1131 nanoseconds per lookup. Binary search in a sorted Vec needs 249, BTreeSet 289, and HashSet 87.",
        "The tree does about 27 comparisons, and the binary search about 20. That does not explain the difference.",
        "Memory does. Every node is its own allocation, somewhere on the heap, so most steps down the tree are a cache miss.",
        "The documentation of BTreeMap says the same: a binary search tree is the optimal choice in theory, but very inefficient on modern computers.",
        "So Rust uses a B-tree, with up to 11 keys side by side in each node. It has fewer levels, and fewer cache misses.",
    ]),
    ("check", [
        "One classic mistake, which is also a classic interview question: check whether a tree is a valid search tree.",
        "The obvious test compares each node with its two children. Look at this tree. 60 is a fine right child for 30.",
        "But it is in the left subtree of 50, and 60 is larger than 50. A search for 60 goes right at 50, and never finds it.",
        "The simple check says true. The correct one passes bounds down: everything below here must lie between a low and a high limit. It says false.",
        "The rule is about whole subtrees, not about neighbours.",
    ]),
    ("recap", [
        "To recap. A binary search tree stores the decisions of a binary search as pointers: smaller on the left, larger on the right.",
        "Search, insert and delete walk one path, so they cost O of the height. In-order traversal gives sorted output, and range queries skip whole subtrees.",
        "To delete a node with two children, replace it with its successor, the smallest key on its right.",
        "Random input gives a height of a few times log n. Sorted input gives a linked list, and quadratic time.",
        "Next in this track, we fix that. An AVL tree notices when one side gets too deep, and repairs it with a rotation.",
        "The code, the traces and the output are on the course page. Thanks for watching.",
    ]),
]
