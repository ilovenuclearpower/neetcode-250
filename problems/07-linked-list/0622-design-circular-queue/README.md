## The problem

Build a fixed-capacity FIFO queue on a ring buffer.

- `MyCircularQueue(k)`: capacity `k`.
- `enQueue(value)`: add at the rear. `false` if full.
- `deQueue()`: remove from the front. `false` if empty.
- `Front()` / `Rear()`: the front / rear value, or `-1` if empty.
- `isEmpty()`, `isFull()`.

## Example

| op | args | returns |
|---|---|---|
| `MyCircularQueue` | `3` | |
| `enQueue` | `1` | `true` |
| `enQueue` | `2` | `true` |
| `enQueue` | `3` | `true` |
| `enQueue` | `4` | `false` (full) |
| `Rear` | | `3` |
| `isFull` | | `true` |
| `deQueue` | | `true` |
| `enQueue` | `4` | `true` |
| `Rear` | | `4` |

## Constraints

- `1 <= k <= 1000` (the big tests use 100,000), `0 <= value <= 1000`
- up to 3000 calls (the big tests use 200,000)

## Grading notes

- No built-in deque or queue types: build the ring. Every operation should be O(1).
- Why is this in the Linked List zone? You could also build it from linked
  nodes. Which version would you pick on a microcontroller, and why?
