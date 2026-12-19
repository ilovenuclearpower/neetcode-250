## The problem

Given a partly filled 9x9 Sudoku `board`, return `true` if the **filled
cells** break no rule:

- each row has no repeated digit
- each column has no repeated digit
- each of the nine 3x3 boxes has no repeated digit

Empty cells are `'.'`. You do **not** need to check whether the puzzle can be
solved.

## Example

```
5 3 . | . 7 . | . . .
6 . . | 1 9 5 | . . .
. 9 8 | . . . | . 6 .
------+-------+------
8 . . | . 6 . | . . 3
4 . . | 8 . 3 | . . 1
7 . . | . 2 . | . . 6
------+-------+------
. 6 . | . . . | 2 8 .
. . . | 4 1 9 | . . 5
. . . | . 8 . | . 7 9      -> true
```

Change the top-left `5` to an `8` and the answer is `false`: the first
column (and the top-left box) would then hold two 8s.

## Constraints

- `board` is 9x9, each cell a digit `'1'..'9'` or `'.'`
