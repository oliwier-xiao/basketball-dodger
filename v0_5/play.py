"""Zagraj w Basketball Dodger albo obejrzyj agenta bazowego.

    python play.py                     # grasz ty
    python play.py --autopilot heuristic --difficulty 3
"""
import argparse

import pygame

from basketball_dodger import config as C
from basketball_dodger.baselines import AGENTS, dir_index
from basketball_dodger.game import Game
from basketball_dodger.render import Renderer

MODES = ["human"] + list(AGENTS)


def human_action(keys):
    vx = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
    vy = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])
    return dir_index(vx, vy), 1 if keys[pygame.K_SPACE] else 0


def main():
    ap = argparse.ArgumentParser(description=f"Basketball Dodger {C.RELEASE}")
    ap.add_argument("--difficulty", type=int, default=2, choices=[1, 2, 3])
    ap.add_argument("--seed", type=int, default=None, help="ziarno pierwszego epizodu (kolejne: +1)")
    ap.add_argument("--autopilot", default="human", choices=MODES)
    ap.add_argument("--scale", type=float, default=1.5)
    ap.add_argument("--frames", type=int, default=0, help="zakończ po tylu klatkach (do testów)")
    ap.add_argument("--screenshot", default=None, help="zapisz ostatnią klatkę do pliku PNG (np. do raportu)")
    args = ap.parse_args()

    pygame.init()
    pygame.display.set_caption(f"Basketball Dodger {C.RELEASE}")
    renderer = Renderer(args.scale)
    clock = pygame.time.Clock()

    seed = args.seed
    game = Game(args.difficulty, seed)
    mode = args.autopilot
    agent = None if mode == "human" else AGENTS[mode](seed)
    overlay, paused, speed, frame = True, False, 1, 0
    action = (0, 0)
    episode_return = 0.0

    def restart(new_seed):
        nonlocal game, agent, episode_return, action
        game = Game(game.difficulty, new_seed)
        agent = None if mode == "human" else AGENTS[mode](new_seed)
        episode_return, action = 0.0, (0, 0)

    running = True
    while running:
        dt = clock.tick(60) / 1000
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    running = False
                elif ev.key == pygame.K_r:
                    seed = None if seed is None else seed + 1
                    restart(seed)
                elif ev.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    game.difficulty = ev.key - pygame.K_0
                    restart(seed)
                elif ev.key == pygame.K_o:
                    overlay = not overlay
                elif ev.key == pygame.K_p:
                    paused = not paused
                elif ev.key == pygame.K_f:
                    speed = {1: 4, 4: 16, 16: 1}[speed]
                elif ev.key == pygame.K_TAB:
                    mode = MODES[(MODES.index(mode) + 1) % len(MODES)]
                    agent = None if mode == "human" else AGENTS[mode](seed)

        if not paused and not (game.terminated or game.truncated):
            for _ in range(speed):
                # agent decyduje co FRAME_SKIP ticków, tak jak w step(); człowiek co tick
                new_step = game.ticks % C.FRAME_SKIP == 0
                if agent is None:
                    action = human_action(pygame.key.get_pressed())
                elif new_step:
                    action = agent.act(game)
                if new_step:
                    game.steps += 1
                    game.prev_move, game.last_move = game.last_move, action[0]   # jak w step()
                episode_return += game.tick(*action)
                if game.terminated or game.truncated:
                    break

        label = f"{'TY' if mode == 'human' else mode}  ·  tempo x{speed}  ·  zwrot {episode_return:.2f}"
        renderer.draw(game, dt * speed, overlay, label, paused)
        frame += 1
        if args.frames and frame >= args.frames:
            running = False
    if args.screenshot:
        pygame.image.save(renderer.screen, args.screenshot)
    pygame.quit()


if __name__ == "__main__":
    main()
