## The problem

Given an integer array `nums` of length `n`, return an array of length `2n`
that is `nums` followed by another copy of `nums`.

## Examples

| nums | answer |
|---|---|
| `[1, 2, 1]` | `[1, 2, 1, 1, 2, 1]` |
| `[1, 3, 2, 1]` | `[1, 3, 2, 1, 1, 3, 2, 1]` |

## Constraints

- `1 <= n <= 1000` (the big tests use 500,000)
- `1 <= nums[i] <= 1000`

## Grading notes

- This is a warm-up, so the obvious solution is the optimal one and there's
  no brute force stage. Use it to get used to the loop: solve, notes,
  translate, `neet grade`.
