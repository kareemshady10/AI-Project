"""Shared timing and traced-memory wrapper for algorithm comparisons."""
from __future__ import annotations

from time import perf_counter
import tracemalloc
from typing import Callable, TypeVar

T = TypeVar("T")


def benchmark_call(function: Callable[..., T], /, *args: object, **kwargs: object) -> tuple[T, float, int]:
    """Measure one algorithm call using a harness-owned tracemalloc session.

    Call this around each algorithm (backtracking, GA, and MA) with the same
    input and stopping policy. The harness refuses to reset or stop a trace
    owned by its caller.
    """
    if tracemalloc.is_tracing():
        raise RuntimeError("benchmark_call requires tracemalloc to be inactive")
    tracemalloc.start()
    start = perf_counter()
    try:
        result = function(*args, **kwargs)
        elapsed = perf_counter() - start
        _, peak = tracemalloc.get_traced_memory()
        return result, elapsed, peak
    finally:
        tracemalloc.stop()
