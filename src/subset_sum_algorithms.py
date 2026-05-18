"""CS301 Group 147 - Subset Sum algorithms and utilities."""
from __future__ import annotations

import random
import time
from typing import Any


def generate_random_instance(n: int, min_value: int = 1, max_value: int = 10000,
                             target_ratio: float = 0.5, seed: int | None = None) -> tuple[list[int], int]:
    if n < 0:
        raise ValueError("n must be non-negative")
    if min_value <= 0 or max_value <= 0 or min_value > max_value:
        raise ValueError("invalid value range")
    if not 0 <= target_ratio <= 1:
        raise ValueError("target_ratio must be between 0 and 1")
    rng = random.Random(seed)
    S = [rng.randint(min_value, max_value) for _ in range(n)]
    T = int(sum(S) * target_ratio)
    return S, T


def generate_guaranteed_instance(n: int, min_value: int = 1, max_value: int = 100,
                                  hidden_size: int = 3, seed: int | None = None) -> tuple[list[int], int, list[int]]:
    if n <= 0:
        raise ValueError("n must be positive")
    if hidden_size <= 0 or hidden_size > n:
        raise ValueError("hidden_size must be in [1, n]")
    rng = random.Random(seed)
    hidden_subset = [rng.randint(min_value, max_value) for _ in range(hidden_size)]
    T = sum(hidden_subset)
    S = hidden_subset.copy()
    while len(S) < n:
        S.append(rng.randint(min_value, max_value))
    rng.shuffle(S)
    return S, T, hidden_subset


def brute_force_subset_sum(S: list[int], T: int) -> dict[str, Any]:
    if T < 0:
        raise ValueError("target must be non-negative")
    start = time.perf_counter()
    n = len(S)
    best_sum = 0
    best_indices: list[int] = []
    exact_found = (T == 0)
    for mask in range(1 << n):
        current_sum = 0
        current_indices: list[int] = []
        for i in range(n):
            if mask & (1 << i):
                current_sum += S[i]
                current_indices.append(i)
                if current_sum > T:
                    break
        if current_sum <= T and current_sum > best_sum:
            best_sum = current_sum
            best_indices = current_indices
            if best_sum == T:
                exact_found = True
                break
    elapsed = time.perf_counter() - start
    return {
        "algorithm": "Brute Force",
        "selected_indices": best_indices,
        "selected_values": [S[i] for i in best_indices],
        "best_sum": best_sum,
        "target": T,
        "exact_found": exact_found,
        "elapsed_time": elapsed,
    }


def modified_greedy_subset_sum(S: list[int], T: int) -> dict[str, Any]:
    if T < 0:
        raise ValueError("target must be non-negative")
    start = time.perf_counter()
    feasible_items = [(idx, value) for idx, value in enumerate(S) if value <= T]
    feasible_items.sort(key=lambda item: item[1], reverse=True)
    greedy_sum = 0
    greedy_indices: list[int] = []
    for idx, value in feasible_items:
        if greedy_sum + value <= T:
            greedy_sum += value
            greedy_indices.append(idx)
    best_single_sum = 0
    best_single_indices: list[int] = []
    for idx, value in feasible_items:
        if value > best_single_sum:
            best_single_sum = value
            best_single_indices = [idx]
    if best_single_sum > greedy_sum:
        selected_indices = best_single_indices
        heuristic_sum = best_single_sum
    else:
        selected_indices = greedy_indices
        heuristic_sum = greedy_sum
    elapsed = time.perf_counter() - start
    return {
        "algorithm": "Modified Greedy",
        "selected_indices": selected_indices,
        "selected_values": [S[i] for i in selected_indices],
        "best_sum": heuristic_sum,
        "target": T,
        "exact_found": heuristic_sum == T,
        "elapsed_time": elapsed,
    }


def validate_solution(S: list[int], T: int, selected_indices: list[int]) -> dict[str, Any]:
    n = len(S)
    indices_are_valid = all(isinstance(i, int) and 0 <= i < n for i in selected_indices)
    no_duplicates = len(selected_indices) == len(set(selected_indices))
    selected_sum = sum(S[i] for i in selected_indices) if indices_are_valid else None
    does_not_exceed_target = selected_sum is not None and selected_sum <= T
    return {
        "is_valid": indices_are_valid and no_duplicates and does_not_exceed_target,
        "indices_are_valid": indices_are_valid,
        "no_duplicates": no_duplicates,
        "selected_sum": selected_sum,
        "does_not_exceed_target": does_not_exceed_target,
    }
