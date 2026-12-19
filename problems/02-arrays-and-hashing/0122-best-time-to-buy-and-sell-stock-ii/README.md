## The problem

`prices[i]` is a stock's price on day `i`. Each day you may buy and/or sell,
but you can hold **at most one share** at a time. You may buy and sell on the
same day. Return the maximum total profit.

## Examples

| prices | answer | how |
|---|---|---|
| `[7, 1, 5, 3, 6, 4]` | `7` | buy 1 sell 5, buy 3 sell 6 |
| `[1, 2, 3, 4, 5]` | `4` | buy 1, sell 5 |
| `[7, 6, 4, 3, 1]` | `0` | never buy |

## Constraints

- `1 <= n <= 3 * 10^4` (the big tests use 200,000)
- `0 <= prices[i] <= 10^4`

## Grading notes

- Brute force (try every buy/hold/sell choice) is exponential; the random
  tests keep `n` tiny so it can still be the answer key.
