## The problem

Each node has `val`, `next`, and `random`: a pointer to any node in the
list, or null. Return a **deep copy**: brand-new nodes whose `next` and
`random` pointers mirror the original's, pointing only at new nodes.

## How the inputs are written

The list is shown as `[[val, random_index], ...]`, where `random_index` is
the position the `random` pointer goes to, or `null`. Your function gets
the head `Node`, exactly like on LeetCode.

## Examples

| head | answer |
|---|---|
| `[[7, null], [13, 0], [11, 4], [10, 2], [1, 0]]` | the same shape, in new nodes |
| `[[1, 1], [2, 1]]` | `[[1, 1], [2, 1]]` |
| `[]` | `[]` |

## Constraints

- `0 <= n <= 1000` (big tests: 100,000), `-10^4 <= Node.val <= 10^4`

## Grading notes

- The grader overwrites the original nodes' values right after your call.
  If your "copy" reuses any original node, its value comes out wrong.
- No Rust stage: LeetCode doesn't offer this problem in Rust.
