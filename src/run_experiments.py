"""Experiment driver for CS301 Group 147 Subset Sum project."""
from __future__ import annotations

import math
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from subset_sum_algorithms import (
    brute_force_subset_sum,
    generate_random_instance,
    modified_greedy_subset_sum,
    validate_solution,
)


def summarize_performance_results(raw_results: pd.DataFrame, confidence_level: float = 0.90) -> pd.DataFrame:
    rows = []
    for n, group in raw_results.groupby("n"):
        times = group["elapsed_time"].to_numpy()
        runs = len(times)
        mean_time = float(np.mean(times))
        std_time = float(np.std(times, ddof=1))
        se = std_time / math.sqrt(runs)
        alpha = 1 - confidence_level
        t_critical = stats.t.ppf(1 - alpha / 2, df=runs - 1)
        margin = float(t_critical * se)
        rows.append({
            "n": n,
            "runs": runs,
            "mean_time": mean_time,
            "std_time": std_time,
            "ci_lower": mean_time - margin,
            "ci_upper": mean_time + margin,
            "margin_error_b": margin,
            "b_over_a": margin / mean_time if mean_time > 0 else float("inf"),
            "narrow": margin / mean_time < 0.1 if mean_time > 0 else False,
        })
    return pd.DataFrame(rows)


def run_functional_tests() -> pd.DataFrame:
    cases = [
        ("Standard exact case", [3, 5, 7, 10], 15, 15),
        ("No exact match", [4, 6, 9], 11, 10),
        ("Zero target", [5, 8, 12], 0, 0),
        ("All elements larger than target", [12, 15, 20], 10, 0),
        ("Duplicate values", [2, 2, 3, 7], 4, 4),
        ("Known greedy failure case", [8, 7, 6, 5], 12, 12),
        ("Empty input", [], 10, 0),
        ("Single element exact", [10], 10, 10),
        ("Single element too large", [10], 5, 0),
        ("Target larger than total sum", [1, 2, 3, 4, 5], 100, 15),
    ]
    rows = []
    for i, (name, S, T, expected) in enumerate(cases, start=1):
        bf = brute_force_subset_sum(S, T)
        hg = modified_greedy_subset_sum(S, T)
        bf_valid = validate_solution(S, T, bf["selected_indices"])["is_valid"]
        hg_valid = validate_solution(S, T, hg["selected_indices"])["is_valid"]
        rows.append({
            "test_id": i,
            "test_name": name,
            "S": S,
            "T": T,
            "expected_opt": expected,
            "brute_sum": bf["best_sum"],
            "greedy_sum": hg["best_sum"],
            "brute_valid": bf_valid,
            "greedy_valid": hg_valid,
            "passed": bf["best_sum"] == expected and bf_valid and hg_valid,
        })
    return pd.DataFrame(rows)


def run_brute_force_performance(
    n_values=range(2, 26),
    runs_per_n: int = 20,
    min_value: int = 1,
    max_value: int = 1000,
    target_ratio: float = 0.5,
    seed: int = 42,
    output_path: str | Path = "benchmark_data_group_147.csv",
) -> pd.DataFrame:
    """Run paired brute force / modified greedy timing study.

    Reproduces the data used in Sections 6.7 and 6.8 of the report. For each
    n in ``n_values``, ``runs_per_n`` independent instances are generated
    using a deterministic per-instance seed derived from ``seed`` so the run
    is reproducible. Both algorithms are executed on every instance and
    timings, quality, and matches-optimum flags are written to
    ``output_path``.

    Note that brute force is exponential in n; values of n much beyond 25
    become impractical on a typical machine.
    """
    import random

    rng = random.Random(seed)
    rows = []
    instance_id = 0
    output_path = Path(output_path)

    for n in n_values:
        for _ in range(runs_per_n):
            sub_seed = rng.randint(0, 2**31 - 1)
            S, T = generate_random_instance(
                n=n,
                min_value=min_value,
                max_value=max_value,
                target_ratio=target_ratio,
                seed=sub_seed,
            )
            bf = brute_force_subset_sum(S, T)
            hg = modified_greedy_subset_sum(S, T)
            bf_sum = bf["best_sum"]
            quality_ratio = (
                hg["best_sum"] / bf_sum if bf_sum > 0 else 1.0
            )
            rows.append(
                {
                    "instance_id": instance_id,
                    "n": n,
                    "max_val": max_value,
                    "target": T,
                    "bf_sum": bf_sum,
                    "bf_time": bf["elapsed_time"],
                    "bf_found_exact": bf["exact_found"],
                    "heuristic_sum": hg["best_sum"],
                    "heuristic_time": hg["elapsed_time"],
                    "heuristic_found_exact": hg["exact_found"],
                    "quality_ratio": quality_ratio,
                    "matches_optimum": hg["best_sum"] == bf_sum,
                }
            )
            instance_id += 1

    df = pd.DataFrame(rows)
    df.to_csv(output_path, index=False)
    return df


def summarize_brute_force_performance(
    raw_results: pd.DataFrame, confidence_level: float = 0.90
) -> pd.DataFrame:
    """Per-n mean, std, and 90% CI on brute force timings.

    Companion to ``summarize_performance_results`` but for the BF timings
    in the paired benchmark used in Sections 6.7 and 6.8.
    """
    rows = []
    for n, group in raw_results.groupby("n"):
        times = group["bf_time"].dropna().to_numpy()
        runs = len(times)
        if runs < 2:
            continue
        mean_time = float(np.mean(times))
        std_time = float(np.std(times, ddof=1))
        se = std_time / math.sqrt(runs)
        alpha = 1 - confidence_level
        t_critical = stats.t.ppf(1 - alpha / 2, df=runs - 1)
        margin = float(t_critical * se)
        rows.append(
            {
                "n": int(n),
                "runs": runs,
                "mean_time": mean_time,
                "std_time": std_time,
                "ci_lower": mean_time - margin,
                "ci_upper": mean_time + margin,
                "margin_error_b": margin,
                "b_over_a": margin / mean_time if mean_time > 0 else float("inf"),
                "narrow": margin / mean_time < 0.1 if mean_time > 0 else False,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    # The final CSV files submitted with the report were generated using the
    # functions defined here. To reproduce them:
    #
    #   run_functional_tests()                          -> functional_tests_*.csv
    #   run_brute_force_performance()                   -> benchmark_data_group_147.csv
    #                                                      (used in Sections 6.7 and 6.8)
    #
    # The heuristic-only performance experiments and the quality experiments
    # documented in Sections 6.1-6.6 and Section 7 were driven by the
    # Jupyter notebook CS301_Project_Group_147.ipynb and use
    # summarize_performance_results() on their raw outputs.
    print(run_functional_tests())
