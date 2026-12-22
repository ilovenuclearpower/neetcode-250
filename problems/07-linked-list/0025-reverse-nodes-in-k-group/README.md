## The problem

Reverse the nodes of the list `k` at a time and return the head. A final
group with fewer than `k` nodes stays as it is. Change links, not values.

## Examples

| head | k | answer |
|---|---|---|
| `[1, 2, 3, 4, 5]` | `2` | `[2, 1, 4, 3, 5]` |
| `[1, 2, 3, 4, 5]` | `3` | `[3, 2, 1, 4, 5]` |

## Constraints

- `1 <= k <= n <= 5000` (big tests: 200,000), `0 <= Node.val <= 1000`

## Follow-up

Can you do it with O(1) extra memory?
