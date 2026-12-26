# LRU Warm-up I: Recency List: my notes

Fill this in after your optimal Python passes and before you translate.
Write it for yourself in a month. The grader only checks that every
section has something in it; the quiz is with Claude.

## Pattern

1. Linked List allow (by default) O(1) append, pop and O(N) search, removal.
2. Auxiliary Map (HashMap/Associative List) allow (via pointers) O(1) search, removal.
<!-- Which technique is this? e.g. hash map lookup, two pointers, prefix sums -->

## Key insight

1. Linked List allow (by default) O(1) append, pop and O(N) search, removal.
2. Auxiliary Map (HashMap/Associative List) allow (via pointers) O(1) search, removal.
<!-- One or two sentences: why does the optimal solution work? -->

## Brute force vs optimal

1. Skipped right to Optimal
<!-- What does the brute force waste, and how does the optimal avoid it? -->

## Complexity

- Time: O(1)
- Space: O(N) - N is the total number of keys.

## Edge cases
<!-- Which inputs could break it, and how does your code handle them? -->
1. Empty lists.
2. Popping a node that doesn't exist.
3. Repeated touches of the same nodes.
