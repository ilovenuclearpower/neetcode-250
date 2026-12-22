## The problem

Given the `head` of a singly linked list, reverse it and return the new head.

## Examples

| head | answer |
|---|---|
| `[1, 2, 3, 4, 5]` | `[5, 4, 3, 2, 1]` |
| `[1, 2]` | `[2, 1]` |
| `[]` | `[]` |

## Constraints

- `0 <= length <= 5000` (the big tests use 200,000)
- `-5000 <= Node.val <= 5000`

## Grading notes

- Lists are shown as their values, front to back. `[]` is an empty list (`None`/`null`).
- Big tests are 200,000 nodes long. A recursive solution in Python and Java
  gets a big stack here, like LeetCode does, but think about what happens
  without one.

## Follow-up

Can you do it both iteratively and recursively?
