
def validate_tour(tour, rows, cols, closed=False):
  

    # Check number of visited squares
    if len(tour) != rows * cols:
        return False

    # Check that every square is visited exactly once
    if len(set(tour)) != len(tour):
        return False

    # Check that all positions are inside the board
    for row, col in tour:
        if not (0 <= row < rows and 0 <= col < cols):
            return False

    # Check every knight move
    for i in range(len(tour) - 1):
        r1, c1 = tour[i]
        r2, c2 = tour[i + 1]

        row_diff = abs(r2 - r1)
        col_diff = abs(c2 - c1)

        if (row_diff, col_diff) not in [(2, 1), (1, 2)]:
            return False

    # Check closed tour if required
    if closed:
        r1, c1 = tour[-1]
        r2, c2 = tour[0]

        row_diff = abs(r2 - r1)
        col_diff = abs(c2 - c1)

        if (row_diff, col_diff) not in [(2, 1), (1, 2)]:
            return False

    return True


if __name__ == "__main__":

    test_tour = [
        (0, 0),
        (1, 2),
        (0, 4),
        (2, 3),
        (4, 4),
        (3, 2),
        (4, 0),
        (2, 1),
        (0, 2),
        (1, 0),
        (3, 1),
        (4, 3),
        (2, 4),
        (0, 3),
        (1, 1),
        (3, 0),
        (4, 2),
        (3, 4),
        (1, 3),
        (0, 1),
        (2, 0),
        (4, 1),
        (2, 2),
        (1, 4),
        (3, 3)
    ]

    result = validate_tour(
        test_tour,
        rows=5,
        cols=5
    )

    print("Tour valid:", result)

