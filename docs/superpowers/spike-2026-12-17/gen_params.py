import importlib, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
def load(path):
    for k in [k for k in sys.modules if k.startswith("hoopdodger")]: del sys.modules[k]
    sys.path.insert(0, path); C = importlib.import_module("hoopdodger.config"); sys.path.pop(0)
    return {k: getattr(C, k) for k in dir(C) if k.isupper()}
out = ["# Finalne parametry (spike strojeniowy, rundy 1-3)\n", "Wygenerowane z `gen_params.py` z zmodyfikowanych kopii `v0_1`..`v0_5` vs oryginały (`old/`). Format: nazwa: stara -> nowa.\n"]
for v in ("v0_1", "v0_2", "v0_3", "v0_4", "v0_5"):
    o = load(f"{HERE}/old/{v}"); n = load(f"{HERE}/{v}")
    out.append(f"\n## {v}\n")
    out.append("| nazwa | stara | nowa |\n|---|---|---|")
    for k in sorted(set(o) | set(n)):
        if k in ("DIFFICULTIES", "REWARDS", "RELEASE"): continue
        if o.get(k) != n.get(k): out.append(f"| {k} | {o.get(k, '(brak)')} | {n.get(k)} |")
    for k in sorted(set(o["REWARDS"]) | set(n["REWARDS"])):
        if o["REWARDS"].get(k) != n["REWARDS"].get(k): out.append(f"| REWARDS.{k} | {o['REWARDS'].get(k, '(brak)')} | {n['REWARDS'].get(k)} |")
    for d in (1, 2, 3):
        od, nd = o["DIFFICULTIES"][d], n["DIFFICULTIES"][d]
        out.append(f"| DIFFICULTIES[{d}] (sufit mookow, spawn_every, fast_share; hoop_time, orbiters bez zmian) | ({od['chasers']}, {od['spawn_every']}, {od['fast_share']}) | ({nd['chasers']}, {nd['spawn_every']}, {nd['fast_share']}) |")
out.append("""
## Zmiany mechaniki (kod, poza liczbami)
- Wszystkie wydania: per_tick=0; poprawka spawnu (timer odnawia sie co okres takze przy suficie; rampa spawn_every do 60% w 90 s); `Chaser.born`; statystyki `swishes, charged, rim_outs, outs_wave, outs_king, outs_new`.
- v0.1: kazdy trafiony kosz bonkuje tylko NAJBLIZSZEGO mooka w BONK_RADIUS=110 (brak swisha). Opcjonalne, domyslnie wylaczone i NIE zalecane: SHOT_ROOT, HIT_CANCELS_SHOT (testowane, nie tworza dylematu).
- v0.2-v0.5: swish = ladowany rzut (ladunek >= SWISH_MIN_CHARGE), d > SHOT_RANGE (SWISH_3PT_ONLY) i reach-d in [0, W_SWISH]; nagroda swish +0.3; bonk najblizszego tylko przy swishu (R1: BONK_ON_MAKE=False, SWISH_BONKS=1). RIM_ON: reach-d > RIM_MAX przy rzucie ladowanym = rim out (nagroda -0.05, zdarzenia 'miss'). Zdarzenia dla renderera: ('swish',x,y,None).
- Opcja R2 (spojny bonk od v0.1): BONK_ON_MAKE=True, SWISH_BONKS=2; wymaga ok. -25% spawn_every (np. v0.5 D2: 3.8 zamiast 5.5) zeby krzywa korony nadal przechodzila przez zero przy n~3.
- v0.4/v0.5: fala R_WAVE przy zlapaniu korony (mooki, nie obroncy), KING_TIME, korona >= CROWN_MIN_DIST od gracza i >= CROWN_HOOP_DIST od obreczy, crown=0, out za kazdego wyautowanego (fala i KING). Obserwacja +3 cechy: chasers_frac, wave_chasers, crown_eta. CROWN_BREAKS_STREAK (v0.5) zbadane, wylaczone.
- v0.1 (runda 4): decyzja 'ganiac obrecz vs odpuscic' - ganianie dominuje wszedzie (+1.6..+3.7), bez zmian parametrow; v0.1 = rozgrzewka.
- Agent `bait` (BaitAgent w baselines.py) oraz `heur_crown3` (heurystyka + regula korony k=3, bez celowania i bez charge_safe).
""")
open(f"{HERE}/params_final.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
