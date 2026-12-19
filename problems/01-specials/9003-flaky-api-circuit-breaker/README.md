## The story

The partner API from Part I has bad days: for minutes at a time, every call
fails or times out. When that happens, retrying harder makes it worse for
everyone (you're adding load to a service that's already drowning) and it
ties up your own threads. A **circuit breaker** sits in front of the API and
stops calls while it's clearly down, then carefully checks whether it has
recovered.

## The task

Build `CircuitBreaker(failureThreshold, cooldown)` with three states:
`"closed"` (normal), `"open"` (blocking calls), `"half_open"` (testing
recovery). It starts `"closed"` with zero failures.

- `allowRequest(now)`: may the caller hit the API right now?
- `recordResult(success, now)`: the result of a call came back.
- `state()`: the current state's name.

The rules, by state:

**closed**
- `allowRequest` returns `true`.
- A success resets the consecutive-failure count to 0.
- A failure adds 1. When the count reaches `failureThreshold`, switch to
  **open** and remember `openedAt = now`.

**open**
- `allowRequest(now)`: if `now - openedAt >= cooldown`, switch to
  **half_open**, let this one trial request through, and return `true`.
  Otherwise return `false`.
- Results that arrive while open are ignored (they're late answers to calls
  made before it opened).

**half_open** (one trial request is in flight)
- `allowRequest` returns `false`: only the trial gets through.
- A success switches to **closed** with the failure count reset to 0.
- A failure switches back to **open** with `openedAt = now`.

`now` never goes down from one call to the next.

## Example

```
CircuitBreaker(failureThreshold=2, cooldown=5)
allowRequest(0) -> true      recordResult(false, 0)   (1 failure)
allowRequest(1) -> true      recordResult(false, 1)   (2 failures: open, openedAt=1)
state()         -> "open"
allowRequest(3) -> false     (only 2 of 5 cooldown units have passed)
allowRequest(6) -> true      (cooldown over: half_open, this is the trial)
allowRequest(6) -> false     (trial already in flight)
recordResult(true, 7)        (trial succeeded)
state()         -> "closed"
```

## Constraints

- `1 <= failureThreshold <= 100`, `1 <= cooldown <= 10^6`
- Up to 200,000 calls in the big tests. Every call must be O(1).

## Interview follow-ups to think about

- Real breakers often trip on a failure **rate** over a sliding time window
  instead of a consecutive count. How would you implement that in O(1)?
- What should callers do when `allowRequest` says no? (Serve the stale cache
  from Part I? Fail fast? Queue?)
- Retrying with exponential backoff and jitter: why the jitter?
