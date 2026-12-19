## The problem

Return the longest string that is a **prefix of every string** in `strs`.
If they share no prefix, return the empty string `""`.

## Examples

| strs | answer |
|---|---|
| `["flower", "flow", "flight"]` | `"fl"` |
| `["dog", "racecar", "car"]` | `""` |
| `["interview"]` | `"interview"` |

## Constraints

- `1 <= strs.length <= 200` (the big tests use 2,000 strings)
- `0 <= strs[i].length <= 200` (the big tests use up to 2,000)
- Only lowercase English letters.
