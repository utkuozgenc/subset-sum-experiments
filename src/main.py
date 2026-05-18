"""Interactive demo for the Subset Sum project (Group 147).

Lets the user enter or randomly generate a single (S, T) instance, then runs
both the brute force and the modified greedy heuristic from
``subset_sum_algorithms`` and prints the results side by side.
"""

from subset_sum_algorithms import (
    brute_force_subset_sum,
    modified_greedy_subset_sum,
    generate_random_instance,
    generate_guaranteed_instance,
)


def read_int(prompt, lo=None, hi=None):
    while True:
        try:
            value = int(input(prompt))
            if lo is not None and value < lo:
                print(f"  Value must be >= {lo}.")
                continue
            if hi is not None and value > hi:
                print(f"  Value must be <= {hi}.")
                continue
            return value
        except ValueError:
            print("  Please enter an integer.")


def read_int_list(prompt):
    while True:
        raw = input(prompt).strip()
        if not raw:
            print("  Please enter at least one integer.")
            continue
        try:
            values = [int(x) for x in raw.replace(",", " ").split()]
            if any(v < 1 for v in values):
                print("  All elements must be positive integers.")
                continue
            return values
        except ValueError:
            print("  Could not parse. Use space or comma separated integers.")


def main():
    print("=" * 70)
    print(" Subset Sum -- Interactive Demo (CS301 Group 147)")
    print("=" * 70)
    print(" 1) Enter a custom set S and target T")
    print(" 2) Generate a random instance (random target)")
    print(" 3) Generate a guaranteed-feasible instance (hidden subset)")
    choice = read_int("Choose [1/2/3]: ", 1, 3)

    if choice == 1:
        S = read_int_list("Enter elements of S (space or comma separated): ")
        T = read_int("Enter target T (>= 0): ", 0)
    elif choice == 2:
        n = read_int("Enter set size n (>= 1, <= 22 for brute force): ", 1, 22)
        max_val = read_int("Enter maximum element value (>= 1): ", 1)
        S, T = generate_random_instance(n, min_value=1, max_value=max_val,
                                        target_ratio=0.5, seed=147)
        print(f"\nGenerated S = {S}")
        print(f"Generated T = {T}")
    else:
        n = read_int("Enter set size n (>= 1, <= 22 for brute force): ", 1, 22)
        max_val = read_int("Enter maximum element value (>= 1): ", 1)
        hidden = read_int(f"Enter hidden subset size (1..{n}): ", 1, n)
        S, T, hidden_subset = generate_guaranteed_instance(
            n, min_value=1, max_value=max_val, hidden_size=hidden, seed=147)
        print(f"\nGenerated S = {S}")
        print(f"Generated T = {T}  (hidden subset = {hidden_subset})")

    print("\n--- Running Brute Force ---")
    bf = brute_force_subset_sum(S, T)
    print(f"  best_sum        = {bf['best_sum']}")
    print(f"  selected_values = {bf['selected_values']}")
    print(f"  exact_found     = {bf['exact_found']}")
    print(f"  time            = {bf['elapsed_time']:.6f} s")

    print("\n--- Running Modified Greedy Heuristic ---")
    gh = modified_greedy_subset_sum(S, T)
    print(f"  best_sum        = {gh['best_sum']}")
    print(f"  selected_values = {gh['selected_values']}")
    print(f"  exact_found     = {gh['exact_found']}")
    print(f"  time            = {gh['elapsed_time']:.6f} s")

    print("\n--- Comparison ---")
    if bf["best_sum"] == gh["best_sum"]:
        print("  Heuristic matched the optimum.")
    else:
        gap = bf["best_sum"] - gh["best_sum"]
        ratio = gh["best_sum"] / bf["best_sum"] if bf["best_sum"] > 0 else 0
        print(f"  Heuristic is sub-optimal by {gap} "
              f"(quality ratio = {ratio:.3f}).")
    if gh["elapsed_time"] > 0:
        speedup = bf["elapsed_time"] / gh["elapsed_time"]
        print(f"  Brute force took {speedup:.1f}x longer than the heuristic.")


if __name__ == "__main__":
    main()
