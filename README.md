# Minimum Spanning Tree Blitz: Fastest Solver Wins

[![Minimum Spanning Tree Blitz: Fastest Solver Wins](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![Rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/museshiro/mst-blitz-fastest-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![Reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/museshiro/mst-blitz-fastest-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Entry for the [Minimum Spanning Tree Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa) bounty on make.fun.

## What it does

`main.py` reads one undirected weighted graph from `/input/<id>.in` and writes
the exact total weight of its minimum spanning tree to `/output/<id>.out`,
or `-1` when the graph is not connected. A single vertex scores `0`.
Weights go up to 2^62 − 1 and the answer can exceed 2^63, so everything is
exact Python integers — no floats anywhere.

## Algorithm

Kruskal + union-find, with the constant factors squeezed:

- **Parse:** the whole file is read at once and converted with C-level
  `map(int, data.split())`.
- **Sort:** each edge is packed into a single int,
  `(w << 32) | (u << 16) | v` (valid since `u, v < 50000 < 2**16`), built
  with C-level `map`/`operator` calls. Sorting plain ints beats sorting
  tuples, and beats sorting `(u, v, w)` triples by weight key, on every
  near-limit graph shape we benchmarked except all-equal weights.
- **Union-find:** path halving inlined in the main loop, union by size,
  early stop once `n − 1` edges are taken. Self-loops and parallel edges
  are handled naturally (a loop never joins two components; of parallel
  edges the lightest useful one wins).
- **Fast paths:** `n == 1` → `0`; `m < n - 1` → `-1` without sorting.

Four sort/pack variants were benchmarked head-to-head on near-limit graphs
before choosing this one: plain `(w, u, v)` tuple sort (slowest, ~1.50 s
total over 8 graphs), sort by weight key with `itemgetter` (~1.21 s),
packed-int sort built with a Python comprehension (~1.24 s), and this
packed-int sort built with C-level `map` (~1.15 s). A hybrid that switches
to the key sort when the weight range is tiny won only on the all-equal
graph (~0.13 s vs ~0.16 s) but lost a few ms on every other graph to its
min/max scan, so the single packed-int path was kept.
- Deterministic: the same input always produces the same output bytes.

Python 3.13, standard library only, no network. `stdin` is never read and
nothing is printed; the answer goes only to `/output/<id>.out`.

## Local testing

The program expects the grading layout (`/input/<id>.in`,
`/output/<id>.out`). To test locally with `bwrap` (bind-mounts throwaway
dirs onto those paths):

```sh
mkdir -p /tmp/mst/in /tmp/mst/out
cp <case>.in /tmp/mst/in/<id>.in
bwrap --tmpfs / --ro-bind /usr /usr --ro-bind /lib /lib --ro-bind /lib64 /lib64 \
  --ro-bind /etc /etc --ro-bind /home /home \
  --bind /tmp/mst/in /input --bind /tmp/mst/out /output --dev /dev --proc /proc \
  /usr/bin/python3 main.py
cat /tmp/mst/out/<id>.out
```

It passes all 7 public examples in the kit (`ex1`–`ex6`, `p1-practice`)
plus 19 extra edge cases (single vertex with loops, disconnected graphs,
parallel edges, all-equal weights, weights of 2^62 − 1, answers past
2^63, random graphs up to 50,000 vertices / 100,000 edges checked against
an independent reference Kruskal).

## Local benchmarks

Wall time including interpreter startup, Python 3.12.3, median of 7 runs
(the grader runs Python 3.13, which is slightly faster; hidden-test cap is
1.05–1.28 s per test):

| graph | size | median |
|---|---|---|
| max random, full-range weights | 50,000 v / 100,000 e | 0.236 s |
| dense (390 vertices, complete + repeats) | 77,865 e | 0.130 s |
| many equal weights (1–3) | 27,720 v / 87,120 e | 0.165 s |
| long chain + extra edges | 49,800 v / 59,001 e | 0.148 s |
| star + extra edges | 39,600 v / 58,079 e | 0.130 s |
| disconnected, two halves | 49,800 v / 59,000 e | 0.145 s |
| zeros and giants | 21,120 v / 60,720 e | 0.136 s |
| practice test (kit) | 17,600 v / 50,600 e | 0.116 s |

Bare `python3 -c pass` startup on the same machine: ~0.025 s. The slowest
near-limit graph runs in ~0.24 s wall — roughly 4× under the tightest cap.

## License

MIT — see [LICENSE](LICENSE).
