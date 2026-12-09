"""Warnsdorff-ordered depth-first backtracking for the Knight's Tour."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from time import perf_counter
import tracemalloc
from typing import Sequence

from .solution_validation import Cell, legal_edge_count, validate_tour


@dataclass(frozen=True)
class BacktrackingConfig:
    """Search limits and tour type for one backtracking run."""

    closed_tour: bool = False
    warnsdorff_ordering: bool = True
    max_nodes: int | None = None
    timeout_seconds: float | None = None

    def validate(self) -> None:
        if self.max_nodes is not None and self.max_nodes < 1:
            raise ValueError("max_nodes must be positive when specified")
        if self.timeout_seconds is not None and self.timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive when specified")


@dataclass(frozen=True)
class BacktrackingResult:
    """One search outcome. A tour is returned only after independent validation."""

    algorithm: str
    size: int
    start: Cell
    closed_tour: bool
    found: bool
    termination_reason: str
    tour: tuple[Cell, ...] | None
    best_candidate: tuple[Cell, ...]
    fitness: int
    maximum_fitness: int
    quality_percent: float
    nodes_expanded: int
    fitness_evaluations: int
    backtracks: int
    elapsed_seconds: float
    peak_traced_memory_bytes: int

    def as_dict(self) -> dict[str, object]:
        """Return a serializable result for reports and experiment files."""
        return asdict(self)


def _cell_to_index(cell: Cell, size: int) -> int:
    row, column = cell
    if not (0 <= row < size and 0 <= column < size):
        raise ValueError(f"start cell {cell} is outside a {size}x{size} board")
    return row * size + column


def _index_to_cell(index: int, size: int) -> Cell:
    return divmod(index, size)


def _build_neighbors(size: int) -> tuple[tuple[int, ...], ...]:
    """Precompute the legal moves from every square on the board."""
    offsets = ((-2, -1), (-2, 1), (-1, -2), (-1, 2),
               (1, -2), (1, 2), (2, -1), (2, 1))
    adjacency: list[tuple[int, ...]] = []
    for index in range(size * size):
        row, column = divmod(index, size)
        moves = []
        for row_offset, column_offset in offsets:
            next_row = row + row_offset
            next_column = column + column_offset
            if 0 <= next_row < size and 0 <= next_column < size:
                moves.append(next_row * size + next_column)
        adjacency.append(tuple(moves))
    return tuple(adjacency)


def solve_backtracking(
    size: int,
    start: Cell = (0, 0),
    config: BacktrackingConfig | None = None,
) -> BacktrackingResult:
    """Find an open or closed Knight's Tour using depth-first backtracking.

    Candidate moves are tried in increasing order of their onward degree when
    ``warnsdorff_ordering`` is enabled. This changes search order, not the
    completeness of backtracking: every unvisited legal move remains eligible.
    Optional node and time limits bound a run without treating a cutoff as proof
    that no tour exists.
    """
    if size < 1:
        raise ValueError("size must be a positive integer")
    run_config = config or BacktrackingConfig()
    run_config.validate()
    start_index = _cell_to_index(start, size)
    board_area = size * size
    maximum_fitness = board_area - 1 + int(run_config.closed_tour)

    owns_tracemalloc = not tracemalloc.is_tracing()
    if owns_tracemalloc:
        tracemalloc.start()
    started = perf_counter()
    try:
        adjacency = _build_neighbors(size)
        visited = [False] * board_area
        path = [start_index]
        visited[start_index] = True
        best_path = list(path)
        nodes_expanded = 0
        backtracks = 0
        cutoff_reached = False

        def search(current: int) -> bool:
            nonlocal best_path, nodes_expanded, backtracks, cutoff_reached
            if run_config.max_nodes is not None and nodes_expanded >= run_config.max_nodes:
                cutoff_reached = True
                return False
            if (run_config.timeout_seconds is not None
                    and perf_counter() - started >= run_config.timeout_seconds):
                cutoff_reached = True
                return False

            nodes_expanded += 1
            if len(path) > len(best_path):
                best_path = list(path)

            if len(path) == board_area:
                if (not run_config.closed_tour
                        or start_index in adjacency[current]):
                    return True
                return False

            candidates = [neighbor for neighbor in adjacency[current] if not visited[neighbor]]
            if run_config.warnsdorff_ordering:
                candidates.sort(key=lambda square: (
                    sum(not visited[next_square] for next_square in adjacency[square]),
                    square,
                ))

            for next_square in candidates:
                visited[next_square] = True
                path.append(next_square)
                if search(next_square):
                    return True
                path.pop()
                visited[next_square] = False
                backtracks += 1
                if cutoff_reached:
                    return False
            return False

        found = search(start_index)
        elapsed_seconds = perf_counter() - started
        _, peak_memory_bytes = tracemalloc.get_traced_memory()
    finally:
        if owns_tracemalloc:
            tracemalloc.stop()

    best_candidate = tuple(_index_to_cell(square, size) for square in best_path)
    found = bool(found and validate_tour(
        tuple(_index_to_cell(square, size) for square in path),
        size,
        start,
        run_config.closed_tour,
    ))
    result_tour = tuple(_index_to_cell(square, size) for square in path) if found else None
    score = legal_edge_count(best_candidate, run_config.closed_tour)
    return BacktrackingResult(
        algorithm="Backtracking",
        size=size,
        start=start,
        closed_tour=run_config.closed_tour,
        found=found,
        termination_reason=("solution_found" if found else "limit_reached" if cutoff_reached else "search_exhausted"),
        tour=result_tour,
        best_candidate=best_candidate,
        fitness=score,
        maximum_fitness=maximum_fitness,
        quality_percent=100.0 * score / maximum_fitness if maximum_fitness else 100.0,
        nodes_expanded=nodes_expanded,
        fitness_evaluations=nodes_expanded,
        backtracks=backtracks,
        elapsed_seconds=elapsed_seconds,
        peak_traced_memory_bytes=peak_memory_bytes,
    )
