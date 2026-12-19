## The story

Your team depends on a partner's pricing API, and it's bad: slow, randomly
down, and it rate-limits you if you call it too often. You can't fix it, so
you'll call it less. Cache its responses, but prices go stale, so each cached
answer is only good for `ttl` time units.

## The task

Build `TTLCache(capacity, ttl)`:

- `get(key, now)`: if `key` is cached and **not expired**, return its value
  and mark it most recently used. If it's cached but expired, remove it and
  return `-1`. If it isn't cached, return `-1`.
- `put(key, value, now)`: store `value` for `key`, expiring at `now + ttl`,
  and mark it most recently used. If `key` was already cached, overwrite its
  value **and** reset its expiry. If adding a new key makes the cache hold
  more than `capacity` entries, evict the **least recently used** entry.

Precise rules:

- An entry stored at time `t` is expired for every `now >= t + ttl`.
- `get` refreshes recency, not expiry.
- Expired entries still take up space until `get` touches them or they're
  evicted as least recently used. (That's lazy expiry; real caches do this too.)
- `now` never goes down from one call to the next.

## Example

```
TTLCache(capacity=2, ttl=10)
put(1, 100, now=0)
put(2, 200, now=1)
get(1, now=2)    -> 100    (1 is now most recently used)
put(3, 300, now=3)         (full: evicts 2, the least recently used)
get(2, now=4)    -> -1
get(1, now=10)   -> -1     (stored at 0, expired at 10)
get(3, now=12)   -> 300
```

## Constraints

- `1 <= capacity <= 20,000`, `1 <= ttl <= 10^6`
- `0 <= key, value <= 10^6`, `0 <= now <= 10^9`
- Up to 200,000 calls in the big tests. Every call must be O(1).

## Grading notes

- Brute force: anything that works, built-ins included.
- Optimal: no `OrderedDict` (Python) or `LinkedHashMap` (Java). Build the
  linked list yourself. In Rust that's famously awkward; an index-based list
  in a `Vec` (an "arena") is the usual trick.
