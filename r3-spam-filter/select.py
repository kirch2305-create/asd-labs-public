import random


def get_k_nearest_select(candidates, k):
    if k <= 0:
        return []
    if len(candidates) <= k:
        return sorted(candidates)

    arr = list(candidates)

    _quickselect(arr, 0, len(arr) - 1, k - 1)

    result = arr[:k]
    result.sort()
    return result


def _quickselect(arr, left, right, k_idx):
    if left >= right:
        return


    pivot_idx = random.randint(left, right)
    arr[pivot_idx], arr[right] = arr[right], arr[pivot_idx]

    pivot = arr[right]

    i = left
    for j in range(left, right):
        if arr[j] <= pivot:
            arr[i], arr[j] = arr[j], arr[i]
            i += 1

    arr[i], arr[right] = arr[right], arr[i]

    if i == k_idx:
        return
    elif i > k_idx:
        _quickselect(arr, left, i - 1, k_idx)
    else:
        _quickselect(arr, i + 1, right, k_idx)

