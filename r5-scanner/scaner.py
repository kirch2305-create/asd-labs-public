import sys
import time


def parse_input(filename):
    sigs = []
    data = b""
    has_error = False
    error_line = 0

    with open(filename, "rb") as f:
        content = f.read()

    lines = content.splitlines(keepends=True)
    line_num = 0
    header_found = False
    data_found = False
    data_start_idx = 0





    for i, raw in enumerate(lines):
        line_num = i + 1
        line = raw.rstrip(b"\r\n")

        if not header_found:
            if line.strip(b" \t") == b"":
                continue
            if line.strip(b" \t") != b"SIGNATURES":
                has_error = True
                error_line = line_num
                return sigs, data, has_error, error_line
            header_found = True
            continue

        if not data_found:
            if line == b"DATA":
                data_found = True
                data_start_idx = sum(len(l) for l in lines[:i + 1])
                break
            if line != b"":
                sigs.append(line)

    if not header_found:
        has_error = True
        error_line = 1
        return sigs, data, has_error, error_line

    if not data_found:
        has_error = True
        error_line = line_num + 1
        return sigs, data, has_error, error_line

    data = content[data_start_idx:]

    return sigs, data, has_error, error_line


def naive_search(sigs, data):
    start = time.perf_counter()

    results = []
    n = len(data)

    for sig in sigs:
        m = len(sig)
        count = 0
        first_pos = -1

        if m > 0:
            for i in range(n - m + 1):
                if data[i:i + m] == sig:
                    count += 1
                    if first_pos == -1:
                        first_pos = i

        results.append((count, first_pos))

    elapsed = time.perf_counter() - start
    print(f"Search time (naive): {elapsed:.6f} s", file=sys.stderr)
    return results


class Node:
    __slots__ = ("next", "link", "out_link", "sig_ids")

    def __init__(self):
        self.next = {}
        self.link = -1
        self.out_link = -1
        self.sig_ids = []


def build_automaton(sigs):
    trie = [Node()]

    for i, sig in enumerate(sigs):
        v = 0
        for c in sig:
            if c not in trie[v].next:
                trie[v].next[c] = len(trie)
                trie.append(Node())
            v = trie[v].next[c]
        trie[v].sig_ids.append(i)

    queue = [0]
    for v in queue:
        for c, u in trie[v].next.items():
            if v == 0:
                trie[u].link = 0
            else:
                p = trie[v].link
                while p != -1 and c not in trie[p].next:
                    p = trie[p].link
                trie[u].link = 0 if p == -1 else trie[p].next[c]

            link = trie[u].link
            if link == 0:
                trie[u].out_link = -1
            elif trie[link].sig_ids:
                trie[u].out_link = link
            else:
                trie[u].out_link = trie[link].out_link

            queue.append(u)

    return trie


def ac_search(sigs, data):
    start_build = time.perf_counter()
    trie = build_automaton(sigs)
    build_elapsed = time.perf_counter() - start_build
    print(f"Build time (AC): {build_elapsed:.6f} s", file=sys.stderr)

    start_search = time.perf_counter()

    counts = [0] * len(sigs)
    first_pos = [-1] * len(sigs)

    trie_next = [node.next for node in trie]
    trie_link = [node.link for node in trie]
    trie_out = [node.out_link for node in trie]
    trie_sigs = [node.sig_ids for node in trie]

    v = 0
    for i, c in enumerate(data):
        if c in trie_next[v]:
            v = trie_next[v][c]
        else:
            while v != 0 and c not in trie_next[v]:
                v = trie_link[v]
            v = trie_next[v].get(c, 0)

        temp = v
        while temp != -1:
            for sig_id in trie_sigs[temp]:
                counts[sig_id] += 1
                if first_pos[sig_id] == -1:
                    first_pos[sig_id] = i - len(sigs[sig_id]) + 1
            temp = trie_out[temp]

    elapsed = time.perf_counter() - start_search
    print(f"Search time (AC): {elapsed:.6f} s", file=sys.stderr)

    return list(zip(counts, first_pos))

def main():
    if len(sys.argv) != 5:
        print("Usage: scaner.py --method naive|ac input.txt output.txt", file=sys.stderr)
        sys.exit(1)

    method = sys.argv[2]
    input_file = sys.argv[3]
    output_file = sys.argv[4]

    if method not in ("naive", "ac"):
        print(f"Unknown method: {method}", file=sys.stderr)
        sys.exit(1)

    sigs, data, has_error, error_line = parse_input(input_file)

    if has_error:
        with open(output_file, "w") as out:
            out.write(f"ERROR {error_line} bad_header\n")
        return

    if method == "naive":
        results = naive_search(sigs, data)
    else:
        results = ac_search(sigs, data)

    with open(output_file, "w") as out:
        for count, first_pos in results:
            out.write(f"{count} {first_pos}\n")


if __name__ == "__main__":
    main()