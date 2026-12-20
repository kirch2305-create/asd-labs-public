import sys
import time
from collections import deque
from PIL import Image, ImageDraw


def write_error(out_path, line_num, code):
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(f"ERROR {line_num} {code}\n")


def draw_maze(grid, start, end, dfs_path, bfs_path, order_str, out_image_path):
    CELL = 20
    R, C = len(grid), len(grid[0])

    img = Image.new('RGB', (C * CELL, R * CELL), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)

    for r in range(R):
        for c in range(C):
            x0, y0 = c * CELL, r * CELL
            x1, y1 = x0 + CELL - 1, y0 + CELL - 1

            if grid[r][c] == 4:
                draw.rectangle([x0, y0, x1, y1], fill=(0, 0, 0))
            elif grid[r][c] == 2:
                draw.rectangle([x0, y0, x1, y1], fill=(230, 230, 230), outline=(200, 200, 200))
            elif grid[r][c] == 10:
                draw.rectangle([x0, y0, x1, y1], fill=(0, 255, 0))
            elif grid[r][c] == 9:
                draw.rectangle([x0, y0, x1, y1], fill=(255, 0, 0))

    def draw_path(path, color, width):
        if not path: return
        dirs = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}
        curr_r, curr_c = start
        points = [(curr_c * CELL + CELL // 2, curr_r * CELL + CELL // 2)]

        for d in path:
            dr, dc = dirs[d]
            curr_r += dr
            curr_c += dc
            points.append((curr_c * CELL + CELL // 2, curr_r * CELL + CELL // 2))

        draw.line(points, fill=color, width=width)

    draw_path(bfs_path, (0, 0, 255), width=max(2, CELL // 4))
    draw_path(dfs_path, (255, 140, 0), width=max(1, CELL // 6))

    img.save(out_image_path)


def solve():
    draw_mode = "--draw" in sys.argv
    bench_mode = "--bench" in sys.argv
    args = [a for a in sys.argv if a not in ("--draw", "--bench")]

    if len(args) < 3:
        return

    in_path, out_path = args[1], args[2]

    try:
        with open(in_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except Exception:
        write_error(out_path, 1, "bad_header")
        return

    order_idx = -1
    order_str = ""

    first_non_empty_idx = -1
    for i, line in enumerate(lines):
        if line.strip():
            first_non_empty_idx = i
            break

    if first_non_empty_idx == -1:
        write_error(out_path, len(lines) + 1, "bad_header")
        return

    parts = lines[first_non_empty_idx].strip().split()
    if len(parts) == 2 and parts[0] == "ORDER":
        order_str = parts[1]
        order_idx = first_non_empty_idx
    else:
        write_error(out_path, first_non_empty_idx + 1, "bad_header")
        return

    if len(order_str) != 4 or set(order_str) != set("UDLR"):
        write_error(out_path, order_idx + 1, "bad_header")
        return

    grid, start, end = [], None, None
    counts = {10: 0, 9: 0}
    width = -1
    valid_codes = {2, 4, 9, 10}

    for i in range(order_idx + 1, len(lines)):
        parts = lines[i].strip().split()
        if not parts:
            continue
        if width == -1:
            width = len(parts)
        elif len(parts) != width:
            write_error(out_path, i + 1, "bad_row")
            return

        row = []
        for token in parts:
            try:
                val = int(token)
            except ValueError:
                write_error(out_path, i + 1, "bad_row")
                return
            if val not in valid_codes:
                write_error(out_path, i + 1, "bad_row")
                return

            if val in (10, 9):
                counts[val] += 1
                if counts[val] > 1:
                    write_error(out_path, i + 1, "bad_markers")
                    return
                if val == 10:
                    start = (len(grid), len(row))
                else:
                    end = (len(grid), len(row))
            row.append(val)
        grid.append(row)

    if start is None or end is None:
        write_error(out_path, len(lines) + 1, "bad_markers")
        return

    R, C = len(grid), len(grid[0])
    dirs = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}
    sys.setrecursionlimit(2000000)

    def walkable(r, c):
        return 0 <= r < R and 0 <= c < C and grid[r][c] != 4

    visited_dfs = [[False] * C for _ in range(R)]
    dfs_path, dfs_visited, dfs_found = [], 0, False

    def dfs(r, c):
        nonlocal dfs_visited, dfs_found
        visited_dfs[r][c] = True
        dfs_visited += 1
        if (r, c) == end:
            dfs_found = True
            return True
        for d in order_str:
            dr, dc = dirs[d]
            nr, nc = r + dr, c + dc
            if walkable(nr, nc) and not visited_dfs[nr][nc]:
                dfs_path.append(d)
                if dfs(nr, nc):
                    return True
                dfs_path.pop()
        return False

    t0 = time.perf_counter()
    dfs(*start)
    t1 = time.perf_counter()
    dfs_time = (t1 - t0) * 1000

    queue = deque([start])
    visited_bfs = [[False] * C for _ in range(R)]
    visited_bfs[start[0]][start[1]] = True
    parent, bfs_visited, bfs_found = {}, 0, False

    t0 = time.perf_counter()
    while queue:
        r, c = queue.popleft()
        bfs_visited += 1
        if (r, c) == end:
            bfs_found = True
            break
        for d in order_str:
            dr, dc = dirs[d]
            nr, nc = r + dr, c + dc
            if walkable(nr, nc) and not visited_bfs[nr][nc]:
                visited_bfs[nr][nc] = True
                parent[(nr, nc)] = ((r, c), d)
                queue.append((nr, nc))
    t1 = time.perf_counter()
    bfs_time = (t1 - t0) * 1000

    out = []
    if dfs_found:
        out.append(f"DFS {len(dfs_path)} {dfs_visited} {''.join(dfs_path)}")
    else:
        out.append(f"DFS NO {dfs_visited}")

    bfs_path = []
    if bfs_found:
        curr = end
        while curr != start:
            prev, d = parent[curr]
            bfs_path.append(d)
            curr = prev
        bfs_path.reverse()
        out.append(f"BFS {len(bfs_path)} {bfs_visited} {''.join(bfs_path)}")
    else:
        out.append(f"BFS NO {bfs_visited}")

    with open(out_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(out) + "\n")

    if bench_mode:
        print(f"{dfs_time:.2f} {bfs_time:.2f}")

    if draw_mode:
        img_path = out_path.rsplit('.', 1)[0] + "_maze.png"
        draw_maze(grid, start, end, dfs_path, bfs_path, order_str, img_path)

if __name__ == "__main__":
    solve()

