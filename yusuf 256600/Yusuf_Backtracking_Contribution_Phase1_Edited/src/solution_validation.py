"""Independent validity checks for open and closed Knight's Tours."""

from __future__ import annotations

from typing import Sequence

Cell = tuple[int, int]


def is_knight_move(first: Cell, second: Cell) -> bool:
    """Return whether two board cells differ by a legal knight move."""
    row_delta = abs(first[0] - second[0])
    column_delta = abs(first[1] - second[1])
    return (row_delta, column_delta) in ((1, 2), (2, 1))


def validate_tour(
    tour: Sequence[Cell],
    size: int,
    start: Cell = (0, 0),
    closed: bool = False,
) -> bool:
    """Check board coverage, uniqueness, start position, and every move."""
    if size < 1 or not tour or len(tour) != size * size or tour[0] != start:
        return False
    try:
        if any(
            len(cell) != 2
            or not (0 <= cell[0] < size and 0 <= cell[1] < size)
            for cell in tour
        ):
            return False
        if len(set(tour)) != size * size:
            return False
    except (TypeError, IndexError):
        return False
    if any(not is_knight_move(a, b) for a, b in zip(tour, tour[1:])):
        return False
    return not closed or is_knight_move(tour[-1], tour[0])


def legal_edge_count(tour: Sequence[Cell], closed: bool = False) -> int:
    """Count legal consecutive moves in a partial or complete candidate."""
    count = sum(is_knight_move(a, b) for a, b in zip(tour, tour[1:]))
    if closed and len(tour) > 1 and is_knight_move(tour[-1], tour[0]):
        count += 1
    return count
