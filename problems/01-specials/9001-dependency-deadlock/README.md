## The story

You're on call for a platform with `n` services, numbered `0` to `n - 1`. The
deploy system starts each service only after everything it depends on is up.
`edges[i] = [a, b]` means **service `a` depends on service `b`**.

Tonight's deploy is hanging. Somewhere there's a dependency loop, like
`0 -> 3 -> 5 -> 0`, so nothing in it can ever start. Find one.

## The task

Return **one cycle** as a list of services `[v0, v1, ..., vk]` such that `v0`
depends on `v1`, `v1` depends on `v2`, ..., and `vk` depends on `v0`. No
service may appear twice in your list. If there is no cycle, return `[]`.

Any valid cycle is accepted, starting from any node in it.

## Examples

| n | edges | a valid answer |
|---|---|---|
| `4` | `[[0,1],[1,2],[2,0],[2,3]]` | `[0, 1, 2]` (or `[1, 2, 0]`, or `[2, 0, 1]`) |
| `3` | `[[0,1],[1,2]]` | `[]` |
| `2` | `[[1,1]]` | `[1]` (a service that depends on itself) |

## Constraints

- `1 <= n <= 200,000`, `0 <= edges.length <= 400,000`
- Edges can repeat. Self-dependencies `[v, v]` are possible.

## Grading notes

- The grader checks that your answer really is a cycle, and (against your
  brute force) that you only return `[]` when there truly is none.
- Big inputs include a single dependency chain 200,000 services long, so a
  recursive DFS goes very deep. The grader gives you a big stack, like
  LeetCode does. Ask yourself what would happen without one.

## Interview follow-ups to think about

- How would you return **all** services stuck in a loop, not just one cycle?
  (Look up strongly connected components.)
- If there's no cycle, what order should the deploy system start services in?
