## The problem

Build a hash set **without using a built-in hash table**. `MyHashSet` has:

- `add(key)`: insert `key`
- `remove(key)`: remove `key` if present
- `contains(key)`: whether `key` is in the set

## Example

```
ops:    MyHashSet add(1) add(2) contains(1) contains(3) add(2) contains(2) remove(2) contains(2)
result: null      null   null   true        false       null   true        null      false
```

## Constraints

- `0 <= key <= 10^6`
- At most `10^4` calls (the big tests make 200,000)

## Grading notes

- **Brute force**: anything that works, including your language's built-in set.
  It's the answer key for the random tests.
- **Optimal and translations**: no built-in hash sets or maps (the grader
  rejects them). Plain arrays and lists are fine.
