import sys
from hash import DoubleHashTable, djb2_hash
from heap import get_k_nearest_heap
from select import get_k_nearest_select


def parse_words(text):
    words = set()
    current_word = []

    for char in text:
        if char.isalnum():
            current_word.append(char.lower())
        else:
            if current_word:
                word_str = "".join(current_word)
                words.add(word_str.encode('utf-8'))
                current_word.clear()

    if current_word:
        word_str = "".join(current_word)
        words.add(word_str.encode('utf-8'))

    return words


def read_input(filepath):
    with open(filepath, 'rb') as f:
        content = f.read().decode('utf-8', errors='replace')

    lines = content.split('\n')
    clean_lines = [line.strip() for line in lines]

    k = 0
    train_data = []
    queries = []
    errors = []

    state = 'START'
    last_non_empty_line = 0

    for line_num, line in enumerate(clean_lines, start=1):
        if not line:
            continue
        last_non_empty_line = line_num

        if state == 'START':
            parts = line.split()
            if len(parts) == 2 and parts[0] == 'K':
                try:
                    k = int(parts[1])
                    if k < 1: raise ValueError
                    state = 'TRAIN_MARKER'
                except ValueError:
                    errors.append(f"ERROR {line_num} bad_header")
                    return None, errors
            else:
                errors.append(f"ERROR {line_num} bad_header")
                return None, errors

        elif state == 'TRAIN_MARKER':
            if line == 'TRAIN':
                state = 'TRAIN_DATA'
            else:
                errors.append(f"ERROR {line_num} bad_header")
                return None, errors

        elif state == 'TRAIN_DATA':
            if line == 'QUERY':
                state = 'QUERY_DATA'
            else:
                if '||' not in line:
                    errors.append(f"ERROR {line_num} bad_train_line")
                    continue
                label, text = line.split('||', 1)
                label = label.strip()
                if not label or ' ' in label or '\t' in label:
                    errors.append(f"ERROR {line_num} bad_train_line")
                    continue

                words = parse_words(text)
                train_data.append((label, words, line_num))

        elif state == 'QUERY_DATA':
            words = parse_words(line)
            queries.append((words, line_num))

    if state == 'START' or state == 'TRAIN_MARKER':
        error_line = last_non_empty_line + 1
        errors.append(f"ERROR {error_line} bad_header")
        return None, errors

    return (k, train_data, queries), errors


def _write_output(path, lines):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        for line in lines:
            f.write(line + '\n')


def main():
    if len(sys.argv) != 5 or sys.argv[1] != '--method' or sys.argv[2] not in ('sort', 'heap', 'select'):
        print("Usage: python filter.py --method <sort|heap|select> <input.txt> <output.txt>")
        sys.exit(1)

    method = sys.argv[2]
    input_path = sys.argv[3]
    output_path = sys.argv[4]

    out_lines = []

    result = read_input(input_path)
    if result is None:
        return

    data, errors = result
    out_lines.extend(errors)

    if data is None:
        _write_output(output_path, out_lines)
        return

    k, train_data, queries = data

    if not train_data:
        for q_idx in range(1, len(queries) + 1):
            out_lines.append(f"Q {q_idx} -")
        _write_output(output_path, out_lines)
        return

    word_dict = DoubleHashTable(djb2_hash)
    next_index = 0

    train_sets = []
    for label, words, line_num in train_data:
        indices = set()
        for w in words:
            idx = word_dict.find(w)
            if idx is None:
                word_dict.insert(w, next_index)
                idx = next_index
                next_index += 1
            indices.add(idx)
        train_sets.append((label, frozenset(indices), line_num))

    label_by_line = {line: label for label, _, line in train_data}
    max_line = max(line for _, _, line in train_data)
    SHIFT = max_line + 1

    query_sets = []
    for words, line_num in queries:
        indices = set()
        for w in words:
            idx = word_dict.find(w)
            if idx is not None:
                indices.add(idx)
        query_sets.append((words, frozenset(indices), line_num))

    for q_idx, (q_words, q_indices, q_line) in enumerate(query_sets, start=1):
        len_b = len(q_words)
        candidates = []

        for _, t_indices, t_line in train_sets:
            len_a = len(t_indices)
            intersect = len(t_indices & q_indices)
            dist = len_a + len_b - 2 * intersect
            candidates.append(dist * SHIFT + t_line)

        if method == 'sort':
            candidates.sort()
            nearest = candidates[:k]
        elif method == 'heap':
            nearest = get_k_nearest_heap(candidates, k)
        else:
            nearest = get_k_nearest_select(candidates, k)

        neighbors = []
        for key in nearest:
            dist, line = divmod(key, SHIFT)
            neighbors.append((dist, line, label_by_line[line]))

        votes = {}
        for _, _, label in neighbors:
            votes[label] = votes.get(label, 0) + 1

        best_label = None
        max_votes = -1
        for _, _, label in neighbors:
            v = votes[label]
            if v > max_votes:
                max_votes = v
                best_label = label

        parts = [f"Q {q_idx} {best_label}"]
        for dist, line_num, _ in neighbors:
            parts.append(f"{line_num}:{dist}")
        out_lines.append(" ".join(parts))

    _write_output(output_path, out_lines)


if __name__ == '__main__':
    main()

