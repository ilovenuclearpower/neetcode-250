# Safe Services (solo): my notes

Fill this in after your optimal Python passes and before you translate.
Write it for yourself in a month. The grader only checks that every
section has something in it; the quiz is with Claude.

## Pattern
<!-- Which technique is this? e.g. hash map lookup, two pointers, prefix sums -->
1. Standard depth-first search to find cycles - see problem 9001.

## Key insight
<!-- One or two sentences: why does the optimal solution work? -->
Regular cycle detection tells you exactly what the cycle is, we need to preserve additional information.
In particular, we need to preserve whether or not a node is bad. The regular variant tracks which nodes are part of the cycle.
This is because since we don't have a guarantee that there is one connected component, any edge can "lead in" to a cycle.
Additionally, when we do our path returns - we include the whole path in our "bad" update, not the whole cycle.

## Brute force vs optimal
<!-- What does the brute force waste, and how does the optimal avoid it? -->
I have no idea what the brute force is here.

## Complexity
- Space: O(V) - we keep seen nodes and bad nodes, that's at least O(V). Path is an additional O(V)
- Time: O(V+E) - we visit each node and edge exactly once.

## Edge cases
<!-- Which inputs could break it, and how does your code handle them? -->
1. Edges that "lead in" to the cycle that aren't included in the original detection.
Detected by holding "bad" in memory.
