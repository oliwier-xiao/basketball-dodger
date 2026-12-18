"""Zrzuty ekranu wydań do raportu w Raport/fig/scr_*.png.

    python -m analysis.screens [--out Raport/fig]

Renderer wydania (v0_X/basketball_dodger/render.py) działa bez okna (SDL_VIDEODRIVER=dummy). Każdy zrzut
to powtórka epizodu: wydanie, poziom trudności, ziarno, agent i numer kroku agenta (15 kroków na sekundę),
w którym zdarzenie jest widoczne. Stałe w SCREENS znalazłem szukaniem pierwszego kroku ze zdarzeniem
(napis SWISH! w v0.2, dwóch obrońców w v0.3, licznik serii z podglądem NEXT w v0.5 dla agenta plan na
ziarnach 5000 do 5039, pierścień fali po złapaniu korony przy 9 mookach w v0.5, ziarna 7000 do 7059); zapisuję je, żeby zrzuty dawało się odtworzyć bez szukania. Rozmiar PNG to natywna
rozdzielczość rendereru (scale 1,5: 960 x 600 pola gry i wiersz liczb HUD, bez linii podpowiedzi klawiszy).
"""
import argparse
import importlib
import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

from analysis.common import Bait, modules  # noqa: E402
from rl.env import ROOT  # noqa: E402

HINT_STRIP = 32            # px na dole renderera: linia małych podpowiedzi klawiszy, obcinana ze zrzutu
REPLAY_STEPS = 20          # tyle kroków przed zrzutem rysuję, żeby napisy i pierścienie zdążyły się narysować

# plik, wydanie, poziom, ziarno, agent, krok zrzutu, opis
#   agent: nazwa z baselines.AGENTS albo ("bait", parametry Bait) dla heurystyki z celowaniem i regułą korony
SCREENS = [
    ("scr_v0_1_start.png", "v0_1", 2, 5000, "heuristic", 45, "v0.1 na początku epizodu (3 s)"),
    ("scr_v0_2_swish.png", "v0_2", 2, 5000, ("bait", dict(crown_mode="ignore", aim=True, charge_safe=0.0)), 295,
     "v0.2, napis SWISH! po trafieniu swishem (3 mooki na planszy)"),
    ("scr_v0_3_obroncy.png", "v0_3", 3, 5014, "heuristic", 300, "v0.3 D3, dwaj obrońcy po przeciwnych stronach obręczy (116 px od siebie)"),
    ("scr_v0_5_podglad.png", "v0_5", 2, 5010, "plan", 1175, "v0.5, seria trafień (SERIA 2) i podgląd następnej obręczy (NEXT)"),
    ("scr_v0_5_fala.png", "v0_5", 2, 7039, ("bait", dict(crown_mode="bait", k=3, aim=True, plan=True)), 1312,
     "v0.5, pierścień fali tuż po złapaniu korony (z 9 mooków 5 wyrzuconych, 4 zostają)"),
]


def make_agent(mod, spec, seed):
    if isinstance(spec, str):
        return mod.baselines.AGENTS[spec](seed)
    kind, params = spec
    assert kind == "bait"
    return Bait(mod, seed, **params)


def render_screen(release, difficulty, seed, agent_spec, step, path):
    """Powtarza epizod do kroku step i zapisuje ostatnią klatkę z renderera wydania."""
    mod = modules(release)
    render = importlib.import_module(f"basketball_dodger_{mod.name}.render")
    pygame.init()
    renderer = render.Renderer()
    g = mod.game.Game(difficulty, seed)
    agent = make_agent(mod, agent_spec, seed)
    dt = mod.config.DT * mod.config.FRAME_SKIP
    for i in range(1, step + 1):
        _, _, terminated, truncated, _ = g.step(agent.act(g))
        if terminated or truncated:
            raise RuntimeError(f"{release} ziarno {seed}: epizod kończy się w kroku {i}, przed zrzutem w {step}")
        if i > step - REPLAY_STEPS:
            renderer.draw(g, dt, overlay=False, label="")
    w, h = renderer.screen.get_size()
    pygame.image.save(renderer.screen.subsurface((0, 0, w, h - HINT_STRIP)), str(path))
    pygame.quit()


def main(argv=None):
    ap = argparse.ArgumentParser(description="Zrzuty ekranu wydań do raportu")
    ap.add_argument("--out", default=str(ROOT / "Raport" / "fig"))
    args = ap.parse_args(argv)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, release, difficulty, seed, agent, step, _ in SCREENS:
        render_screen(release, difficulty, seed, agent, step, out / name)
        print(out / name)


if __name__ == "__main__":
    main()
