## The problem

`nums` holds only `0`, `1` and `2` (red, white, blue). Sort it **in place**
so all 0s come first, then 1s, then 2s, without a library sort.

## Examples

| nums | after |
|---|---|
| `[2, 0, 2, 1, 1, 0]` | `[0, 0, 1, 1, 2, 2]` |
| `[2, 0, 1]` | `[0, 1, 2]` |

## Constraints

- `1 <= n <= 300` (the big tests use 500,000)
- `nums[i]` is `0`, `1` or `2`

## Grading notes

- Return nothing; the grader looks at `nums` after your function runs.
- Brute force may use the built-in sort. The optimal solution may not.
- Stretch goal: a single pass with O(1) extra space.
