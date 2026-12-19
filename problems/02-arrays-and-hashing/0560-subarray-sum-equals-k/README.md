## The problem

Return how many **contiguous, non-empty subarrays** of `nums` add up to
exactly `k`.

## Examples

| nums | k | answer |
|---|---|---|
| `[1, 1, 1]` | `2` | `2` |
| `[1, 2, 3]` | `3` | `2` (`[1, 2]` and `[3]`) |
| `[1, -1, 0]` | `0` | `3` |

## Constraints

- `1 <= n <= 2 * 10^4` (the big tests use 200,000)
- `-1000 <= nums[i] <= 1000`
- `-10^7 <= k <= 10^7`

## Grading notes

- Negative numbers are allowed, which is exactly what breaks a sliding window.
