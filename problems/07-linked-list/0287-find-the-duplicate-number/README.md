## The problem

`nums` has `n + 1` integers, each in `[1, n]`. Exactly one value appears
more than once (possibly many times). Return it.

**You must not modify `nums`, and you may only use O(1) extra space.**

## Examples

| nums | answer |
|---|---|
| `[1, 3, 4, 2, 2]` | `2` |
| `[3, 1, 3, 4, 2]` | `3` |
| `[3, 3, 3, 3, 3]` | `3` |

## Constraints

- `1 <= n <= 10^5` (the big tests use 200,000)
- one repeated value

## Grading notes

- The grader checks that `nums` comes back unmodified, for brute force too
  (sort a copy if you sort).
- Your brute force may use a set or sorting; the optimal solution may not
  (the grader checks). It's in the Linked List zone for a reason.
