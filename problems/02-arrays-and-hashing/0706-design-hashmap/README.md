## The problem

Build a hash map **without using a built-in hash table**. `MyHashMap` has:

- `put(key, value)`: set `key` to `value` (overwrite if it exists)
- `get(key)`: the value for `key`, or `-1` if there isn't one
- `remove(key)`: delete `key` if present

## Example

```
ops:    MyHashMap put(1,1) put(2,2) get(1) get(3) put(2,1) get(2) remove(2) get(2)
result: null      null     null     1      -1     null     1      null      -1
```

## Constraints

- `0 <= key, value <= 10^6`
- At most `10^4` calls (the big tests make 200,000)

## Grading notes

- **Brute force**: anything that works, including a built-in dict.
- **Optimal and translations**: no built-in hash maps or sets.
