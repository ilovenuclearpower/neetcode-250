## The problem

Given an unsorted integer array `nums`, return the **smallest positive
integer that is not in it**.

You must use **O(n) time and O(1) extra space**.

## Examples

| nums | answer |
|---|---|
| `[1, 2, 0]` | `3` |
| `[3, 4, -1, 1]` | `2` |
| `[7, 8, 9, 11, 12]` | `1` |

## Constraints

- `1 <= n <= 10^5` (the big tests use 500,000)
- `-2^31 <= nums[i] <= 2^31 - 1`

## Grading notes

- Brute force may do anything (a set, sorting).
- Optimal: the grader rejects sorting and hash sets/maps. It can't see an
  extra array of booleans, but that breaks the O(1) space rule, which is the
  whole point of this Hard. Don't cheat yourself!
- Watch for `int` overflow if you compute `v - 1` or `v + 1` on extreme values.
