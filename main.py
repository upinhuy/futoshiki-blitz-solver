"""Futoshiki Blitz: fastest inequality-grid solver.

Reads a batch of Futoshiki puzzles from /input/<id>.in (or
MAKEFUN_INPUT_DIR, or stdin when run by hand) and writes the solved
grids to /output/<id>.out (or MAKEFUN_OUTPUT_DIR, or stdout).

Method: bitmask domains + queue-driven constraint propagation
(singleton row/column elimination, inequality bound tightening),
hidden singles in every row/column, then depth-first search branching
on the cell with fewest remaining values (MRV). Deterministic.
"""

import os
import sys

sys.setrecursionlimit(10000)

_CACHE = {}


def _prep(n):
    """Precomputed tables for grid size n (cached)."""
    got = _CACHE.get(n)
    if got is not None:
        return got
    full = (1 << n) - 1
    n2 = n * n
    peers = []
    for i in range(n2):
        r, c = divmod(i, n)
        ps = []
        for cc in range(n):
            if cc != c:
                ps.append(r * n + cc)
        for rr in range(n):
            if rr != r:
                ps.append(rr * n + c)
        peers.append(tuple(ps))
    rows = [tuple(range(r * n, r * n + n)) for r in range(n)]
    cols = [tuple(c + r * n for r in range(n)) for c in range(n)]
    units = rows + cols
    low = [0] * (n + 2)   # low[v]: mask of values < v
    high = [0] * (n + 2)  # high[v]: mask of values > v
    for v in range(1, n + 1):
        low[v] = (1 << (v - 1)) - 1
        high[v] = full ^ ((1 << v) - 1)
    got = (full, n2, peers, units, low, high)
    _CACHE[n] = got
    return got


def solve_puzzle(n, givens, ineqs):
    """Solve one puzzle. givens: flat list of n*n ints (0 = empty).
    ineqs: list of (a, b) flat cell indices meaning grid[a] < grid[b].
    Returns flat list of solved values, or None."""
    full, n2, peers, units, low, high = _prep(n)
    dom = [full] * n2
    stack = []
    inq = bytearray(n2)

    def push(i):
        if not inq[i]:
            inq[i] = 1
            stack.append(i)

    for i, g in enumerate(givens):
        if g:
            dom[i] = 1 << (g - 1)
            push(i)
    # inequality adjacency: out[a] = cells b with a < b; inn[b] = cells a with a < b
    out_e = [[] for _ in range(n2)]
    in_e = [[] for _ in range(n2)]
    for a, b in ineqs:
        out_e[a].append(b)
        in_e[b].append(a)
    # cells touching an inequality must be checked even with full domains
    # (only matters once a bound moves, which the queue handles; seed them
    # anyway so the first propagation pass tightens obvious bounds)
    for a, b in ineqs:
        push(a)
        push(b)

    def propagate():
        # Drain the queue; False on contradiction.
        while stack:
            c = stack.pop()
            inq[c] = 0
            dc = dom[c]
            if dc == 0:
                return False
            if dc & (dc - 1) == 0:
                # singleton: remove its value from row/column peers
                bit = dc
                nb = ~bit
                for p in peers[c]:
                    dp = dom[p]
                    if dp & bit:
                        dp &= nb
                        if dp == 0:
                            return False
                        dom[p] = dp
                        push(p)
            # inequality bounds through c
            # c < d  ->  d loses values <= min(c)
            lo = (dc & -dc).bit_length()  # smallest value in dom[c]
            for d in out_e[c]:
                dd = dom[d]
                nd = dd & high[lo]
                if nd != dd:
                    if nd == 0:
                        return False
                    dom[d] = nd
                    push(d)
            # e < c  ->  e loses values >= max(c)
            hi = dc.bit_length()  # largest value in dom[c]
            for e in in_e[c]:
                de = dom[e]
                ne = de & low[hi]
                if ne != de:
                    if ne == 0:
                        return False
                    dom[e] = ne
                    push(e)
        return True

    def hidden_single():
        # Find one hidden single (a value possible in exactly one cell
        # of a row/column) and assign it. True if one was assigned.
        for unit in units:
            once = 0
            multi = 0
            for i in unit:
                d = dom[i]
                multi |= once & d
                once = (once | d) & ~multi
            singles = once
            while singles:
                b = singles & -singles
                singles ^= b
                for i in unit:
                    di = dom[i]
                    if di & b and di != b:
                        dom[i] = b
                        push(i)
                        return True
        return False

    def deduce():
        # Propagate + hidden singles to a fixed point. False on contradiction.
        while True:
            if not propagate():
                return False
            if not hidden_single():
                return True

    def search():
        if not deduce():
            return None
        # solved?
        best = -1
        best_cnt = 10
        for i in range(n2):
            d = dom[i]
            if d & (d - 1):
                cnt = d.bit_count()
                if cnt < best_cnt:
                    best_cnt = cnt
                    best = i
                    if cnt == 2:
                        break
        if best < 0:
            return dom
        d = dom[best]
        while d:
            b = d & -d
            d ^= b
            saved = dom[:]
            dom[best] = b
            push(best)
            r = search()
            if r is not None:
                return r
            dom[:] = saved
            del stack[:]
            for j in range(n2):
                inq[j] = 0
        return None

    sol = search()
    if sol is None:
        return None
    return [d.bit_length() for d in sol]


def solve_all(nums):
    """Parse the whole batch (flat int list) and return output text."""
    pos = 0
    t = nums[0]
    pos = 1
    out_lines = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        n2 = n * n
        givens = nums[pos:pos + n2]
        pos += n2
        ineqs = []
        for _ in range(k):
            r1 = nums[pos]
            c1 = nums[pos + 1]
            r2 = nums[pos + 2]
            c2 = nums[pos + 3]
            pos += 4
            ineqs.append((r1 * n + c1, r2 * n + c2))
        sol = solve_puzzle(n, givens, ineqs)
        if sol is None:
            # No solution (should not happen: every puzzle has one).
            # Emit the givens so output shape stays well-formed.
            sol = list(givens)
        for r in range(n):
            out_lines.append(" ".join(str(sol[r * n + c]) for c in range(n)))
    return "\n".join(out_lines) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR")
    in_path = None
    case_id = None
    if in_dir:
        try:
            names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
        except OSError:
            names = []
        if names:
            case_id = names[0][:-3]
            in_path = os.path.join(in_dir, names[0])
    if in_path is None:
        # No /input file: try the literal /input, else stdin (local check).
        try:
            names = sorted(f for f in os.listdir("/input") if f.endswith(".in"))
        except OSError:
            names = []
        if names:
            case_id = names[0][:-3]
            in_path = os.path.join("/input", names[0])
    if in_path is not None:
        with open(in_path, "rb") as fh:
            data = fh.read()
        text = solve_all(list(map(int, data.split())))
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
        try:
            os.makedirs(out_dir, exist_ok=True)
            with open(os.path.join(out_dir, case_id + ".out"), "w") as fh:
                fh.write(text)
        except OSError:
            sys.stdout.write(text)
    else:
        data = sys.stdin.buffer.read()
        if not data.strip():
            return
        sys.stdout.write(solve_all(list(map(int, data.split()))))


if __name__ == "__main__":
    main()
