## The problem

Build a Least Recently Used cache with a fixed `capacity`.

- `get(key)`: the value, or `-1` if absent. A hit makes `key` the most recently used.
- `put(key, value)`: insert or update; `key` becomes most recently used. If
  this pushes the size over `capacity`, evict the least recently used key.

Both must run in **O(1)** average time.

## Example

| op | args | returns |
|---|---|---|
| `LRUCache` | `2` | |
| `put` | `1, 1` | |
| `put` | `2, 2` | |
| `get` | `1` | `1` |
| `put` | `3, 3` | (evicts 2) |
| `get` | `2` | `-1` |
| `put` | `4, 4` | (evicts 1) |
| `get` | `1` | `-1` |
| `get` | `3` | `3` |
| `get` | `4` | `4` |

## Constraints

- `1 <= capacity <= 3000` (big tests: 20,000), keys and values `0..10^4` (big: wider)
- up to `2 * 10^5` calls

## Grading notes

- No `OrderedDict` / `LinkedHashMap`: the point is to build the linked list.
- This is the core of **9002 Flaky API I: TTL LRU Cache**. If 9002 beat you,
  do **9005 Recency List** first, then this, then go back.
