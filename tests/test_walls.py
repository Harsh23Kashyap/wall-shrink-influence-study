import os
import subprocess
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import walls  # noqa: E402


def empty(size=20):
    return [[walls.FREE] * size for _ in range(size)]


def test_maps_are_seeded():
    assert walls.make_map(7) == walls.make_map(7)
    assert walls.make_map(7) != walls.make_map(8)


def test_grow_respects_budget_and_closes():
    g = empty()
    interior, wall = walls.grow(g, (10, 10), budget=16)
    assert len(wall) >= 16
    assert walls.is_closed(g, interior, wall)


def test_shrink_reaches_budget_and_closes():
    g = empty(30)
    interior, wall = walls.shrink(g, (15, 15), budget=20, half=10)
    assert len(wall) <= 20
    assert (15, 15) in interior
    assert walls.is_closed(g, interior, wall)


def test_influence_signs():
    g = empty()
    g[10][11] = walls.GOLD
    assert walls.influence(g, (10, 10), (0, 0)) < 0
    g[10][11] = walls.BARRIER
    assert walls.influence(g, (10, 10), (0, 0)) > 0


def test_gold_counted_when_adjacent_to_interior():
    g = empty()
    g[10][12] = walls.GOLD
    m = walls.metrics(g, (10, 10), {(10, 10), (11, 10)}, walls.wall_of(g, {(10, 10), (11, 10)}))
    assert m["nearby_gold"] == 1 and m["gold_enclosed"] == 1


def test_verdict_rules():
    import run_eval
    tie = {"ci95": [-0.02, 0.02], "ci90": [-0.015, 0.015], "a_higher": 10, "b_higher": 10}
    assert run_eval.verdict(tie) == "tie"
    wide = {"ci95": [-0.1, 0.1], "ci90": [-0.08, 0.08], "a_higher": 10, "b_higher": 10}
    assert run_eval.verdict(wide) == "inconclusive"
    few = dict(tie, a_higher=2, b_higher=1)
    assert run_eval.verdict(few) == "inconclusive"


def test_runner_refuses_without_seal():
    import pytest
    if os.path.exists(os.path.join(PKG, "results", "freeze.json")):
        pytest.skip("sealed: running the runner here would start the evaluation")
    r = subprocess.run([sys.executable, os.path.join(PKG, "scripts", "run_eval.py")], capture_output=True, text=True)
    assert r.returncode != 0
    assert not os.path.exists(os.path.join(PKG, "results", "eval", "maps.jsonl"))
