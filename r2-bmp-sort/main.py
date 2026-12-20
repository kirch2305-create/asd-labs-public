import argparse
import struct
import time
import statistics
import sys


def read_keys(filename):
    with open(filename, "r", encoding="utf-8") as f:
        values = list(map(int, f))

    if not values:
        raise ValueError("Файл ключей пуст")

    n = values[0]
    keys = values[1:]

    if len(keys) != n:
        raise ValueError(
            f"Ожидалось {n} ключей, получено {len(keys)}"
        )

    return keys


def read_bmp(filename):
    with open(filename, "rb") as f:
        bmp = bytearray(f.read())

    if len(bmp) < 54 or bmp[:2] != b"BM":
        raise ValueError("Некорректный BMP-файл")

    offset = struct.unpack_from("<I", bmp, 10)[0]
    dib_size = struct.unpack_from("<I", bmp, 14)[0]

    if dib_size < 40 or len(bmp) < 14 + dib_size:
        raise ValueError("Некорректный заголовок BMP")

    width = struct.unpack_from("<i", bmp, 18)[0]
    height = struct.unpack_from("<i", bmp, 22)[0]
    bits = struct.unpack_from("<H", bmp, 28)[0]
    compression = struct.unpack_from("<I", bmp, 30)[0]

    if width <= 0 or height == 0:
        raise ValueError("Некорректные размеры изображения")

    if bits != 24 or compression != 0:
        raise ValueError("Поддерживаются только 24-битные BMP без сжатия")

    height_abs = abs(height)
    row_size = (width * 3 + 3) & ~3

    if offset + row_size * height_abs > len(bmp):
        raise ValueError("BMP-файл усечён")

    pixels = []
    row_width_bytes = width * 3

    for y in range(height_abs):
        row_start = offset + y * row_size
        row_data = bmp[row_start: row_start + row_width_bytes]
        pixels.extend(row_data[i: i + 3] for i in range(0, row_width_bytes, 3))

    return bmp, pixels, width, height_abs, row_size, offset


def binary_insertion_sort_indices(keys):
    """
    Бинарная вставка (Binary Insertion Sort) через массив индексов.
    Использует оптимизированный метод insert для быстрого сдвига памяти.
    Возвращает отсортированные индексы, число сравнений и число перемещений.
    """
    n = len(keys)
    if n == 0:
        return [], 0, 0

    comparisons = 0
    movements = 0

    result = [0]
    for i in range(1, n):
        key = keys[i]
        left = 0
        right = i  # длина текущего отсортированного списка равна i

        # Бинарный поиск позиции вставки
        while left < right:
            mid = (left + right) // 2
            comparisons += 1

            if keys[result[mid]] <= key:
                left = mid + 1
            else:
                right = mid

        # Вставка элемента с аппаратным сдвигом хвоста
        result.insert(left, i)
        movements += (i - left)

    return result, comparisons, movements


def restore_image_by_indices(
        bmp, pixels, indices, width, height,
        row_size, offset, filename
):
    result = bytearray(bmp)

    for i, orig_idx in enumerate(indices):
        y = i // width
        x = i % width

        pos = offset + y * row_size + x * 3
        result[pos:pos + 3] = pixels[orig_idx]

    with open(filename, "wb") as f:
        f.write(result)


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--bmp", required=True)
    parser.add_argument("--keys", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--bench", type=int)

    args = parser.parse_args()

    if args.bench is not None and args.bench < 1:
        raise ValueError("Количество повторов должно быть больше нуля")

    print("Чтение ключей...")
    keys = read_keys(args.keys)

    print("Чтение изображения...")
    bmp, pixels, width, height, row_size, offset = read_bmp(
        args.bmp
    )

    if len(keys) != len(pixels):
        raise ValueError(
            f"Количество ключей ({len(keys)}) "
            f"не совпадает с количеством пикселей ({len(pixels)})"
        )

    indices = None
    comparisons = 0
    movements = 0

    if args.bench:
        times = []

        for _ in range(args.bench):
            start = time.perf_counter_ns()
            indices, comparisons, movements = binary_insertion_sort_indices(keys)
            end = time.perf_counter_ns()

            times.append((end - start) / 1_000_000)

        print(
            f"Медиана сортировки (бинарная вставка): "
            f"{statistics.median(times):.3f} ms"
        )
        print(f"Повторов: {args.bench}")

    else:
        print("Сортировка бинарной вставкой...")
        start = time.perf_counter_ns()
        indices, comparisons, movements = binary_insertion_sort_indices(keys)
        end = time.perf_counter_ns()

        print(
            f"Время сортировки: "
            f"{(end - start) / 1_000_000:.3f} ms"
        )

    print(f"Число сравнений: {comparisons}")
    print(f"Число перемещений: {movements}")

    print("Сохранение изображения...")
    restore_image_by_indices(
        bmp,
        pixels,
        indices,
        width,
        height,
        row_size,
        offset,
        args.out
    )

    print(f"Изображение сохранено: {args.out}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, struct.error) as error:
        sys.exit(f"Ошибка: {error}")

