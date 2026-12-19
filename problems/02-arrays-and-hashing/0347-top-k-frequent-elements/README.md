## The problem

Return the `k` values that appear **most often** in `nums`, in any order.
The answer is guaranteed to be unique.

## Examples

| nums | k | answer (any order) |
|---|---|---|
| `[1, 1, 1, 2, 2, 3]` | `2` | `[1, 2]` |
| `[1]` | `1` | `[1]` |

## Constraints

- `1 <= nums.length <= 10^5` (the big tests use about 200,000)
- `-10^4 <= nums[i] <= 10^4`
- `1 <= k <=` number of distinct values

## Grading notes

- Order doesn't matter.
- Stretch goal: better than O(n log n).
