## The problem

Return `true` if the linked list has a cycle: some node can be reached
again by following `next`.

## How the inputs are written

`head` is shown as `[values, pos]`: the list's values, and the index of the
node the **tail links back to** (`-1` means no cycle). Your function only
gets the head node, exactly like on LeetCode.

## Examples

| head | answer |
|---|---|
| `[[3, 2, 0, -4], 1]` | `true` (tail → node 1) |
| `[[1, 2], 0]` | `true` |
| `[[1], -1]` | `false` |

## Constraints

- `0 <= length <= 10^4` (big tests: 200,000)
- `-10^5 <= Node.val <= 10^5`

## Grading notes

- **O(1) extra memory** (LeetCode's follow-up, required here): no sets or
  maps in the optimal solution. Your brute force can use them.
- No Rust stage: LeetCode doesn't offer this problem in Rust (an owning
  `Box` list can't point back at itself). Rust counts as done for it.
- Duplicate values are common, so compare nodes, not values.
