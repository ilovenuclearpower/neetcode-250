## The problem

Remove the `n`-th node **from the end** of the list and return the head.

## Examples

| head | n | answer |
|---|---|---|
| `[1, 2, 3, 4, 5]` | `2` | `[1, 2, 3, 5]` |
| `[1]` | `1` | `[]` |
| `[1, 2]` | `1` | `[1]` |

## Constraints

- `1 <= length <= 30` (the big tests use 200,000), `1 <= n <= length`
- `0 <= Node.val <= 100`

## Follow-up

Can you do it in one pass?
