## The problem

Given an unsorted integer array `nums`, return the length of the longest run
of **consecutive values** (like `4, 5, 6, 7`) that you can form from its
elements. The values don't have to be next to each other in `nums`.

Your algorithm must run in **O(n)** time.

## Examples

| nums | answer | why |
|---|---|---|
| `[100, 4, 200, 1, 3, 2]` | `4` | `1, 2, 3, 4` |
| `[0, 3, 7, 2, 5, 8, 4, 6, 0, 1]` | `9` | `0` through `8` |
| `[]` | `0` | |

## Constraints

- `0 <= n <= 10^5` (the big tests use 200,000)
- `-10^9 <= nums[i] <= 10^9`

## Grading notes

- Brute force may sort. The optimal solution may not (the grader rejects it).
- The big tests include one huge shuffled run, which catches the classic
  "walk from every number" mistake.
