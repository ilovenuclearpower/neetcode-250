## The problem

Remove every occurrence of `val` from `nums` **in place**, and return `k`,
the number of elements that are not `val`.

After your function runs, the first `k` slots of `nums` must hold exactly the
values that aren't `val` (in any order). Whatever is left after slot `k`
doesn't matter.

## Examples

| nums | val | return | first k of nums (any order) |
|---|---|---|---|
| `[3, 2, 2, 3]` | `3` | `2` | `[2, 2]` |
| `[0, 1, 2, 2, 3, 0, 4, 2]` | `2` | `5` | `[0, 1, 4, 0, 3]` |

## Constraints

- `0 <= nums.length <= 100` (the big tests use 500,000)
- `0 <= nums[i] <= 50`, `0 <= val <= 100`

## Grading notes

- In-place means you modify the array you were given. In Rust that's the
  `&mut Vec<i32>`; don't build a new vector and return it.
