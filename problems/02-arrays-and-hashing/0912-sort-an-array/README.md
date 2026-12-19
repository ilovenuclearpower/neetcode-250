## The problem

Sort `nums` in ascending order and return it, **without any built-in sort**,
in `O(n log n)` time.

## Examples

| nums | answer |
|---|---|
| `[5, 2, 3, 1]` | `[1, 2, 3, 5]` |
| `[5, 1, 1, 2, 0, 0]` | `[0, 0, 1, 1, 2, 5]` |

## Constraints

- `1 <= n <= 5 * 10^4` (the big tests use 100,000)
- `-5 * 10^4 <= nums[i] <= 5 * 10^4`

## Grading notes

- **Brute force**: any correct sort, including the built-in one. Or write
  bubble/insertion sort for practice.
- **Optimal and translations**: library sorts, heaps and sorted containers
  are rejected. An O(n^2) sort will fail the speed tests.
- Watch out for quicksort on inputs with many equal values: a naive
  partition goes quadratic. The big tests include that case.
