## The problem

The list is `L0 → L1 → … → Ln-1 → Ln`. Rearrange it **in place** to

`L0 → Ln → L1 → Ln-1 → L2 → Ln-2 → …`

Change the links, not the values. Nothing is returned.

## Examples

| head | after |
|---|---|
| `[1, 2, 3, 4]` | `[1, 4, 2, 3]` |
| `[1, 2, 3, 4, 5]` | `[1, 5, 2, 4, 3]` |

## Constraints

- `1 <= length <= 5 * 10^4` (the big tests use 200,000)
- `1 <= Node.val <= 1000`

## Grading notes

- The grader checks the list starting from the head you were given.
