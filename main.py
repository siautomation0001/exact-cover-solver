#!/usr/bin/env python3
"""Exact cover: lexicographically smallest cover by row index.

Rows are bitmasks of the columns they cover (C <= 30, R <= 64).
The smallest ascending cover is built greedily: at each step take the
smallest row index that still permits some exact cover of the remaining
columns using only later, non-conflicting rows. Feasibility is checked
with a most-constrained-column bitmask search, memoized per instance.
"""
import os
import sys


def build_structures(R, C, rowmask):
    by_col = [0] * C
    for r, m in enumerate(rowmask):
        mm = m
        while mm:
            b = mm & -mm
            mm ^= b
            by_col[b.bit_length() - 1] |= 1 << r
    conflict = [0] * R
    for r, m in enumerate(rowmask):
        c = 0
        mm = m
        while mm:
            b = mm & -mm
            mm ^= b
            c |= by_col[b.bit_length() - 1]
        conflict[r] = c
    return by_col, conflict


def solve_instance(R, C, rowmask, by_col, conflict):
    full = (1 << C) - 1
    union = 0
    for m in rowmask:
        union |= m
    if union != full:
        return None
    mem = {}

    def feasible(rem, allowed):
        if rem == 0:
            return True
        key = (rem, allowed)
        got = mem.get(key)
        if got is not None:
            return got
        best = -1
        best_n = 1000
        c = rem
        while c:
            b = c & -c
            c ^= b
            i = b.bit_length() - 1
            n = (by_col[i] & allowed).bit_count()
            if n == 0:
                mem[key] = False
                return False
            if n < best_n:
                best_n = n
                best = i
                if n == 1:
                    break
        opts = by_col[best] & allowed
        while opts:
            rb = opts & -opts
            opts ^= rb
            r = rb.bit_length() - 1
            if feasible(rem & ~rowmask[r], allowed & ~conflict[r]):
                mem[key] = True
                return True
        mem[key] = False
        return False

    rem = full
    allowed = (1 << R) - 1
    last = -1
    chosen = []
    while rem:
        found = False
        r = last + 1
        while r < R:
            m = rowmask[r]
            if m & rem and not (m & ~rem):
                if feasible(rem & ~m, allowed & ~conflict[r] & ~((1 << (r + 1)) - 1)):
                    chosen.append(r)
                    rem &= ~m
                    allowed &= ~conflict[r] & ~((1 << (r + 1)) - 1)
                    last = r
                    found = True
                    break
            r += 1
        if not found:
            return None
    return chosen


def parse_and_solve(text):
    lines = [l for l in text.splitlines() if l.strip()]
    t = int(lines[0])
    i = 1
    out = []
    for _ in range(t):
        R, C = (int(x) for x in lines[i].split())
        i += 1
        rowmask = []
        for _ in range(R):
            m = 0
            for c in lines[i].split():
                m |= 1 << int(c)
            rowmask.append(m)
            i += 1
        by_col, conflict = build_structures(R, C, rowmask)
        sol = solve_instance(R, C, rowmask, by_col, conflict)
        out.append("-1" if sol is None else " ".join(str(x) for x in sol))
    return "\n".join(out)


def main():
    sys.setrecursionlimit(10000)
    inp = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outp = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    for name in os.listdir(inp):
        if name.endswith(".in"):
            text = open(os.path.join(inp, name), encoding="utf-8").read()
            open(os.path.join(outp, name[:-3] + ".out"), "w", encoding="utf-8").write(parse_and_solve(text) + "\n")


if __name__ == "__main__":
    main()
