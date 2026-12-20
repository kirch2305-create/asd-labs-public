import os
import glob
import subprocess
import sys


def run_benchmark():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    bench_dir = os.path.join(base_dir, "bench")

    if not os.path.exists(bench_dir):
        print("ОШИБКА: Папка bench не найдена!")
        return

    bench_files = []
    for ext in ("*.txt", "*.in"):
        bench_files.extend(glob.glob(os.path.join(bench_dir, ext)))

    bench_files = sorted(list(set(bench_files)))

    if not bench_files:
        print("ОШИБКА: В папке bench нет файлов .txt или .in!")
        return

    path_script = os.path.join(base_dir, "path.py")
    if not os.path.exists(path_script):
        print(f"ОШИБКА: Файл path.py не найден в {base_dir}")
        return

    print(f"{'Файл':<20} | {'Клеток':<10} | {'DFS (мс)':<10} | {'BFS (мс)':<10}")
    print("-" * 60)

    for filepath in bench_files:
        try:
            with open(filepath, 'r') as f:
                content = f.read()

            lines = [l for l in content.splitlines() if l.strip()]
            h = len(lines) - 1
            w = len(lines[1].split())
            cells = h * w

            result = subprocess.run(
                [sys.executable, path_script, filepath, "temp_out.txt", "--bench"],
                capture_output=True, text=True, check=True
            )

            times = result.stdout.strip().split()
            if len(times) == 2:
                dfs_time, bfs_time = times
                print(f"{os.path.basename(filepath):<20} | {cells:<10} | {dfs_time:<10} | {bfs_time:<10}")
            else:
                print(f"{os.path.basename(filepath):<20} | {cells:<10} | Ошибка парсинга")

        except Exception as e:
            print(f"{os.path.basename(filepath):<20} | Ошибка: {e}")

    if os.path.exists("temp_out.txt"):
        os.remove("temp_out.txt")


if __name__ == "__main__":
    run_benchmark()

