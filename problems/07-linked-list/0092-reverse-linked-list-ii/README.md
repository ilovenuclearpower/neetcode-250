## The problem

Reverse the nodes from position `left` to position `right` (1-indexed,
inclusive) and return the head.

## Examples

| head | left | right | answer |
|---|---|---|---|
| `[1, 2, 3, 4, 5]` | `2` | `4` | `[1, 4, 3, 2, 5]` |
| `[5]` | `1` | `1` | `[5]` |

## Constraints

- `1 <= length <= 500` (the big tests use 200,000)
- `1 <= left <= right <= length`, `-500 <= Node.val <= 500`

## Follow-up

Can you do it in one pass?
