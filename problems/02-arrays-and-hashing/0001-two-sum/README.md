## The problem

You get an integer array `nums` and an integer `target`. Exactly one pair of
**different positions** `i != j` has `nums[i] + nums[j] == target`. Return
those two indices, in either order.

## Examples

| nums | target | answer |
|---|---|---|
| `[2, 7, 11, 15]` | `9` | `[0, 1]` |
| `[3, 2, 4]` | `6` | `[1, 2]` |
| `[3, 3]` | `6` | `[0, 1]` (same value, different positions) |

## Constraints

- `2 <= nums.length <= 10^4` (the big tests use 200,000)
- `-10^9 <= nums[i], target <= 10^9`
- Exactly one valid answer exists.

## Grading notes

- The order of the two indices doesn't matter.
