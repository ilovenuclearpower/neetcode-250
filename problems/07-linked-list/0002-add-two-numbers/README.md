## The problem

Two non-negative integers are stored as linked lists of digits, **least
significant digit first**. Return their sum in the same form.

## Examples

| l1 | l2 | answer | because |
|---|---|---|---|
| `[2, 4, 3]` | `[5, 6, 4]` | `[7, 0, 8]` | 342 + 465 = 807 |
| `[0]` | `[0]` | `[0]` | |
| `[9, 9, 9, 9, 9, 9, 9]` | `[9, 9, 9, 9]` | `[8, 9, 9, 9, 0, 0, 0, 1]` | |

## Constraints

- `1 <=` each length `<= 100` (the big tests use 200,000 digits)
- digits `0..9`, no leading zeros except the number 0 itself

## Grading notes

- The big tests have numbers with 200,000 digits, far past 64-bit integers.
