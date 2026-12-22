## The story

Warm-up for the LRU caches (146, 9002). Forget values and capacity for a
moment. You only need to remember **in what order keys were last used**.

## The task

Build `RecencyList`:

- `touch(key)`: mark `key` as just used. If it's new, add it.
- `remove(key)`: drop `key`. Return `true` if it was there.
- `popOldest()`: remove and return the least recently touched key, or `-1` if empty.
- `size()`: how many keys are in the list.

**Every operation must be O(1).**

## Example

| op | args | returns | order after (oldest → newest) |
|---|---|---|---|
| `RecencyList` | | | `[]` |
| `touch` | `1` | | `[1]` |
| `touch` | `2` | | `[1, 2]` |
| `touch` | `1` | | `[2, 1]` |
| `popOldest` | | `2` | `[1]` |
| `remove` | `7` | `false` | `[1]` |
| `size` | | `1` | `[1]` |

## Constraints

- keys `0..10^9`, up to 200,000 calls (big tests)

## Grading notes

- No built-in ordered maps or linked lists: build the doubly linked list and
  the key → node map yourself. That pair *is* an LRU cache minus the values.
- When this passes: do **146 LRU Cache** (add values + capacity), then
  **9006 Expiring Map** (add time), then **9002** (everything at once).

## Interview follow-ups to think about

- Why does the list need to be *doubly* linked?
- In Rust, who owns a node that both the map and its neighbours point at?
