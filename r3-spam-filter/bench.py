import subprocess
import sys
import time
import os

def generate_input(n, k, seed=42):
    cmd = [sys.executable, 'gen.py', str(n), str(seed), '--queries', '10', '--k', str(k)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    with open("bench_input.in", "w", encoding="utf-8") as f:
        f.write(result.stdout)

def measure(method):
    start = time.perf_counter()
    subprocess.run([sys.executable, 'filter.py', '--method', method, 'bench_input.in', 'bench_out.txt'], check=True)
    return time.perf_counter() - start

def main():
    sizes = [1000, 3000, 10000, 30000, 100000]

    print("--- Сценарий 1: фиксированное k = 10 ---")
    print(f"{'n':<10} | {'sort':<10} | {'heap':<10} | {'select':<10}")
    print("-" * 50)
    for n in sizes:
        generate_input(n, 10)
        t_sort = measure('sort')
        t_heap = measure('heap')
        t_select = measure('select')
        print(f"{n:<10} | {t_sort:<10.4f} | {t_heap:<10.4f} | {t_select:<10.4f}")

    print("\n--- Сценарий 2: растущее k = n/10 ---")
    print(f"{'n':<10} | {'k':<10} | {'sort':<10} | {'heap':<10} | {'select':<10}")
    print("-" * 60)
    for n in sizes:
        k = max(1, n // 10)
        generate_input(n, k)
        t_sort = measure('sort')
        t_heap = measure('heap')
        t_select = measure('select')
        print(f"{n:<10} | {k:<10} | {t_sort:<10.4f} | {t_heap:<10.4f} | {t_select:<10.4f}")

if __name__ == '__main__':
    main()

