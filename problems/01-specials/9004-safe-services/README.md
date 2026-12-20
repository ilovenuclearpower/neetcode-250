## The story

Same platform, new incident. Requests flow between `n` services, numbered `0`
to `n - 1`. `calls[i]` lists the services that service `i` calls while
handling a request (it waits on all of them).

When there's a call loop, like `2 -> 4 -> 2`, a request can bounce around it
forever. Any service that can end up in that loop, directly or through the
services it calls, can hang. Everything else always finishes.

Your SRE lead wants the list of services that are **safe**: whatever path a
request takes from them, it always ends at a service that calls nothing.

## The task

Return every safe service, **sorted ascending**.

A service is unsafe if it sits on a call loop, or if it calls (directly or
indirectly) a service that sits on a loop. All other services are safe.

## Examples

| n | calls | answer |
|---|---|---|
| `4` | `[[1],[2],[],[3]]` | `[0, 1, 2]` (3 calls itself) |
| `5` | `[[1,2],[2],[3],[1],[]]` | `[4]` (1 -> 2 -> 3 -> 1 is a loop; 0 reaches it) |
| `3` | `[[],[],[]]` | `[0, 1, 2]` |

## Constraints

- `1 <= n <= 200,000`, total length of all `calls[i]` `<= 400,000`
- `calls[i]` may contain repeats and may contain `i` itself.

## Rules of this one

🙌 **Solo.** No hints, no tutor. Solve it start to finish yourself: brute
force, optimal, notes. Pass Optimal with zero hints and you get the **No
Hands** bonus (+1x base XP) and badge. `neet hint 9004 --give-up` exists if
you're truly stuck, but it forfeits the bonus.

## Grading notes

- Your optimal is stress-tested against your brute force on random small
  graphs, so make the brute force simple enough that you trust it, and make
  it work *differently* from the optimal.
- Big inputs are 200,000 services, including one long call chain, so a
  recursive DFS goes very deep. The grader gives you a big stack, like
  LeetCode does.

## Interview follow-ups to think about

- Can you do it without recursion, and without colors at all?
- How does this relate to Dependency Deadlock (9001)? What changed in what
  you do when you meet a gray node, and what did you have to remember after?
