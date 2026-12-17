"""Test rysunków do raportu: pliki powstają i nie są puste (presja na małej próbce epizodów)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from analysis import figures  # noqa: E402


def test_figury_powstaja(tmp_path):
    figures.main(["--out", str(tmp_path), "--episodes", "3"])
    expected = ["korona_decyzja.pdf", "swish_decyzja.pdf", "presja.pdf", "ewolucja_ppo.pdf"]
    for name in expected:
        path = tmp_path / name
        assert path.is_file() and path.stat().st_size > 1000, name
    # bez daty utworzenia te same dane dają ten sam plik
    assert b"CreationDate" not in (tmp_path / "korona_decyzja.pdf").read_bytes()


def test_prawdopodobienstwo_idzie_po_korone():
    """Odtworzenie liczb z round5/evE/report_b_crowd70.txt (n >= 10, ziarna treningu łączone)."""
    p = figures.crown_go_table(figures.CROWD_FILES)
    cr = p["CR_T20"][10]
    bcrl = p["bcrl_T20"][10]
    assert cr[1] == 102 and round(cr[0], 2) == 0.74
    assert bcrl[1] == 66 and round(bcrl[0], 2) == 0.33


def test_zrzuty_powstaja(tmp_path):
    from analysis import screens

    screens.main(["--out", str(tmp_path)])
    names = [row[0] for row in screens.SCREENS]
    assert len(names) == 5
    for name in names:
        assert (tmp_path / name).stat().st_size > 10_000, name
