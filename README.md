# Working with CFGs — CS 4390/5390 (Fall 2025)

This repo extends the previous assignment’s CFG code with four utility functions:

- `get_path_lengths(cfg, entry)`: shortest edge-distance from `entry` to each reachable node.
- `reverse_postorder(cfg, entry)`: DFS-based reverse postorder over the reachable subgraph.
- `find_back_edges(cfg, entry)`: identifies DFS back edges `(u, v)` where `v` is an ancestor.
- `is_reducible(cfg, entry)`: marks a CFG as reducible iff every back edge `u→v` goes to a node `v` that **dominates** `u` (standard practical criterion).

The function names, parameters, and return types follow the assignment handout. :contentReference[oaicite:4]{index=4} :contentReference[oaicite:5]{index=5} :contentReference[oaicite:6]{index=6} :contentReference[oaicite:7]{index=7}

## Files
- `cfg_utils.py` — implementations.
- `tests/test_cfg_utils.py` — small regression tests.
- `README.md` — this file.

## Usage
```bash
python - <<'PY'
from cfg_utils import get_path_lengths, reverse_postorder, find_back_edges, is_reducible

cfg = {"entry":["A"], "A":["B","C"], "B":["D"], "C":["D"], "D":[]}
print("Dists:", get_path_lengths(cfg, "entry"))
print("RPO:", reverse_postorder(cfg, "entry"))
print("Back:", find_back_edges(cfg, "entry"))
print("Reducible:", is_reducible(cfg, "entry"))
PY
