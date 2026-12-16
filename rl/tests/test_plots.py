from rl.plots import FIGURES, main


def test_wykresy_powstaja_i_sa_powtarzalne(tmp_path):
    main(["--out", str(tmp_path / "a")])
    main(["--out", str(tmp_path / "b")])
    for name in FIGURES:
        data = (tmp_path / "a" / name).read_bytes()
        assert data.startswith(b"%PDF")
        assert data == (tmp_path / "b" / name).read_bytes()
