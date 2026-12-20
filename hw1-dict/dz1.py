import sys
import os

from double_hash import DoubleHashTable
from bin_tree import BST
from avl_tree import AVLTree


def is_valid_key(key_bytes):
    if not (1 <= len(key_bytes) <= 256):
        return False
    for b in key_bytes:
        if b <= 0x20 or b == 0x7F:
            return False
    return True


def is_valid_value(val_bytes):
    try:
        s = val_bytes.decode('ascii')
        if not s:
            return False

        if s[0] == '-':
            if len(s) == 1:
                return False
            if not s[1:].isdigit():
                return False
        else:
            if not s.isdigit():
                return False

        val = int(s)
        if val < -9223372036854775808 or val > 9223372036854775807:
            return False

        return True
    except Exception:
        return False


def main():
    if len(sys.argv) != 5 or sys.argv[1] != '--impl':
        print("Usage: python dz1.py --impl <hash|bst|tree> <input.txt> <output.txt>")
        sys.exit(1)

    impl_type = sys.argv[2]
    input_path = sys.argv[3]
    output_path = sys.argv[4]

    if impl_type == 'hash':
        from double_hash import poly_hash_original
        d = DoubleHashTable(poly_hash_original)
    elif impl_type == 'bst':
        d = BST()
    elif impl_type == 'tree':
        d = AVLTree()
    else:
        print(f"Unknown implementation: {impl_type}")
        sys.exit(1)

    try:
        with open(input_path, 'rb') as fin, open(output_path, 'wb') as fout:
            for line in fin:
                tokens = line.split()
                if not tokens:
                    continue

                cmd = tokens[0]

                if cmd == b'INSERT':
                    if len(tokens) != 3:
                        fout.write(b'BAD\n')
                        continue
                    key = tokens[1]
                    val_bytes = tokens[2]

                    if not is_valid_key(key) or not is_valid_value(val_bytes):
                        fout.write(b'BAD\n')
                        continue

                    res = d.insert(key, int(val_bytes))
                    fout.write(res.encode() + b'\n')

                elif cmd == b'FIND':
                    if len(tokens) != 2:
                        fout.write(b'BAD\n')
                        continue
                    key = tokens[1]

                    if not is_valid_key(key):
                        fout.write(b'BAD\n')
                        continue

                    res = d.find(key)
                    if res is None:
                        fout.write(b'NOT_FOUND\n')
                    else:
                        fout.write(str(res).encode() + b'\n')

                elif cmd == b'ERASE':
                    if len(tokens) != 2:
                        fout.write(b'BAD\n')
                        continue
                    key = tokens[1]

                    if not is_valid_key(key):
                        fout.write(b'BAD\n')
                        continue

                    res = d.erase(key)
                    fout.write(res.encode() + b'\n')

                elif cmd == b'SIZE':
                    if len(tokens) != 1:
                        fout.write(b'BAD\n')
                        continue

                    fout.write(str(d.size()).encode() + b'\n')

                elif cmd == b'DUMP':
                    if len(tokens) != 1:
                        fout.write(b'BAD\n')
                        continue

                    items = d.dump()
                    fout.write(f'DUMP {len(items)}\n'.encode())
                    for k, v in items:
                        fout.write(k + b' ' + str(v).encode() + b'\n')

                else:
                    fout.write(b'BAD\n')

    except Exception as e:
        print(f"Error during execution: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()