from interface import Interface


class BSTNode:
    __slots__ = ('key', 'value', 'left', 'right')

    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.left = None
        self.right = None


class BST(Interface):

    def __init__(self):
        self.root = None
        self._size = 0

    def insert(self, key, value):
        if self.root is None:
            self.root = BSTNode(key, value)
            self._size += 1
            return "NEW"

        curr = self.root
        while True:
            if key == curr.key:
                curr.value = value
                return "UPDATED"
            elif key < curr.key:
                if curr.left is None:
                    curr.left = BSTNode(key, value)
                    self._size += 1
                    return "NEW"
                curr = curr.left
            else:
                if curr.right is None:
                    curr.right = BSTNode(key, value)
                    self._size += 1
                    return "NEW"
                curr = curr.right

    def find(self, key):
        curr = self.root
        while curr is not None:
            if key == curr.key:
                return curr.value
            elif key < curr.key:
                curr = curr.left
            else:
                curr = curr.right
        return None

    def erase(self, key):
        parent = None
        curr = self.root

        while curr is not None and curr.key != key:
            parent = curr
            if key < curr.key:
                curr = curr.left
            else:
                curr = curr.right

        if curr is None:
            return "ABSENT"

        if curr.left is not None and curr.right is not None:
            succ_parent = curr
            succ = curr.right
            while succ.left is not None:
                succ_parent = succ
                succ = succ.left

            curr.key = succ.key
            curr.value = succ.value

            curr = succ
            parent = succ_parent

        child = curr.left if curr.left is not None else curr.right

        if parent is None:
            self.root = child
        elif parent.left == curr:
            parent.left = child
        else:
            parent.right = child

        self._size -= 1
        return "ERASED"

    def size(self):
        return self._size

    def dump(self):
        res = []
        stack = []
        curr = self.root

        while stack or curr:
            while curr:
                stack.append(curr)
                curr = curr.left

            curr = stack.pop()
            res.append((curr.key, curr.value))

            curr = curr.right

        return res
