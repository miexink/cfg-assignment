# tests/test_cfg_utils.py
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from cfg_utils import get_path_lengths, reverse_postorder, find_back_edges, is_reducible

def test_linear():
    # entry -> A -> B -> C
    cfg = {"entry": ["A"], "A": ["B"], "B": ["C"], "C": []}
    assert get_path_lengths(cfg, "entry") == {"entry": 0, "A": 1, "B": 2, "C": 3}
    rpo = reverse_postorder(cfg, "entry")
    # Valid RPO must start with entry and respect topological-like ordering
    assert rpo[0] == "entry"
    assert find_back_edges(cfg, "entry") == []
    assert is_reducible(cfg, "entry")

def test_if_join():
    # entry -> A -> C
    #        \-> B -^
    cfg = {"entry": ["A", "B"], "A": ["C"], "B": ["C"], "C": []}
    d = get_path_lengths(cfg, "entry")
    assert d["entry"] == 0 and d["A"] == 1 and d["B"] == 1 and d["C"] == 2
    edges = find_back_edges(cfg, "entry")
    assert edges == []
    assert is_reducible(cfg, "entry")

def test_simple_loop():
    # entry -> H -> T -> H (back) ; T -> exit
    cfg = {
        "entry": ["H"],
        "H": ["T"],
        "T": ["H", "exit"],
        "exit": []
    }
    backs = find_back_edges(cfg, "entry")
    assert ("T", "H") in backs
    assert is_reducible(cfg, "entry")

def test_nested_loops():
    # entry->H1->B1->H1 (back) and B1->H2->B2->H2 (back)->exit
    cfg = {
        "entry": ["H1"],
        "H1": ["B1"],
        "B1": ["H1", "H2"],
        "H2": ["B2"],
        "B2": ["H2", "exit"],
        "exit": []
    }
    backs = set(find_back_edges(cfg, "entry"))
    assert ("B1", "H1") in backs and ("B2", "H2") in backs
    assert is_reducible(cfg, "entry")

def test_irreducible_diamond_with_cross():
    # Classic irreducible shape (two-entry loop):
    # entry->A->[B, C]; B->D; C->D; D->[B, exit]
    # Add cross-edge A->D so loop can be entered from A and B (two entries).
    cfg = {
        "entry": ["A"],
        "A": ["B", "C", "D"],  # cross edge A->D
        "B": ["D"],
        "C": ["D"],
        "D": ["B", "exit"],
        "exit": []
    }
    # There is a cycle B->D->B. Head would be B or D,
    # but cross-edge A->D creates a second entry to the loop region.
    assert not is_reducible(cfg, "entry")
