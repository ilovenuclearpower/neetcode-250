## The problem

Return an array `answer` where `answer[i]` is the product of every element
of `nums` **except** `nums[i]`. Do it in **O(n)** time and **without
division**.

## Examples

| nums | answer |
|---|---|
| `[1, 2, 3, 4]` | `[24, 12, 8, 6]` |
| `[-1, 1, 0, -3, 3]` | `[0, 0, 9, 0, 0]` |

## Constraints

- `2 <= n <= 10^5` (the big tests use 200,000)
- `-30 <= nums[i] <= 30`
- Every prefix and suffix product fits in a 32-bit int.

## Grading notes

- The grader rejects any `/` in your optimal code (comments excluded).
- Think about zeros: one zero, two zeros.
- Stretch goal: O(1) extra space, not counting the output array.
