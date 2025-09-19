# cfg_utils.py
from collections import deque, defaultdict

def get_path_lengths(cfg, entry):
    """
    BFS shortest path lengths (in edges) from entry to each reachable node.
    Unreachable nodes are omitted.
    """
    dist = {entry: 0}
    q = deque([entry])
    while q:
        u = q.popleft()
        for v in cfg.get(u, []):
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def reverse_postorder(cfg, entry):
    """
    Reverse postorder (RPO) over nodes reachable from entry.
    """
    visited = set()
    post = []

    def dfs(u):
        visited.add(u)
        for v in cfg.get(u, []):
            if v not in visited:
                dfs(v)
        post.append(u)

    dfs(entry)
    # If the graph dictionary contains unreachable nodes, RPO is defined
    # only for the reachable subgraph from entry (typical for flow graphs).
    return list(reversed(post))


def find_back_edges(cfg, entry):
    """
    DFS with colors to find back edges: those to an ancestor (GRAY).
    Returns list of (u, v).
    """
    WHITE, GRAY, BLACK = 0, 1, 2
    color = defaultdict(lambda: WHITE)
    back = []

    def dfs(u):
        color[u] = GRAY
        for v in cfg.get(u, []):
            if color[v] == WHITE:
                dfs(v)
            elif color[v] == GRAY:
                # v is on the current DFS stack => back edge u -> v
                back.append((u, v))
        color[u] = BLACK

    dfs(entry)
    return back


# ---- Helpers for reducibility ----

def _compute_dominators(cfg, entry):
    """
    Iterative dataflow to compute dominator sets.
    dom[entry] = {entry}; for others, dom[n] = {n} ∪ ⋂_{p in preds[n]} dom[p]
    Returns: dict node -> set of nodes dominating 'node', restricted to reachable nodes.
    """
    # Collect reachable nodes first
    reachable = set()

    def dfs(u):
        if u in reachable: return
        reachable.add(u)
        for v in cfg.get(u, []):
            dfs(v)

    dfs(entry)

    preds = {n: set() for n in reachable}
    for u in reachable:
        for v in cfg.get(u, []):
            if v in reachable:
                preds[v].add(u)

    dom = {n: set(reachable) for n in reachable}
    dom[entry] = {entry}

    changed = True
    while changed:
        changed = False
        for n in reachable:
            if n == entry:
                continue
            new_dom = {n}
            if preds[n]:
                inter = None
                for p in preds[n]:
                    if inter is None:
                        inter = dom[p].copy()
                    else:
                        inter &= dom[p]
                new_dom |= inter if inter is not None else set()
            else:
                # No preds among reachable (shouldn't happen for flow graphs except entry),
                # keep {n} to avoid empty set.
                new_dom |= set()
            if new_dom != dom[n]:
                dom[n] = new_dom
                changed = True
    return dom, reachable


def is_reducible(cfg, entry):
    """
    Practical reducibility test:
    - Compute back edges via DFS.
    - Compute dominators.
    - A flow graph is (structurally) reducible if every back edge u->v goes to a node v that dominates u.
    This criterion is standard for reducible (natural-loop) CFGs.
    """
    back = find_back_edges(cfg, entry)
    dom, reachable = _compute_dominators(cfg, entry)
    # Only consider back edges within the reachable subgraph
    for u, v in back:
        if u in reachable and v in reachable:
            if v not in dom.get(u, set()):
                return False
    return True
