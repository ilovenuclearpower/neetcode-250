## The problem

A Least *Frequently* Used cache with a fixed `capacity`.

- `get(key)`: the value, or `-1`. A hit counts as a use.
- `put(key, value)`: insert or update (an update counts as a use). A new key
  starts with use count 1. If the cache is full, first evict the key with the
  **lowest use count**; ties go to the **least recently used** of those.

Both in **O(1)** average time.

## Example

| op | args | returns | |
|---|---|---|---|
| `LFUCache` | `2` | | |
| `put` | `1, 1` | | cnt(1)=1 |
| `put` | `2, 2` | | cnt(2)=1 |
| `get` | `1` | `1` | cnt(1)=2 |
| `put` | `3, 3` | | evicts 2 (count 1) |
| `get` | `2` | `-1` | |
| `get` | `3` | `3` | cnt(3)=2 |
| `put` | `4, 4` | | tie at 2: evicts 1 (less recent) |
| `get` | `1` | `-1` | |
| `get` | `3` | `3` | |
| `get` | `4` | `4` | |

## Constraints

- `1 <= capacity <= 10^4` (big tests: 20,000), up to `2 * 10^5` calls

## Grading notes

- Do **146 LRU Cache** first. This is LRU per frequency bucket.
