## The problem

Build `NumMatrix`:

- `NumMatrix(matrix)`: store a 2D integer matrix
- `sumRegion(row1, col1, row2, col2)`: the sum of the rectangle with top-left
  corner `(row1, col1)` and bottom-right corner `(row2, col2)`, inclusive

`sumRegion` must run in **O(1)**.

## Example

```
matrix = [[3, 0, 1, 4, 2],
          [5, 6, 3, 2, 1],
          [1, 2, 0, 1, 5],
          [4, 1, 0, 1, 7],
          [1, 0, 3, 0, 5]]
sumRegion(2, 1, 4, 3) -> 8
sumRegion(1, 1, 2, 2) -> 11
sumRegion(1, 2, 2, 4) -> 12
```

## Constraints

- `1 <= rows, cols <= 200` (the big tests use 1000 x 1000)
- `-10^4 <= matrix[i][j] <= 10^4` (the big tests use `-1000..1000` so sums fit in 32 bits)
- At most `10^4` calls to `sumRegion` (the big tests make 100,000)

## Grading notes

- The grader times the constructor and all the queries together.
