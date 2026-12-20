import time
import random
from double_hash import (DoubleHashTable, ProbeLimitExceeded, poly_hash_original, poly_hash_random_start, poly_hash_random_base)

TIME_LIMIT = 300.0
MAX_PROBES = 10000000

def load_keys(filepath):
    with open(filepath, 'rb') as f:
        return [line.strip() for line in f if line.strip()]

def measure(table, keys):
    start = time.perf_counter()
    try:
        for i, k in enumerate(keys):
            table.insert(k, i)
            if time.perf_counter() - start > TIME_LIMIT:
                return None
        for k in keys:
            table.find(k)
            if time.perf_counter() - start > TIME_LIMIT:
                return None
    except ProbeLimitExceeded:
        return None
    return time.perf_counter() - start

def fmt(t):
    return f"{t:.4f}" if t is not None else "> TIMEOUT"

def main():
    all_keys = load_keys('collisions.txt')
    sizes = [1000, 2000, 3000, 4000, 5000]

    print(f"{'Размер':<8} | {'Оригинал':<14} | {'Случ. старт':<14} | {'Случ. база'}")
    print("-" * 60)

    for n in sizes:
        keys = all_keys[:n]

        t1 = DoubleHashTable(poly_hash_original, MAX_PROBES)

        seed = random.randint(0, 1_000_000)
        t2 = DoubleHashTable(lambda k: poly_hash_random_start(k, seed), MAX_PROBES)

        base_seed = random.randint(256, 2**61 - 2)
        t3 = DoubleHashTable(lambda k: poly_hash_random_base(k, base_seed), MAX_PROBES)

        print(f"{n:<8} | {fmt(measure(t1, keys)):<14} | "
              f"{fmt(measure(t2, keys)):<14} | {fmt(measure(t3, keys))}")

if __name__ == '__main__':
    main()