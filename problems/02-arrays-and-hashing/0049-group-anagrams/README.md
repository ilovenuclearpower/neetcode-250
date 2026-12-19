## The problem

Group the strings in `strs` so that each group holds words that are
**anagrams** of each other. Return the groups.

## Examples

| strs | answer (any order) |
|---|---|
| `["eat","tea","tan","ate","nat","bat"]` | `[["bat"],["nat","tan"],["ate","eat","tea"]]` |
| `[""]` | `[[""]]` |
| `["a"]` | `[["a"]]` |

## Constraints

- `1 <= strs.length <= 10^4` (the big tests use 100,000)
- `0 <= strs[i].length <= 100`
- Only lowercase English letters.

## Grading notes

- The order of the groups, and of the words inside each group, doesn't matter.
