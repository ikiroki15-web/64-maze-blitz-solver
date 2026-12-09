"""64-Maze Blitz: fastest Python solver.

Reads one batch of mazes from /input/<id>.in and writes one answer per
maze (fewest 4-direction steps from S to E, or -1) to /output/<id>.out.
When /input holds no .in file (the listing's free-sample check), it reads
standard input and prints the answers instead; grading always uses files.

Two searches, picked per maze by how open it is:

* Open mazes (at least 60% open cells) run a whole-grid bitset
  breadth-first search: the maze is one big integer, one bit per cell,
  so a whole layer is a few shifts and ANDs done in C. A layer cap
  (300) bounds the waste; a maze that outruns the cap falls back to
  the flat search below.
* Denser mazes run a plain breadth-first search from S over a flat
  grid padded with walls, so no bounds check is ever needed, stopping
  the moment E is reached. (A two-ended search was tried and dropped:
  on corridors, trees and mostly-unreachable mazes the two balls
  overlap so much that it does twice the work of one search.)
"""

import os
import sys

# A maze row holds only '.', '#', 'S', 'E': translate to 1 = open, 0 = wall.
_OPEN = bytes([1 if i in (46, 83, 69) else 0 for i in range(256)])
# Same rows as ASCII '0'/'1', for building bitset rows.
_BITS = bytes.maketrans(b".SE#", b"1110")

_BITSET_MIN_OPEN = 0.6
_BITSET_MAX_LAYERS = 300


def _solve_flat(grid, width, start, goal, dist):
    """Shortest S -> E distance in one maze, or -1.

    grid is a bytes-like object, 1 for an open cell, 0 for a wall, laid
    out row-major with a one-cell wall border (width = columns + 2).
    dist is a list of -1 of the same length, reused as scratch.
    Breadth-first search from S; the first time E is generated its
    distance is the shortest, since cells leave the queue in order.
    """
    dist[start] = 0
    queue = [start]
    head = 0
    g = grid
    d = dist
    w = width
    while head < len(queue):
        u = queue[head]
        head += 1
        nd = d[u] + 1
        v = u - 1
        if g[v] and d[v] < 0:
            if v == goal:
                return nd
            d[v] = nd
            queue.append(v)
        v = u + 1
        if g[v] and d[v] < 0:
            if v == goal:
                return nd
            d[v] = nd
            queue.append(v)
        v = u - w
        if g[v] and d[v] < 0:
            if v == goal:
                return nd
            d[v] = nd
            queue.append(v)
        v = u + w
        if g[v] and d[v] < 0:
            if v == goal:
                return nd
            d[v] = nd
            queue.append(v)
    return -1


def _solve_bitset(block, rows, cols, si, ei):
    """Bitset BFS; returns the distance, -1 if unreachable, or None
    when the layer cap is hit (caller falls back to the flat search).

    block holds the maze rows joined by newlines. Cell (r, c) is bit
    r * stride + (cols - 1 - c), where stride = cols + 1; the extra
    bit per row is a wall, so shifts never leak across rows.
    """
    stride = cols + 1
    packed = 0
    step = stride
    for r in range(rows):
        row = block[r * step:r * step + cols]
        packed |= int(row.translate(_BITS), 2) << (r * step)
    sr, sc = divmod(si, step)
    er, ec = divmod(ei, step)
    start = 1 << (sr * stride + (cols - 1 - sc))
    goal = 1 << (er * stride + (cols - 1 - ec))
    frontier = start
    unvisited = packed & ~start
    depth = 0
    while frontier:
        if frontier & goal:
            return depth
        frontier = (
            ((frontier << 1) | (frontier >> 1)
             | (frontier << stride) | (frontier >> stride))
            & unvisited
        )
        unvisited ^= frontier
        depth += 1
        if depth > _BITSET_MAX_LAYERS:
            return None
    return -1


def solve_batch(data):
    """Solve every maze in one batch; data is the whole input as bytes."""
    if not data:
        return b""
    pos = 0
    nl = data.find(b"\n", pos)
    t = int(data[pos:nl])
    pos = nl + 1
    answers = []
    append_answer = answers.append
    for _ in range(t):
        nl = data.find(b"\n", pos)
        r, c = data[pos:nl].split()
        rows = int(r)
        cols = int(c)
        pos = nl + 1
        stride = cols + 1
        block = data[pos:pos + rows * stride]
        pos += rows * stride
        si = block.find(b"S")
        ei = block.find(b"E")
        translated = block.translate(_OPEN)
        open_cells = translated.count(1)
        answer = None
        if open_cells >= _BITSET_MIN_OPEN * rows * cols:
            answer = _solve_bitset(block, rows, cols, si, ei)
        if answer is None:
            grid = bytes(stride) + translated + bytes(stride)
            answer = _solve_flat(
                grid, stride, stride + si, stride + ei, [-1] * len(grid)
            )
        append_answer(answer)
    return ("\n".join(map(str, answers)) + "\n").encode()


def main():
    in_name = None
    try:
        for name in os.listdir("/input"):
            if name.endswith(".in"):
                in_name = name
                break
    except OSError:
        in_name = None
    if in_name is None:
        # No batch file: the listing's sample check (stdin -> stdout).
        sys.stdout.buffer.write(solve_batch(sys.stdin.buffer.read()))
        return
    with open("/input/" + in_name, "rb") as f:
        data = f.read()
    out = solve_batch(data)
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + in_name[:-3] + ".out", "wb") as f:
        f.write(out)


if __name__ == "__main__":
    main()
