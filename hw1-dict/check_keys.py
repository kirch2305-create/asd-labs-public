from double_hash import poly_hash_original

with open('collisions.txt', 'rb') as f:
    keys = [line.strip() for line in f]

hashes = set(poly_hash_original(k) for k in keys)
print(f"Всего ключей: {len(keys)}")
print(f"Уникальных ключей: {len(set(keys))}")
print(f"Уникальных хешей: {len(hashes)}")

if len(hashes) == 1:
    print("Ключи настоящие! У всех одинаковый хеш.")
else:
    print("Ключи не настоящие! Хеши разные.")