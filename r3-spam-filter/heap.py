class MaxHeap:

    def __init__(self):
        self.data = []

    def push(self, item):
        self.data.append(item)
        self._sift_up(len(self.data) - 1)

    def pop_max(self):
        if not self.data:
            return None
        if len(self.data) == 1:
            return self.data.pop()

        max_item = self.data[0]
        self.data[0] = self.data.pop()
        self._sift_down(0)
        return max_item

    def replace_max(self, item):
        if not self.data:
            self.push(item)
            return
        self.data[0] = item
        self._sift_down(0)

    def peek_max(self):
        return self.data[0] if self.data else None

    def __len__(self):
        return len(self.data)

    def _sift_up(self, idx):
        parent = (idx - 1) // 2
        while idx > 0 and self.data[idx] > self.data[parent]:
            self.data[idx], self.data[parent] = self.data[parent], self.data[idx]
            idx = parent
            parent = (idx - 1) // 2

    def _sift_down(self, idx):
        n = len(self.data)
        while True:
            left = 2 * idx + 1
            right = 2 * idx + 2
            largest = idx

            if left < n and self.data[left] > self.data[largest]:
                largest = left
            if right < n and self.data[right] > self.data[largest]:
                largest = right

            if largest == idx:
                break

            self.data[idx], self.data[largest] = self.data[largest], self.data[idx]
            idx = largest


def get_k_nearest_heap(candidates, k):
    if k <= 0:
        return []
    if len(candidates) <= k:
        return sorted(candidates)

    heap = MaxHeap()
    for item in candidates:
        if len(heap) < k:
            heap.push(item)
        elif item < heap.peek_max():
            heap.replace_max(item)

    result = []
    while len(heap) > 0:
        result.append(heap.pop_max())

    result.sort()
    return result

