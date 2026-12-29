import sys

import numpy as np

from src.bootstrap import collect_gaps, interval

TRIES = 1000
SIZES = [30, 40, 50, 60, 80, 100, 200, 400]

def chance_of_clear_gap(gaps, size, tries=TRIES, seed=0):
    rng = np.random.default_rng(seed)
    clear = 0
    for _ in range(tries):
        sample = rng.choice(gaps, size=size)
        low, high = interval(sample, rounds=1000)
        if low > 0:
            clear += 1
    return clear / tries

def main():
    method_a, method_b, paths = sys.argv[1], sys.argv[2], sys.argv[3:]
    rr_gaps, _ = collect_gaps(method_a, method_b, paths)
    print(f"{method_a} minus {method_b}: average MRR gap {np.mean(rr_gaps):+.3f} on {len(rr_gaps)} searches")
    for size in SIZES:
        chance = chance_of_clear_gap(rr_gaps, size)
        print(f"{size:>4} searches: {chance:.0%} chance of a clear gap")

if __name__ == "__main__":
    main()
