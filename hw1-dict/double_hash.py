from interface import Interface

TOMB = object()

class ProbeLimitExceeded(Exception):
    pass

def poly_hash_original(key):
    h = 0
    for b in key:
        h = (h * 31 + b) & 0xFFFFFFFF
    return h

def poly_hash_random_start(key, seed):
    h = seed
    for b in key:
        h = (h * 31 + b) & 0xFFFFFFFF
    return h

def poly_hash_random_base(key, seed):
    MOD = 2305843009213693951
    base = seed | 1
    h = 0
    for b in key:
        h = (h * base + b) % MOD
    return h

class DoubleHashTable(Interface):
    def __init__(self, hash_func, max_probes=None):
        self.m = 8
        self.data = [None] * self.m
        self._size = 0
        self.tombs = 0
        self.hash_func = hash_func
        self.max_probes = max_probes

    def _get_probe_index(self, h, i):
        h2 = (h >> 16) | 1
        return (h + i * h2) % self.m

    def _resize(self):
        old_data = self.data
        self.m *= 2
        self.data = [None] * self.m
        self._size = 0
        self.tombs = 0
        for item in old_data:
            if item is not None and item is not TOMB:
                self._insert_no_resize(item[0], item[1])

    def _insert_no_resize(self, key, value):
        h = self.hash_func(key)
        i = 0
        while True:
            idx = self._get_probe_index(h, i)
            if self.data[idx] is None or self.data[idx] is TOMB:
                self.data[idx] = (key, value)
                self._size += 1
                return
            i += 1

    def insert(self, key, value):
        if (self._size + self.tombs) * 10 >= self.m * 7:
            self._resize()

        h = self.hash_func(key)
        i = 0
        first_tomb_idx = -1

        while True:
            if self.max_probes is not None and i > self.max_probes:
                raise ProbeLimitExceeded

            idx = self._get_probe_index(h, i)

            if self.data[idx] is None:
                target_idx = first_tomb_idx if first_tomb_idx != -1 else idx
                self.data[target_idx] = (key, value)
                self._size += 1
                if first_tomb_idx != -1:
                    self.tombs -= 1
                return "NEW"

            elif self.data[idx] is TOMB:
                if first_tomb_idx == -1:
                    first_tomb_idx = idx

            elif self.data[idx][0] == key:
                self.data[idx] = (key, value)
                return "UPDATED"

            i += 1

    def find(self, key):
        h = self.hash_func(key)
        i = 0
        while True:
            if self.max_probes is not None and i > self.max_probes:
                raise ProbeLimitExceeded

            idx = self._get_probe_index(h, i)
            if self.data[idx] is None:
                return None
            if self.data[idx] is not TOMB and self.data[idx][0] == key:
                return self.data[idx][1]
            i += 1

    def erase(self, key):
        h = self.hash_func(key)
        i = 0
        while True:
            if self.max_probes is not None and i > self.max_probes:
                raise ProbeLimitExceeded

            idx = self._get_probe_index(h, i)
            if self.data[idx] is None:
                return "ABSENT"
            if self.data[idx] is not TOMB and self.data[idx][0] == key:
                self.data[idx] = TOMB
                self._size -= 1
                self.tombs += 1
                return "ERASED"
            i += 1

    def size(self):
        return self._size

    def dump(self):
        res = [item for item in self.data if item is not None and item is not TOMB]
        res.sort(key=lambda x: x[0])
        return res