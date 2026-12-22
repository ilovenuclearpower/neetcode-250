## The problem

You get an array of `k` linked lists, each sorted ascending. Merge them all
into one sorted list and return it.

## Examples

| lists | answer |
|---|---|
| `[[1, 4, 5], [1, 3, 4], [2, 6]]` | `[1, 1, 2, 3, 4, 4, 5, 6]` |
| `[]` | `[]` |
| `[[]]` | `[]` |

## Constraints

- `0 <= k <= 10^4`, total nodes `<= 10^4` (big tests: 5,000 lists, 200,000 nodes)
- `-10^4 <= Node.val <= 10^4`

## Grading notes

- The big tests have thousands of lists, so merging them one by one
  (O(k · N)) is too slow. Aim for O(N log k).
