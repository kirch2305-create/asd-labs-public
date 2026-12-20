class Interface:
    def insert(self, key, value):
        raise NotImplementedError

    def find(self, key):
        raise NotImplementedError

    def erase(self, key):
        raise NotImplementedError

    def size(self):
        raise NotImplementedError

    def dump(self):
        raise NotImplementedError