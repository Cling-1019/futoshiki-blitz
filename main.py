"""Futoshiki Blitz solver: batch of puzzles, each with a unique solution.

Backtracking with minimum-remaining-values cell choice; candidate
masks combine row/column usage with inequality bounds (a cell that
must exceed k neighbours cannot hold a value <= k, and vice versa).
Input /input/<id>.in, output /output/<id>.out; stdin/stdout when no
input directory is mounted (the brief's sample check).
"""

import os
import sys


def solve(n, grid, cons):
    greater = [[] for _ in range(n * n)]  # neighbours this cell must exceed
    lesser = [[] for _ in range(n * n)]  # neighbours this cell must stay under
    for r1, c1, r2, c2 in cons:
        a, b = r1 * n + c1, r2 * n + c2
        greater[b].append(a)
        lesser[a].append(b)
    cells = [grid[r][c] for r in range(n) for c in range(n)]
    row_used = [0] * n
    col_used = [0] * n
    for i, v in enumerate(cells):
        if v:
            row_used[i // n] |= 1 << v
            col_used[i % n] |= 1 << v
    full = (1 << (n + 1)) - 2

    def candidates(i):
        mask = full & ~row_used[i // n] & ~col_used[i % n]
        lo = 1
        for j in greater[i]:
            lo = max(lo, (cells[j] + 1) if cells[j] else 2)
        hi = n
        for j in lesser[i]:
            hi = min(hi, (cells[j] - 1) if cells[j] else n - 1)
        if lo > 1:
            mask &= ~((1 << lo) - 1)
        if hi < n:
            mask &= (1 << (hi + 1)) - 1
        return mask

    def search(left):
        if left == 0:
            return True
        best, best_mask, best_count = -1, 0, 99
        for i in range(n * n):
            if cells[i]:
                continue
            mask = candidates(i)
            count = bin(mask).count("1")
            if count == 0:
                return False
            if count < best_count:
                best, best_mask, best_count = i, mask, count
                if count == 1:
                    break
        r, c = divmod(best, n)
        m = best_mask
        while m:
            bit = m & -m
            v = bit.bit_length() - 1
            cells[best] = v
            row_used[r] |= bit
            col_used[c] |= bit
            if search(left - 1):
                return True
            row_used[r] &= ~bit
            col_used[c] &= ~bit
            cells[best] = 0
            m ^= bit
        return False

    search(cells.count(0))
    return [" ".join(str(cells[r * n + c]) for c in range(n)) for r in range(n)]


def run(text):
    nums = iter(text.split())
    t = int(next(nums))
    out = []
    for _ in range(t):
        n, k = int(next(nums)), int(next(nums))
        grid = [[int(next(nums)) for _ in range(n)] for _ in range(n)]
        cons = [tuple(int(next(nums)) for _ in range(4)) for _ in range(k)]
        out.extend(solve(n, grid, cons))
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = []
    if os.path.isdir(in_dir):
        names = sorted(x for x in os.listdir(in_dir) if x.endswith(".in"))
    if names:
        os.makedirs(out_dir, exist_ok=True)
        for name in names:
            with open(os.path.join(in_dir, name)) as f:
                result = run(f.read())
            with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
                f.write(result)
    else:
        sys.stdout.write(run(sys.stdin.read()))


if __name__ == "__main__":
    main()
