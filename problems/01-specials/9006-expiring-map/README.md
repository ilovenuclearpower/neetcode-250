## The story

Second warm-up for **9002 TTL LRU Cache**. This time there's no capacity
and no recency, only time. The flaky upstream API's answers are good for
`ttl` ticks, then they must not be served.

## The task

Build `ExpiringMap(ttl)`:

- `put(key, value, now)`: store `value`; it expires at `now + ttl`. Putting
  an existing key overwrites it **and restarts its clock**.
- `get(key, now)`: the value if the key exists and `now < expires_at`, else `-1`.
- `count(now)`: how many keys are live at time `now`.

`now` never goes backwards between calls.

## Example (ttl = 5)

| op | args | returns | why |
|---|---|---|---|
| `put` | `1, 10, 0` | | expires at 5 |
| `put` | `2, 20, 3` | | expires at 8 |
| `count` | `4` | `2` | |
| `get` | `1, 5` | `-1` | 5 is not < 5 |
| `put` | `2, 21, 6` | | restarts: expires at 11 |
| `count` | `9` | `1` | key 2 still live |
| `get` | `2, 10` | `21` | |

## Constraints

- `1 <= ttl <= 10^9`, `0 <= now <= 10^9`, non-decreasing
- up to 200,000 calls (big tests)

## Grading notes

- `count` must be fast: amortized O(1) per call. The big tests call it a lot.
- When this passes, go back to **9002**: it's this plus 146.

## Interview follow-ups to think about

- What breaks if each `put` could pass its *own* ttl? What structure would
  you reach for then?
- Memory: a key put a million times. How big does your queue get, and does it matter?
