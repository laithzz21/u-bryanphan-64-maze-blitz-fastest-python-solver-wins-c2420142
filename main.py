#!/usr/bin/env python3
"""Fast exact shortest-path solver for batches of 2D grid mazes.

Reads every /input/<id>.in file and writes /output/<id>.out when such
files exist; otherwise reads stdin and writes stdout.

Input:  T, then per maze "R C" followed by R rows of C characters
        ('.', '#', 'S', 'E').
Output: one line per maze: minimum 4-directional steps S->E, or -1.
"""
import os
import sys
from glob import glob

WALL = 35  # '#'
START = 83  # 'S'
GOAL = 69  # 'E'


def solve_maze(rows, cols):
    """BFS on a wall-padded flat grid; visited cells become walls."""
    width = cols + 2
    border = b"#" * width
    # C-level join builds the padded grid faster than per-row appends:
    # border | #row# | #row# | ... | border  (rows joined by "##").
    grid = bytearray(border + b"#" + b"##".join(rows) + b"#" + border)
    if len(grid) != (len(rows) + 2) * width:
        # Defensive: a short/long row would misalign flat indexing.
        fixed = [row[:cols].ljust(cols, b"#") for row in rows]
        grid = bytearray(border + b"#" + b"##".join(fixed) + b"#" + border)

    start = grid.find(START)
    goal = grid.find(GOAL)
    if start < 0 or goal < 0:
        return -1

    grid[start] = WALL
    queue = [start]
    append = queue.append
    head = 0
    dist = 0
    w = width
    g = grid
    wall = WALL  # local binding: avoids global lookups in the hot loop

    while head < len(queue):
        dist += 1
        level_end = len(queue)
        while head < level_end:
            idx = queue[head]
            head += 1
            n = idx - 1
            if g[n] != wall:
                if n == goal:
                    return dist
                g[n] = wall
                append(n)
            n = idx + 1
            if g[n] != wall:
                if n == goal:
                    return dist
                g[n] = wall
                append(n)
            n = idx - w
            if g[n] != wall:
                if n == goal:
                    return dist
                g[n] = wall
                append(n)
            n = idx + w
            if g[n] != wall:
                if n == goal:
                    return dist
                g[n] = wall
                append(n)
    return -1


def solve_bytes(data):
    """Parse one batch (bytes) and return output bytes."""
    tokens = data.split()
    if not tokens:
        return b""
    try:
        t = int(tokens[0])
    except ValueError:
        return b""
    pos = 1
    out = []
    ntok = len(tokens)
    for _ in range(t):
        if pos + 1 >= ntok:
            out.append("-1")
            break
        rows_n = int(tokens[pos])
        cols = int(tokens[pos + 1])
        pos += 2
        rows = tokens[pos:pos + rows_n]
        pos += rows_n
        if len(rows) < rows_n:
            out.append("-1")
            break
        out.append(str(solve_maze(rows, cols)))
    return ("\n".join(out) + "\n").encode() if out else b""


def main():
    inputs = sorted(glob("/input/*.in"))
    if inputs:
        os.makedirs("/output", exist_ok=True)
        for path in inputs:
            with open(path, "rb") as fh:
                result = solve_bytes(fh.read())
            name = os.path.splitext(os.path.basename(path))[0] + ".out"
            with open(os.path.join("/output", name), "wb") as fh:
                fh.write(result)
    else:
        sys.stdout.buffer.write(solve_bytes(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
