from interface import Interface

class AVLNode:
    __slots__ = ('key', 'value', 'left', 'right', 'height')

    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.left = None
        self.right = None
        self.height = 1

class AVLTree(Interface):

    def __init__(self):
        self.root = None
        self._size = 0

    def _get_height(self, node):
        return node.height if node else 0

    def _update_height(self, node):
        node.height = max(self._get_height(node.left), self._get_height(node.right)) + 1

    def _get_balance(self, node):
        return self._get_height(node.left) - self._get_height(node.right) if node else 0

    def _rotate_right(self, y):
        x = y.left
        T2 = x.right
        x.right = y
        y.left = T2
        self._update_height(y)
        self._update_height(x)
        return x

    def _rotate_left(self, x):
        y = x.right
        T2 = y.left
        y.left = x
        x.right = T2
        self._update_height(x)
        self._update_height(y)
        return y

    def _balance(self, node):
        self._update_height(node)
        balance = self._get_balance(node)

        if balance > 1:
            if self._get_balance(node.left) < 0:
                node.left = self._rotate_left(node.left)
            return self._rotate_right(node)

        if balance < -1:
            if self._get_balance(node.right) > 0:
                node.right = self._rotate_right(node.right)
            return self._rotate_left(node)

        return node

    def _insert(self, node, key, value):
        if not node:
            return AVLNode(key, value), "NEW"

        if key == node.key:
            node.value = value
            return node, "UPDATED"
        elif key < node.key:
            node.left, status = self._insert(node.left, key, value)
        else:
            node.right, status = self._insert(node.right, key, value)

        return self._balance(node), status

    def insert(self, key, value):
        self.root, status = self._insert(self.root, key, value)
        if status == "NEW":
            self._size += 1
        return status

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

    def _get_min(self, node):
        while node.left is not None:
            node = node.left
        return node

    def _erase(self, node, key):
        if not node:
            return None, "ABSENT"

        if key < node.key:
            node.left, status = self._erase(node.left, key)
        elif key > node.key:
            node.right, status = self._erase(node.right, key)
        else:
            status = "ERASED"
            if not node.left:
                return node.right, status
            elif not node.right:
                return node.left, status
            else:
                succ = self._get_min(node.right)
                node.key = succ.key
                node.value = succ.value
                node.right, _ = self._erase(node.right, succ.key)

        return self._balance(node), status

    def erase(self, key):
        self.root, status = self._erase(self.root, key)
        if status == "ERASED":
            self._size -= 1
        return status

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