"""Rysowanie gry w pygame. Symulacja (game.py) nie zależy od tego pliku."""
import math

import pygame

from . import config as C
from .game import clamp, dist

FLOOR = (185, 124, 68)
LINE = (255, 244, 220)
INK = (22, 17, 12)
WHITE = (255, 255, 255)
ORANGE = (255, 122, 26)
GOLD = (255, 210, 63)
RED = (229, 72, 77)
PURPLE = (139, 92, 246)
TEAL = (45, 212, 191)
GREEN = (61, 220, 151)
DANGER = (255, 90, 103)
GREY = (123, 135, 148)
PANEL = (14, 20, 28)
MUTED = (146, 161, 181)


class Renderer:
    def __init__(self, scale=1.5, hud_height=84):
        self.s = scale
        self.hud_h = hud_height
        self.size = (int(C.W * scale), int(C.H * scale) + hud_height)
        self.screen = pygame.display.set_mode(self.size)
        self.court = pygame.Surface((C.W, C.H), pygame.SRCALPHA)
        self.fx = []
        self.font_big = pygame.font.SysFont("dejavusans,arial", 26, bold=True)
        self.font = pygame.font.SysFont("dejavusans,arial", 15, bold=True)
        self.font_small = pygame.font.SysFont("dejavusansmono,consolas,monospace", 13)
        self.floor = self._make_floor()

    def _make_floor(self):
        f = pygame.Surface((C.W, C.H))
        f.fill(FLOOR)
        for x in range(0, C.W, 32):
            shade = (176, 117, 64) if (x // 32) % 2 else (190, 130, 74)
            pygame.draw.rect(f, shade, (x, 0, 32, C.H))
            pygame.draw.line(f, (150, 100, 55), (x, 0), (x, C.H))
        pygame.draw.rect(f, LINE, (10, 10, C.W - 20, C.H - 20), 2)
        pygame.draw.line(f, LINE, (C.W // 2, 10), (C.W // 2, C.H - 10), 2)
        pygame.draw.circle(f, LINE, (C.W // 2, C.H // 2), 48, 2)
        return f

    # ------------------------------------------------------------- prymitywy

    def _circle_alpha(self, color, pos, r, width=0, alpha=255):
        surf = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
        pygame.draw.circle(surf, (*color, alpha), (r + 2, r + 2), r, width)
        self.court.blit(surf, (pos[0] - r - 2, pos[1] - r - 2))

    def _text(self, text, pos, color=WHITE, font=None, alpha=255, center=False):
        img = (font or self.font).render(text, True, color)
        img.set_alpha(alpha)
        rect = img.get_rect(center=pos) if center else img.get_rect(topleft=pos)
        self.court.blit(img, rect)

    def _face(self, x, y, look, mood):
        """mood: "angry" (mooki zawsze), "scared" (tylko gdy uciekają w trybie KING), "calm" (gracz)."""
        scared = mood == "scared"
        for s in (-1, 1):
            pygame.draw.circle(self.court, WHITE, (x + s * 4, y - 2), 4 if scared else 3)
            pygame.draw.circle(self.court, INK, (x + s * 4 + (0 if scared else look), y - 1), 1)
        if mood == "angry":
            for s in (-1, 1):
                # brwi w „V”: zewnętrzny koniec wysoko, wewnętrzny nisko nad nosem
                pygame.draw.line(self.court, INK, (x + s * 8, y - 9), (x + s * 1, y - 4), 3)
            pygame.draw.lines(self.court, INK, False, [(x - 5, y + 7), (x - 2, y + 5), (x + 2, y + 5), (x + 5, y + 7)], 2)
        elif scared:
            for s in (-1, 1):
                pygame.draw.line(self.court, INK, (x + s * 2, y - 9), (x + s * 7, y - 7), 2)
            pygame.draw.lines(self.court, INK, False, [(x - 5 + k * 2, y + 6 - (k % 2) * 2) for k in range(6)], 1)
        else:
            pygame.draw.arc(self.court, INK, (x - 4, y, 8, 6), math.pi * 1.1, math.pi * 1.9, 2)

    def _body(self, x, y, r, color, look, mood):
        x, y = int(x), int(y)
        pygame.draw.circle(self.court, color, (x, y), int(r))
        pygame.draw.circle(self.court, INK, (x, y), int(r), 2)
        self._face(x, y, look, mood)

    def _hoop(self, x, y, alpha=255):
        x, y = int(x), int(y)
        surf = pygame.Surface((40, 44), pygame.SRCALPHA)
        pygame.draw.rect(surf, (244, 244, 244, alpha), (4, 0, 32, 5))
        pygame.draw.ellipse(surf, (*ORANGE, alpha), (6, 17, 28, 10), 3)
        for k in range(-2, 3):
            pygame.draw.line(surf, (255, 255, 255, int(alpha * 0.7)), (20 + k * 6, 24), (20 + k * 3.5, 36))
        self.court.blit(surf, (x - 20, y - 30))

    def _arc(self, color, pos, r, frac, width):
        if frac <= 0:
            return
        rect = pygame.Rect(0, 0, r * 2, r * 2)
        rect.center = (int(pos[0]), int(pos[1]))
        start = math.pi / 2
        pygame.draw.arc(self.court, color, rect, start, start + 2 * math.pi * frac, width)

    def _crown(self, x, y, sz):
        pts = [(x - sz, y + sz * .6), (x - sz, y - sz * .2), (x - sz * .5, y + sz * .2), (x, y - sz * .7),
               (x + sz * .5, y + sz * .2), (x + sz, y - sz * .2), (x + sz, y + sz * .6)]
        pygame.draw.polygon(self.court, GOLD, pts)
        pygame.draw.polygon(self.court, INK, pts, 2)

    def _dashed(self, color, a, b, dash=6, width=1):
        d = dist(a[0], a[1], b[0], b[1])
        if d < 1:
            return
        n = int(d / dash)
        for i in range(0, n, 2):
            t0, t1 = i / n, min(1, (i + 1) / n)
            pygame.draw.line(self.court, color, (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                             (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1), width)

    # ---------------------------------------------------------------- klatka

    def draw(self, g, dt, overlay=True, label="", paused=False):
        for ev in g.events:
            self.fx.append([ev, 0.0])
        g.events.clear()
        self.fx = [[e, a + dt] for e, a in self.fx if a + dt < 0.9]

        self.court.blit(self.floor, (0, 0))
        h = g.hoop
        p = (g.px, g.py)
        nx, ny = g.next_hoop
        if h is not None:
            self._dashed((255, 255, 255), (h.x, h.y), (nx, ny), 5)
        self._circle_alpha(WHITE, (int(nx), int(ny)), 22, 1, 130)
        self._hoop(nx, ny, 90)
        self._text("NEXT", (nx, ny + 30), WHITE, self.font, 190, center=True)
        if h is not None:
            d = g.hoop_dist()
            if g.charging or g.charge > 0:
                reach = g.reach()
                rr = int(reach)
                self._circle_alpha(GOLD, (int(h.x), int(h.y)), rr, 0, 40)
                self._circle_alpha(GOLD, (int(h.x), int(h.y)), rr, 2, 255 if d <= reach else 150)
            inside = d <= C.SHOT_RANGE
            self._circle_alpha(GREEN if inside else WHITE, (int(h.x), int(h.y)), int(C.SHOT_RANGE), 0, 55 if inside else 18)
            self._circle_alpha(GREEN if inside else WHITE, (int(h.x), int(h.y)), int(C.SHOT_RANGE), 1, 220 if inside else 110)
            if g.orbiters:
                self._circle_alpha(TEAL, (int(h.x), int(h.y)), int(C.ORB_RING), 1, 70)
            frac = clamp(h.time / h.time_max, 0, 1)
            self._arc(GREEN if frac > .35 else DANGER, (h.x, h.y), 22, frac, 4)
            self._hoop(h.x, h.y)
            if g.charging:
                pygame.draw.line(self.court, DANGER if g.line_blocked() else GREEN, p, (h.x, h.y), 2)
        else:
            self._text(f"PRZERWA {g.gap_left:.1f}s", (C.W / 2, 24), DANGER, self.font, 230, center=True)
        if g.crown is not None:
            cr = g.crown
            self._arc(GOLD, (cr.x, cr.y), 20, cr.time / C.CROWN_LIFE, 3)
            self._crown(cr.x, cr.y, 12)

        if overlay:
            if h is not None:
                self._dashed(GOLD, p, (h.x, h.y), 4)
            for i, e in enumerate(g.nearest_chasers(3)):
                pygame.draw.line(self.court, (235, 235, 235), p, (e.x, e.y), 1)
                self._text(str(i + 1), (e.x + 12, e.y - 22), WHITE, self.font_small)
            for o in g.orbiters:
                pygame.draw.line(self.court, TEAL, p, (o.x, o.y), 1)
            if g.crown is not None:
                self._dashed(GOLD, p, (g.crown.x, g.crown.y), 4)

        king = False
        king = g.king > 0
        for e in g.chasers:
            color = (157, 183, 255) if king else (PURPLE if e.fast else RED)
            self._body(e.x, e.y, C.R_ENEMY, color, 1 if e.x < g.px else -1, "scared" if king else "angry")
        for o in g.orbiters:
            color = GREY if o.stun > 0 else (RED if o.chasing else TEAL)
            self._body(o.x, o.y, C.R_ENEMY + 1, color, 1 if o.x < g.px else -1, "angry")
            if not o.chasing and h is not None:
                ang = math.atan2(h.y - o.y, h.x - o.x)
                rect = pygame.Rect(0, 0, (C.R_ENEMY + 5) * 2, (C.R_ENEMY + 5) * 2)
                rect.center = (int(o.x), int(o.y))
                pygame.draw.arc(self.court, WHITE, rect, -ang - .9 + math.pi, -ang + .9 + math.pi, 2)

        blink = g.invuln > 0 and int(g.invuln * 14) % 2 == 0
        if not blink or king:
            if king:
                self._circle_alpha(GOLD, (int(g.px), int(g.py)), int(C.R_PLAYER + 6), 0, 90)
            self._body(g.px, g.py, C.R_PLAYER, GOLD, g.face, "calm")
            if king:
                self._crown(g.px, g.py - C.R_PLAYER - 5, 7)
        if g.charging or g.charge > 0:
            self._arc(ORANGE, p, int(C.R_PLAYER + 5), g.charge, 3)

        self._draw_ball(g.ball)
        self._draw_fx()
        if g.streak > 0:
            box = pygame.Surface((150, 40), pygame.SRCALPHA)
            box.fill((10, 14, 20, 150))
            self.court.blit(box, (18, 18))
            self._text(f"SERIA {g.streak}  x{g.multiplier():.2f}", (28, 24), GOLD, self.font)
            frac = clamp(g.combo_left / (C.HOOP_GAP + C.COMBO_WINDOW), 0, 1)
            pygame.draw.rect(self.court, (90, 90, 90), (28, 48, 130, 4))
            pygame.draw.rect(self.court, GOLD, (28, 48, int(130 * frac), 4))
        if g.terminated or g.truncated:
            shade = pygame.Surface((C.W, C.H), pygame.SRCALPHA)
            shade.fill((10, 14, 20, 160))
            self.court.blit(shade, (0, 0))
            self._text("EJECTED" if g.terminated else "KONIEC CZASU", (C.W / 2, C.H / 2 - 14), WHITE, self.font_big, center=True)
            self._text(f"wynik {g.score}  ·  R = restart", (C.W / 2, C.H / 2 + 16), WHITE, self.font, center=True)
        elif paused:
            self._text("PAUZA", (C.W / 2, C.H / 2), WHITE, self.font_big, center=True)

        self.screen.fill(PANEL)
        self.screen.blit(pygame.transform.smoothscale(self.court.convert_alpha(), (int(C.W * self.s), int(C.H * self.s))), (0, 0))
        self._hud(g, label)
        pygame.display.flip()

    def _draw_ball(self, b):
        """Piłka w locie: cień na parkiecie i piłka wyżej, po łuku."""
        if b is None:
            return
        k = clamp(b.t / b.duration, 0, 1)
        lift = math.sin(math.pi * k) * min(46, 14 + b.duration * 50)
        self._circle_alpha(INK, (int(b.x), int(b.y)), 4, 0, 70)
        bx, by = int(b.x), int(b.y - lift)
        pygame.draw.circle(self.court, ORANGE, (bx, by), 6)
        pygame.draw.circle(self.court, INK, (bx, by), 6, 1)
        pygame.draw.line(self.court, INK, (bx - 6, by), (bx + 6, by), 1)

    def _draw_fx(self):
        for (kind, x, y, data), a in self.fx:
            if kind == "make":
                pts, mult = data
                txt = f"+{pts}" + (f" x{mult:.2f}" if mult > 1 else "")
                self._text(txt, (x, y - 40 - a * 30), GOLD if pts == 3 else WHITE, self.font_big, int(255 * (1 - a)), True)
            elif kind == "miss":
                self._text("AIRBALL", (x, y - 26), (255, 180, 180), self.font, int(255 * (1 - a)), True)
            elif kind == "block":
                self._text("BLOCKED!", (x, y - a * 30), TEAL, self.font_big, int(255 * (1 - a)), True)
            elif kind == "bonk":
                self._text("BONK", (x, y - a * 40), WHITE, self.font, int(255 * (1 - a)), True)
            elif kind == "out":
                self._text("OUT!", (x, y - a * 40), GOLD, self.font, int(255 * (1 - a)), True)
            elif kind == "king":
                self._text("KING OF THE COURT", (x, y - 30 - a * 20), GOLD, self.font_big, int(255 * (1 - a)), True)
            elif kind == "press":
                self._text("PRESSED", (x, y - 22), TEAL, self.font, int(255 * (1 - a)), True)
            elif kind == "expired":
                self._text("SHOT CLOCK!", (x, y - 34), DANGER, self.font, int(255 * (1 - a)), True)
            elif kind == "hit" and a < .5:
                self._circle_alpha(DANGER, (int(x), int(y)), int(16 + a * 50), 3, int(255 * (1 - a / .5)))
            elif kind == "crown" and a < .7:
                self._circle_alpha(GOLD, (int(x), int(y)), int(10 + a * 60), 3, int(255 * (1 - a / .7)))

    def _hud(self, g, label):
        y0 = int(C.H * self.s) + 10
        hearts = "♥" * g.hearts + "♡" * (C.HEARTS - g.hearts)
        parts = [f"{C.RELEASE}  D{g.difficulty}", f"wynik {g.score}", f"serca {hearts}"]
        if g.hoop is not None:
            parts.append(f"zegar {g.hoop.time:.1f}s")
        parts.append(f"ładunek {int(g.charge * 100)}%")
        if g.king > 0:
            parts.append(f"KING {g.king:.1f}s")
        parts.append(f"krok {g.steps}  t {g.ticks / 60:.0f}s")
        x = 14
        for t in parts:
            img = self.font.render(t, True, WHITE)
            self.screen.blit(img, (x, y0))
            x += img.get_width() + 22
        help_txt = "strzałki/WASD ruch · spacja rzut · R restart · 1-3 trudność · O podgląd · TAB autopilot · F tempo · P pauza"
        if label:
            self.screen.blit(self.font.render(label, True, GOLD), (14, y0 + 24))
        self.screen.blit(self.font_small.render(help_txt, True, MUTED), (14, y0 + 48))
