## The problem

Design a `Codec` with two methods:

- `encode(strs)`: turn a list of strings into **one** string
- `decode(s)`: turn that string back into the original list

The strings can contain **any** ASCII character, including whatever
delimiter you're thinking of using. The grader checks that
`decode(encode(strs))` gives back exactly `strs`.

## Examples

| strs | decode(encode(strs)) |
|---|---|
| `["neet", "code", "love", "you"]` | `["neet", "code", "love", "you"]` |
| `["we", "say", ":", "yes"]` | `["we", "say", ":", "yes"]` |
| `[]` | `[]` |
| `["", ""]` | `["", ""]` |

## Constraints

- `0 <= strs.length < 100` (the big tests use 2,000)
- `0 <= strs[i].length < 200`
- Strings may contain `#`, digits, spaces, commas, newlines, and so on.

## Grading notes

- Premium on LeetCode, free on NeetCode.
- No brute force stage: any encoding that round-trips is correct.
