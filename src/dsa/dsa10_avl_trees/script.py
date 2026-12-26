"""dsa10: Self-balancing trees, AVL. All output is real (demo/run.sh on a small VPS: Ubuntu
24.04, rustc 1.75, 2 vCPU Xeon E5-2680 v4; captured in demo/out.txt). The tree animations
replay the TRACE lines in demo/out/*.txt. Balance factor here = height(right) - height(left).
Sources: Wikipedia, AVL tree (Adelson-Velsky and Landis, 1962; height bound; one single or
double rotation repairs an insert, a delete may need more on the way up); kernel.org
core-api/rbtree (red-black trees need at most two rotations for an insert and three for a
delete, lookup slightly slower than AVL; users: high-resolution timers, epoll, and others);
Rust BTreeMap documentation (one allocation per BST node, B-1 to 2B-1 elements per node).
The minimum node counts are computed by the demo. From memory and hedged: the height bound of
red-black trees, about 2 log2 n."""

SCENES = [
    ("intro", [
        "Last time we built a binary search tree, and broke it with the simplest input there is: sorted keys.",
        "Today we repair it. An AVL tree notices when one side gets too deep, and fixes it at once, with a rotation.",
        "It is the oldest self-balancing tree. Adelson-Velsky and Landis published it in 1962, and the three letters are their initials.",
        "We write it in Rust, trace every comparison, every balance check and every rotation, and replay them.",
        "At the end, we insert the keys 1 to 15 in order, the worst case from last time, and get a perfect tree.",
        "All the numbers come from a small VPS, with Rust 1.75 and only the standard library.",
    ]),
    ("problem", [
        "Here is the problem again. The keys 1 to 15, inserted in order, into a plain search tree.",
        "Every key goes to the far right. The height is 15, and building it takes 105 comparisons.",
        "And here are the same keys, in the same order, in an AVL tree. The height is 4, with 45 comparisons.",
        "Both are valid search trees. In both, reading from left to right gives sorted order.",
        "So we are free to change the shape, as long as we keep the order. That freedom is the whole idea.",
    ]),
    ("invariant", [
        "First, the rule. For every node, the heights of its two subtrees may differ by at most one.",
        "The height is the number of levels. An empty tree has height 0, and a leaf has height 1.",
        "The balance factor is the height of the right side, minus the height of the left side. It is the small number next to each node.",
        "Zero means equal. Plus 1 means that the right side is one level deeper, and minus 1 means the left side.",
        "Plus 2 or minus 2 breaks the rule, and I draw those nodes in red.",
        "The other colours: yellow is a comparison, green a balance check, and purple a pointer that changes.",
    ]),
    ("limit", [
        "Is this weak rule enough? It allows a difference of one at every node, and that could add up.",
        "So turn the question around. How few nodes can a tree of a given height have?",
        "The thinnest tree has a root, one side of height h minus 1, and the other side of height h minus 2. So the minimum is the sum of those two, plus 1.",
        "1, 2, 4, 7, 12, 20. It grows like the Fibonacci numbers, so it grows exponentially.",
        "A tree of height 28 needs at least 832,000 nodes, and height 29 needs more than a million. So with a million keys, the height is never more than 28.",
        "With a billion keys, it is at most 42. In general, about 1.44 times the logarithm, and that is guaranteed for any input.",
    ]),
    ("rotate", [
        "Now the tool for the repair: the rotation. Here, inserting 10 makes the left side of 50 too deep. Minus 2.",
        "The left child, 30, comes up. 50 goes down to the right.",
        "And 40? It was the right child of 30, but that place is now taken by 50. 40 is larger than 30 and smaller than 50, so it fits exactly to the left of 50.",
        "Look at the columns. No node has moved to the left or to the right. The order is the same as before.",
        "Three links changed, however large the subtrees are. A rotation costs constant time.",
    ]),
    ("rotate_code", [
        "In Rust, a node now stores its height as well. The balance is computed from the two children.",
        "rotate_right gets the link that owns the subtree. It takes the old top out, and then its left child.",
        "The middle subtree changes sides: from the right of the new top, to the left of the old one.",
        "Then the old top becomes the right child of the new one, and the new one goes into the link.",
        "The order of the two updates matters. The old top is now the lower node, so its height must be computed first.",
        "Every step moves a box. If you forget one, the subtree is dropped, but nothing is left dangling. rotate_left is the mirror image.",
    ]),
    ("single", [
        "When do we use which rotation? There are four cases, and two of them are easy.",
        "30, 20, 10. The left side is too deep, and the new key is on the left of the left child. One rotation to the right.",
        "10, 20, 30 is the mirror image. The right side is too deep, on the outside. One rotation to the left.",
        "In both cases the three nodes form a straight line, and the middle key comes up.",
    ]),
    ("bug", [
        "Now a different order: 30, 10, 20. The left side is too deep again, but this time the path has a bend.",
        "Let's use the same single rotation, and see what happens.",
        "10 comes up, 30 goes down, and 20 moves below 30. The root now says plus 2. The tree is not repaired, only mirrored.",
        "The deep part is the middle subtree, and a single rotation only hands it over to the other side.",
        "Forgetting this case is the classic AVL bug. Nothing crashes, and every lookup still works. The tree is just slowly getting deeper.",
    ]),
    ("double", [
        "The fix takes two rotations. First, straighten the bend.",
        "Rotate the child, 10, to the left. Now 20 is in the middle of a straight line, and we know this case already.",
        "Rotate 30 to the right. 20 is on top, and everything is at zero.",
        "The mirror image is 10, 30, 20: first the child to the right, then the top to the left.",
        "In both cases, the middle key of the three ends up on top.",
    ]),
    ("double_run", [
        "Here is the double rotation inside a larger tree. We insert 55.",
        "It goes below 50. On the way back up, 60 has minus 1, and the root, 40, has plus 2. The signs differ, so the path has a bend.",
        "First, 60 rotates to the right. 50 comes up, and 55 moves over to 60. For a moment, 50 itself is at plus 2, which is fine, because we are not finished.",
        "Then 40 rotates to the left, and 50 is the new root. The height is 3 again, as it was before the insert.",
        "That last point is important. For the nodes above, nothing has changed, so there is nothing more to do.",
    ]),
    ("fix_code", [
        "All four cases fit in one function, fix. It gets the link of a node whose subtree has just changed.",
        "Compute the new height, and look at the balance. Between minus 1 and plus 1, no rotation is needed.",
        "Plus 2: the right side is too deep. If the right child leans to the left, there is a bend, and we rotate the child first. Then rotate the node to the left.",
        "Minus 2 is the mirror image.",
        "The return value says whether the height of this subtree has changed. If not, the nodes above cannot be affected, and we can stop.",
    ]),
    ("insert_code", [
        "Insert uses recursion this time. The reason: we have to come back up the same path, and check each node on it.",
        "At an empty link, create the node, and return true, because this subtree is now higher.",
        "Otherwise compare, and go left or right, as before.",
        "Then, on the way back, call fix, but only if the subtree below has changed its height.",
        "The recursion is not dangerous here. The tree is never deeper than 28 levels for a million keys, so neither is the stack.",
        "And contains is the same loop as last time. Balancing costs nothing when you only search.",
    ]),
    ("seq_a", [
        "Now the big replay: the keys 1 to 15, in order. With 1, 2 and 3, the first rotation makes 2 the root.",
        "4 is fine. 5 goes below 4, and 3 is at plus 2. A small rotation deep in the tree, and the root is not involved.",
        "6 travels all the way back up. Every node is within the limit, until the root. 2 goes down, 4 becomes the root, and 3 changes sides.",
        "7 needs one more small rotation. Seven keys, three full levels. That is a perfect tree.",
    ]),
    ("seq_b", [
        "8 starts a new level, and nobody is out of balance yet. 9 goes below 8, and now 7 is at plus 2. A small rotation, and 8 comes up.",
        "10: this time the node 6 is too deep on the right. 8 comes up, and takes 6 with it. 7 changes sides.",
        "11 is again a small one, at the bottom right. You can see the pattern: the work happens where the keys arrive.",
        "12 goes all the way to the root. 4 is at plus 2, so 8 becomes the third root of this tree, and 6 moves over to 4.",
    ]),
    ("seq_c", [
        "13 goes past 8, 10, 11 and 12, to the far right. Now 11 is at plus 2, so it goes down, and 12 comes up.",
        "14: a larger one. 12 comes up again, and 11 changes sides to 10.",
        "15 goes to the very end. 13 is at plus 2. One last small rotation, and 14 comes up.",
        "15 keys, 4 levels, and every balance factor is zero. It took 11 rotations, all of them to the left, because we always added on the right.",
        "The worst input for a plain tree gives a perfect tree here.",
    ]),
    ("remove_run", [
        "Deleting works as in the last video, with the same three cases. Then fix runs on the way back up. But there is one difference.",
        "This is the thinnest tree of height 5, with only 12 nodes. Every inner node leans to the left. We remove 12, on the short side.",
        "11 is now at minus 2, and a rotation repairs it. But this subtree has become one level lower.",
        "So the root is out of balance as well, and needs a second rotation.",
        "An insert needs at most one repair, single or double. A delete can need one on every level, so up to O of log n rotations.",
        "The tree has lost one level. For the thinnest tree, removing a single key can be enough for that.",
    ]),
    ("test", [
        "Code like this is easy to get almost right. So the demo has a test that you can copy.",
        "The check function visits every node, and tests three things: the order, the stored height, and the balance.",
        "Then 200,000 random inserts and removes, compared with a BTreeSet after every step.",
        "The test passes. A wrong stored height, or a forgotten double rotation, would fail here, although all the lookups still give the right answer.",
    ]),
    ("scale", [
        "How does it scale? A million sorted keys: height 20, which is the minimum. Shuffled: height 24, far below the limit of 28.",
        "Without balancing, the shuffled keys gave a height of 53. That is the last line.",
        "The price is about 0.7 rotations per insert for shuffled keys, and one for sorted keys.",
        "And sorted input is no longer a disaster. 10,000 keys take 2.1 seconds in the plain tree, and 1.7 milliseconds in the AVL tree.",
    ]),
    ("time", [
        "And with shuffled keys, against the plain tree and the standard library? A million keys, measured on a small VPS.",
        "A lookup takes 867 nanoseconds in the AVL tree, and 1177 in the plain one. Some gain, but not a dramatic one, because random input was already fairly good.",
        "Inserting takes about the same time in both. The shorter paths pay for the rotations.",
        "But BTreeSet needs only 358 nanoseconds per lookup, and 338 per insert. Balancing the tree does not remove the cache misses. There is still one allocation for every key.",
        "So the AVL tree is not about being faster on average. It is about removing the worst case.",
    ]),
    ("others", [
        "Where does this fit in the real world?",
        "The better known relative is the red-black tree. Its rule is looser, so the tree can get deeper, up to about twice the logarithm.",
        "In return, it needs fewer rotations: at most two for an insert, and three for a delete, according to the Linux kernel documentation.",
        "The kernel uses red-black trees in many places, for example for high-resolution timers, and for the file descriptors in epoll.",
        "In the kernel, the node is part of your own struct, so there is no extra allocation. That is a good reason for a binary tree.",
        "And Rust's BTreeMap goes the other way, with many keys side by side in each node. For an ordinary sorted map in Rust, use that one.",
    ]),
    ("recap", [
        "To recap. In an AVL tree, the two subtrees of every node differ by at most one level.",
        "That limits the height to about 1.44 times the logarithm, whatever the input is.",
        "A rotation changes three links, and keeps the order. A straight line needs one, a bend needs two.",
        "After an insert, one repair is enough. After a delete, continue up the path until the height no longer changes.",
        "That completes the first ten videos on data structures: from arrays and hash tables to balanced trees. The next plan continues with tries, graphs and more.",
        "The code, the traces and the output are on the course page. Thanks for watching.",
    ]),
]
