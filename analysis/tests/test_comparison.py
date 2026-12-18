"""Test zestawienia agentów: tabela ma wszystkich agentów i te same ziarna (potrzebuje wyników w results/)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from analysis import comparison  # noqa: E402


def test_zestawienie_ma_wszystkich_agentow_na_tych_samych_ziarnach():
    data = comparison.groups()
    names = [name for name, _, _ in data]
    assert names[:5] == list(comparison.BASELINE_AGENTS)
    assert names[-1] == "PPO 2 mln kroków"
    for name, _, rows in data:
        seeds = {int(r["seed"]) for r in rows}
        assert seeds == set(range(5000, 5030)), name
    assert "BC crown3" in comparison.render()
