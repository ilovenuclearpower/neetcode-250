## The problem

You get the heads of two **sorted** (non-decreasing) linked lists. Splice
their nodes together into one sorted list and return its head.

## Examples

| list1 | list2 | answer |
|---|---|---|
| `[1, 2, 4]` | `[1, 3, 4]` | `[1, 1, 2, 3, 4, 4]` |
| `[]` | `[]` | `[]` |
| `[]` | `[0]` | `[0]` |

## Constraints

- `0 <=` each length `<= 50` (the big tests use 100,000 each)
- `-100 <= Node.val <= 100`, both lists sorted

## Grading notes

- Only the values are checked, but the intent is to reuse the existing nodes.
