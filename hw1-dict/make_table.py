import time
import random
from double_hash import DoubleHashTable, poly_hash_original
from bin_tree import BST
from avl_tree import AVLTree


def measure(struct_class, keys, is_hash=False, repeats=7):
    times = []
    for _ in range(repeats):
        if is_hash:
            table = struct_class(poly_hash_original)
        else:
            table = struct_class()

        start = time.perf_counter()
        for i, k in enumerate(keys):
            table.insert(k, i)
        for k in keys:
            table.find(k)
        times.append(time.perf_counter() - start)

    times.sort()
    return times[len(times) // 2]


def main():
    sizes = [1000, 2000, 3000, 4000, 5000]
    seed = 42
    random.seed(seed)

    base_keys = [f"key_{i}".encode() for i in range(max(sizes))]
    random.shuffle(base_keys)
    random_keys = base_keys
    sorted_keys = sorted(base_keys)

    try:
        with open('collisions.txt', 'rb') as f:
            collision_keys = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print("Ошибка: файл collisions.txt не найден! Сначала запусти gen_collision.py")
        return

    structs = [
        ("Хеш-таблица", DoubleHashTable, True),
        ("BST", BST, False),
        ("АВЛ-дерево", AVLTree, False)
    ]

    print("| Структура | Размер (n) | Случайные (сек) | Отсортированные (сек) | Коллизии (сек) |")
    print("| :--- | :--- | :--- | :--- | :--- |")

    for name, cls, is_hash in structs:
        for n in sizes:
            keys_rand = random_keys[:n]
            keys_sort = sorted_keys[:n]
            keys_coll = collision_keys[:n]

            t_rand = measure(cls, keys_rand, is_hash)

            t_sort = measure(cls, keys_sort, is_hash)
            t_sort_str = f"{t_sort:.4f}"

            t_coll = measure(cls, keys_coll, is_hash)
            t_coll_str = f"{t_coll:.4f}"

            print(f"| **{name}** | {n} | {t_rand:.4f} | {t_sort_str} | {t_coll_str} |")


if __name__ == '__main__':
    main()