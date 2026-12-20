import os

def generate_collisions(n, filepath, blocks=16):
    assert n <= 2 ** blocks
    with open(filepath, 'wb') as f:
        for i in range(n):
            key = b''.join(b'BB' if (i >> j) & 1 else b'Aa' for j in range(blocks))
            f.write(key + b'\n')
    print(f"Сгенерировано {n} ключей в {filepath}")

if __name__ == '__main__':
    generate_collisions(10000, 'collisions.txt')