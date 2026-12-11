"""Minimum Spanning Tree solver — Kruskal + union-find, tuned for speed.

Reads one graph from /input/<id>.in and writes the exact MST total weight
(or -1 when disconnected) to /output/<id>.out.

Input format: first line "n m", then m lines "u v w" (0-based, undirected,
0 <= w < 2**62). n in 1..50000, m in 0..100000. The answer may exceed 2**63
and is written in full. Python 3.13, standard library only, no network.

Speed notes (chosen by local benchmarking on near-limit graphs):
- Parse with C-level map(int, data.split()).
- Edges are packed into single ints, (w << 32) | (u << 16) | v, built with
  C-level map/operator calls; sorting plain ints beats sorting tuples, and
  beats sorting (u, v, w) triples by weight key, on every graph shape except
  all-equal weights (where it loses ~30 ms on an 87k-edge graph — accepted,
  it wins on the other shapes and overall).
- Union-find with inlined path halving + union by size, early stop once
  n - 1 edges are taken. Deterministic: same input -> same output.
"""

import os
from itertools import repeat
from operator import lshift, or_

INPUT_DIR = "/input"
OUTPUT_DIR = "/output"


def main():
    names = os.listdir(INPUT_DIR)
    fname = names[0]
    with open(INPUT_DIR + "/" + fname, "rb") as f:
        data = f.read()

    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]

    # One vertex is always connected; its answer is 0 whatever the edges are.
    if n == 1:
        ans = 0
    elif m < n - 1:
        # A connected graph needs at least n - 1 edges.
        ans = -1
    else:
        # Pack (w, u, v) into one int: (w << 32) | (u << 16) | v.
        # u, v < 50000 < 2**16, so the packing is order-preserving in w.
        edges = list(map(or_,
                         map(lshift, nums[4::3], repeat(32)),
                         map(or_,
                             map(lshift, nums[2::3], repeat(16)),
                             nums[3::3])))
        edges.sort()

        parent = list(range(n))
        size = [1] * n
        total = 0
        taken = 0
        need = n - 1
        for e in edges:
            w = e >> 32
            u = (e >> 16) & 0xFFFF
            v = e & 0xFFFF
            # find(u) with path halving, inlined
            while parent[u] != u:
                parent[u] = parent[parent[u]]
                u = parent[u]
            ru = u
            # find(v) with path halving, inlined
            while parent[v] != v:
                parent[v] = parent[parent[v]]
                v = parent[v]
            if ru != v:
                # union by size
                if size[ru] < size[v]:
                    ru, v = v, ru
                parent[v] = ru
                size[ru] += size[v]
                total += w
                taken += 1
                if taken == need:
                    break
        ans = total if taken == need else -1

    out_name = fname[:-3] + ".out" if fname.endswith(".in") else fname + ".out"
    with open(OUTPUT_DIR + "/" + out_name, "w") as f:
        f.write(str(ans))
        f.write("\n")


if __name__ == "__main__":
    main()
