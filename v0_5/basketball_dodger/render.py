"""Rysowanie gry w pygame. Symulacja (game.py) nie zależy od tego pliku.

Rysujemy od razu w docelowej rozdzielczości (współrzędne gry × skala) i wygładzonymi
kształtami z pygame.gfxdraw, dlatego obraz jest ostry przy każdym --scale.
"""
import math
import os

import pygame
from pygame import gfxdraw

from . import config as C
from .game import clamp, dist

FONT_DIR = os.path.join(os.path.dirname(__file__), "assets", "fonts")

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
SCARED = (157, 183, 255)
PANEL = (14, 20, 28)
PANEL_2 = (29, 42, 57)
MUTED = (146, 161, 181)


class Renderer:
    def __init__(self, scale=1.5, hud_height=96):
        self.k = scale
        self.cw, self.ch = int(C.W * scale), int(C.H * scale)
        self.hud_h = hud_height
        self.size = (self.cw, self.ch + hud_height)
        self.screen = pygame.display.set_mode(self.size)
        self.fx = []
        self.f_title = self._font("BarlowCondensed-ExtraBold.ttf", 30)
        self.f_big = self._font("BarlowCondensed-ExtraBold.ttf", 22)
        self.f_mid = self._font("BarlowCondensed-ExtraBold.ttf", 16)
        self.f_body = self._font("Barlow-SemiBold.ttf", 14, scaled=False)
        self.f_small = self._font("Barlow-SemiBold.ttf", 12, scaled=False)
        self.floor = self._make_floor()

    # ----------------------------------------------------------------- zasoby

    def _font(self, name, size, scaled=True):
        px = int(size * (self.k if scaled else 1.0))
        path = os.path.join(FONT_DIR, name)
        if os.path.exists(path):
            return pygame.font.Font(path, px)
        return pygame.font.SysFont("dejavusans,arial", px, bold=True)

    def _p(self, x, y):
        return int(round(x * self.k)), int(round(y * self.k))

    def _r(self, r):
        return max(1, int(round(r * self.k)))

    def _make_floor(self):
        f = pygame.Surface((self.cw, self.ch))
        f.fill(FLOOR)
        plank = 32
        for i, x in enumerate(range(0, C.W, plank)):
            shade = (176, 117, 64) if i % 2 else (190, 130, 74)
            x0, x1 = self._p(x, 0)[0], self._p(x + plank, 0)[0]
            pygame.draw.rect(f, shade, (x0, 0, x1 - x0, self.ch))
            pygame.draw.line(f, (150, 100, 55), (x0, 0), (x0, self.ch))
        lw = self._r(2.2)
        m = self._r(10)
        pygame.draw.rect(f, LINE, (m, m, self.cw - 2 * m, self.ch - 2 * m), lw)
        pygame.draw.line(f, LINE, (self.cw // 2, m), (self.cw // 2, self.ch - m), lw)
        self._ring(f, LINE, C.W / 2, C.H / 2, 48, 2.2)
        return f

    # ------------------------------------------------------------- prymitywy

    def _disc(self, surf, color, x, y, r, alpha=255):
        cx, cy = self._p(x, y)
        rr = self._r(r)
        col = (*color[:3], alpha)
        gfxdraw.filled_circle(surf, cx, cy, rr, col)
        gfxdraw.aacircle(surf, cx, cy, rr, col)

    def _ring(self, surf, color, x, y, r, width=1.0, alpha=255):
        cx, cy = self._p(x, y)
        r0 = self._r(r)
        col = (*color[:3], alpha)
        for i in range(max(1, int(round(width * self.k)))):
            gfxdraw.aacircle(surf, cx, cy, r0 - i, col)

    def _dashed_ring(self, surf, color, x, y, r, dash_deg=10, alpha=255, width=1.0):
        col = (*color[:3], alpha)
        for a0 in range(0, 360, dash_deg * 2):
            pts = [self._p(x + math.cos(math.radians(a)) * r, y + math.sin(math.radians(a)) * r)
                   for a in range(a0, a0 + dash_deg + 1, 2)]
            self._polyline(surf, col, pts, width)

    def _thick(self, surf, color, a, b, width):
        """Wygładzona gruba linia jako czworokąt (a, b w pikselach ekranu)."""
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy) or 1.0
        w = width * self.k / 2
        ox, oy = -dy / n * w, dx / n * w
        pts = [(a[0] + ox, a[1] + oy), (b[0] + ox, b[1] + oy), (b[0] - ox, b[1] - oy), (a[0] - ox, a[1] - oy)]
        gfxdraw.filled_polygon(surf, pts, color)
        gfxdraw.aapolygon(surf, pts, color)

    def _polyline(self, surf, color, pts, width=1.0):
        for a, b in zip(pts, pts[1:]):
            self._thick(surf, color, a, b, width)

    def _line(self, surf, color, a, b, width=1.0, dash=0):
        """Linia we współrzędnych gry; dash > 0 rysuje ją przerywaną."""
        pa, pb = self._p(*a), self._p(*b)
        if not dash:
            self._polyline(surf, color, [pa, pb], width)
            return
        d = dist(a[0], a[1], b[0], b[1])
        n = max(1, int(d / dash))
        for i in range(0, n, 2):
            t0, t1 = i / n, min(1.0, (i + 1) / n)
            p0 = self._p(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0)
            p1 = self._p(a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
            self._polyline(surf, color, [p0, p1], width)

    def _arc_band(self, surf, color, x, y, r, width, frac):
        """Pierścień-licznik od godziny 12 zgodnie ze wskazówkami zegara."""
        if frac <= 0:
            return
        steps = max(3, int(48 * frac))
        outer, inner = [], []
        for i in range(steps + 1):
            a = -math.pi / 2 + 2 * math.pi * frac * i / steps
            outer.append(self._p(x + math.cos(a) * (r + width / 2), y + math.sin(a) * (r + width / 2)))
            inner.append(self._p(x + math.cos(a) * (r - width / 2), y + math.sin(a) * (r - width / 2)))
        pts = outer + inner[::-1]
        gfxdraw.filled_polygon(surf, pts, color)
        gfxdraw.aapolygon(surf, pts, color)

    def _text(self, surf, text, x, y, font, color=WHITE, alpha=255, center=False):
        img = font.render(text, True, color)
        if alpha < 255:
            img.set_alpha(max(0, int(alpha)))
        pos = self._p(x, y)
        rect = img.get_rect(center=pos) if center else img.get_rect(topleft=pos)
        surf.blit(img, rect)

    # --------------------------------------------------------------- postacie

    def _face(self, x, y, look, mood):
        """mood: "angry" (mooki zawsze), "scared" (tylko gdy uciekają w trybie KING), "calm" (gracz)."""
        s = self.screen
        scared = mood == "scared"
        for side in (-1, 1):
            self._disc(s, WHITE, x + side * 4.2, y - 1.5, 3.9 if scared else 3.1)
            self._disc(s, INK, x + side * 4.2 + (0 if scared else look * 1.2), y - 1.2, 1.0 if scared else 1.6)
        if mood == "angry":
            for side in (-1, 1):
                # brwi w „V”: zewnętrzny koniec wysoko, wewnętrzny nisko
                self._thick(s, INK, self._p(x + side * 8, y - 8.5), self._p(x + side * 1.2, y - 4.2), 2.2)
            pts = [self._p(x + t, y + 7 - 3.5 * (1 - (t / 4.5) ** 2)) for t in (-4.5, -3, -1.5, 0, 1.5, 3, 4.5)]
            self._polyline(s, INK, pts, 1.6)
        elif scared:
            for side in (-1, 1):
                self._thick(s, INK, self._p(x + side * 1.5, y - 8.5), self._p(x + side * 7, y - 6.5), 1.4)
            pts = [self._p(x - 4.5 + i * 1.5, y + 6 - (i % 2) * 1.4) for i in range(7)]
            self._polyline(s, INK, pts, 1.2)
        else:
            pts = [self._p(x + math.cos(a) * 3.2, y + 2.5 + math.sin(a) * 3.2)
                   for a in [math.pi * (0.15 + 0.1 * i) for i in range(8)]]
            self._polyline(s, INK, pts, 1.4)

    def _body(self, x, y, r, color, look, mood):
        self._disc(self.screen, INK, x, y, r + 1.2)
        self._disc(self.screen, color, x, y, r - 0.6)
        self._face(x, y, look, mood)

    def _hoop(self, x, y, alpha=255):
        s = self.screen
        bx, by = self._p(x - 16, y - 30)
        gfxdraw.box(s, pygame.Rect(bx, by, self._r(32), self._r(5)), (244, 244, 244, alpha))
        cx, cy = self._p(x, y - 8)
        for i in range(max(1, int(3 * self.k))):
            gfxdraw.aaellipse(s, cx, cy, self._r(14) - i // 2, self._r(5) - i // 2, (*ORANGE, alpha))
        for k in range(-2, 3):
            self._thick(s, (255, 255, 255, int(alpha * 0.7)), self._p(x + k * 6, y - 6), self._p(x + k * 3.5, y + 6), 0.8)

    def _crown(self, x, y, sz):
        pts = [self._p(x + dx * sz, y + dy * sz) for dx, dy in
               [(-1, .6), (-1, -.2), (-.5, .2), (0, -.7), (.5, .2), (1, -.2), (1, .6)]]
        gfxdraw.filled_polygon(self.screen, pts, GOLD)
        gfxdraw.aapolygon(self.screen, pts, INK)

    def _heart(self, x, y, size, color):
        """Serce w HUD (x, y w pikselach ekranu)."""
        r = size * 0.28
        for dx in (-r, r):
            gfxdraw.filled_circle(self.screen, int(x + dx), int(y), int(r) + 1, color)
            gfxdraw.aacircle(self.screen, int(x + dx), int(y), int(r) + 1, color)
        pts = [(x - 2 * r - 1, y + r * .25), (x + 2 * r + 1, y + r * .25), (x, y + size * 0.62)]
        gfxdraw.filled_polygon(self.screen, pts, color)
        gfxdraw.aapolygon(self.screen, pts, color)

    # ---------------------------------------------------------------- klatka

    def draw(self, g, dt, overlay=True, label="", paused=False):
        for ev in g.events:
            self.fx.append([ev, 0.0])
        g.events.clear()
        self.fx = [[e, a + dt] for e, a in self.fx if a + dt < 0.9]

        s = self.screen
        s.fill(PANEL)
        s.set_clip(pygame.Rect(0, 0, self.cw, self.ch))   # nic z boiska nie wchodzi na HUD
        s.blit(self.floor, (0, 0))
        u = s   # strefy i linie podglądu rysujemy na parkiecie, przed postaciami
        h = g.hoop
        p = (g.px, g.py)
        king = g.king > 0

        nx, ny = g.next_hoop
        if h is not None:
            self._line(u, (255, 255, 255, 140), (h.x, h.y), (nx, ny), 1.5, dash=5)
        self._dashed_ring(u, WHITE, nx, ny, 22, 8, 130, 1.5)
        if h is not None:
            d = g.hoop_dist()
            if g.charging or g.charge > 0:
                reach = g.reach()
                self._disc(u, GOLD, h.x, h.y, reach, 40)
                self._dashed_ring(u, GOLD, h.x, h.y, reach, 6, 255 if d <= reach else 150, 2)
            inside = d <= C.SHOT_RANGE
            self._disc(u, GREEN if inside else WHITE, h.x, h.y, C.SHOT_RANGE, 55 if inside else 18)
            self._dashed_ring(u, GREEN if inside else WHITE, h.x, h.y, C.SHOT_RANGE, 5, 230 if inside else 110, 1.5)
            if g.orbiters:
                self._ring(u, TEAL, h.x, h.y, C.ORB_RING, 1, 70)
            if g.charging:
                self._line(u, (*(DANGER if g.line_blocked() else GREEN), 255), p, (h.x, h.y), 2, dash=5)
        if g.crown is not None:
            self._arc_band(u, GOLD, g.crown.x, g.crown.y, 20, 3, g.crown.time / C.CROWN_LIFE)
        if overlay:
            if h is not None:
                self._line(u, (*GOLD, 230), p, (h.x, h.y), 1.4, dash=5)
            for e in g.nearest_chasers(3):
                self._line(u, (235, 235, 235, 200), p, (e.x, e.y), 1.2)
            for o in g.orbiters:
                self._line(u, (*TEAL, 220), p, (o.x, o.y), 1.2)
            if g.crown is not None:
                self._line(u, (255, 236, 120, 230), p, (g.crown.x, g.crown.y), 1.4, dash=5)
            self._line(u, (255, 255, 255, 110), p, (nx, ny), 1.4, dash=5)
        self._hoop(nx, ny, 95)
        self._text(s, "NEXT", nx, ny + 31, self.f_mid, WHITE, 190, center=True)

        if h is not None:
            frac = clamp(h.time / h.time_max, 0, 1)
            self._arc_band(s, GREEN if frac > .35 else DANGER, h.x, h.y, 22, 4, frac)
            self._hoop(h.x, h.y)
        else:
            box = pygame.Rect(0, 0, self._r(150), self._r(30))
            box.center = self._p(C.W / 2, 29)
            gfxdraw.box(s, box, (10, 14, 20, 150))
            self._text(s, f"PRZERWA {g.gap_left:.1f} s", C.W / 2, 29, self.f_big, DANGER, center=True)
        if g.crown is not None:
            self._crown(g.crown.x, g.crown.y, 12 * (1 + 0.12 * math.sin(g.ticks * C.DT * 7)))

        for i, e in enumerate(g.nearest_chasers(len(g.chasers))):
            color = SCARED if king else (PURPLE if e.fast else RED)
            self._body(e.x, e.y, C.R_ENEMY, color, 1 if e.x < g.px else -1, "scared" if king else "angry")
            if overlay and i < 3:
                self._text(s, str(i + 1), e.x + 11, e.y - 22, self.f_mid, WHITE)
        for o in g.orbiters:
            fleeing = o.chasing and king
            color = GREY if o.stun > 0 else (SCARED if fleeing else RED if o.chasing else TEAL)
            self._body(o.x, o.y, C.R_ENEMY + 1, color, 1 if o.x < g.px else -1, "scared" if fleeing else "angry")
            if not o.chasing and h is not None:
                ang = math.atan2(o.y - h.y, o.x - h.x)
                pts = [self._p(o.x + math.cos(ang + a) * (C.R_ENEMY + 5), o.y + math.sin(ang + a) * (C.R_ENEMY + 5))
                       for a in [-.9 + .3 * j for j in range(7)]]
                self._polyline(s, WHITE, pts, 1.8)

        player = GOLD
        if g.slowed > 0:
            player = (232, 193, 90)   # spowolniony przez obrońcę
        blink = g.invuln > 0 and not king and int(g.invuln * 14) % 2 == 0
        if not blink:
            if king:
                self._disc(s, GOLD, g.px, g.py, C.R_PLAYER + 6, 90)
            self._body(g.px, g.py, C.R_PLAYER, player, g.face, "calm")
            if king:
                self._crown(g.px, g.py - C.R_PLAYER - 5, 7)
        if g.charging or g.charge > 0:
            self._arc_band(s, ORANGE, g.px, g.py, C.R_PLAYER + 5, 3, g.charge)

        self._draw_ball(g.ball)
        self._draw_fx()
        if g.streak > 0:
            gfxdraw.box(s, pygame.Rect(*self._p(18, 18), self._r(156), self._r(42)), (10, 14, 20, 150))
            self._text(s, f"SERIA {g.streak}  ×{g.multiplier():.2f}", 28, 22, self.f_big, GOLD)
            frac = clamp(g.combo_left / (C.HOOP_GAP + C.COMBO_WINDOW), 0, 1)
            gfxdraw.box(s, pygame.Rect(*self._p(28, 50), self._r(136), self._r(4)), (255, 255, 255, 50))
            gfxdraw.box(s, pygame.Rect(*self._p(28, 50), max(1, self._r(136 * frac)), self._r(4)), GOLD)
        if g.terminated or g.truncated:
            gfxdraw.box(s, pygame.Rect(0, 0, self.cw, self.ch), (10, 14, 20, 160))
            self._text(s, "EJECTED" if g.terminated else "KONIEC CZASU", C.W / 2, C.H / 2 - 12, self.f_title, WHITE, center=True)
            self._text(s, f"wynik {g.score}   ·   R = restart", C.W / 2, C.H / 2 + 18, self.f_mid, WHITE, center=True)
        elif paused:
            self._text(s, "PAUZA", C.W / 2, C.H / 2, self.f_title, WHITE, center=True)
        s.set_clip(None)
        self._hud(g, label)
        pygame.display.flip()

    def _draw_ball(self, b):
        """Piłka w locie: cień na parkiecie i piłka po łuku nad nim."""
        if b is None:
            return
        k = clamp(b.t / b.duration, 0, 1)
        lift = math.sin(math.pi * k) * min(46, 14 + b.duration * 50)
        cx, cy = self._p(b.x, b.y)
        gfxdraw.filled_ellipse(self.screen, cx, cy, self._r(5), self._r(2.5), (22, 17, 12, 80))
        self._disc(self.screen, INK, b.x, b.y - lift, 6.4)
        self._disc(self.screen, ORANGE, b.x, b.y - lift, 5.4)
        self._line(self.screen, INK, (b.x - 5.4, b.y - lift), (b.x + 5.4, b.y - lift), 1.0)

    def _draw_fx(self):
        s = self.screen
        for (kind, x, y, data), a in self.fx:
            fade = 255 * (1 - a / 0.9)
            if kind == "make":
                pts, mult = data
                txt = f"+{pts}" + (f" ×{mult:.2f}" if mult > 1 else "")
                self._text(s, txt, x, y - 40 - a * 30, self.f_big, GOLD if pts == 3 else WHITE, fade, True)
            elif kind == "swish":
                self._text(s, "SWISH!", x, y - 66 - a * 30, self.f_big, GREEN, fade, True)
            elif kind == "rim":
                self._text(s, "RIM", x, y - 16, self.f_mid, ORANGE, fade, True)
            elif kind == "miss":
                self._text(s, "AIRBALL", x, y - 16, self.f_mid, (255, 180, 180), fade, True)
            elif kind == "block":
                self._text(s, "BLOCKED!", x, y - a * 30, self.f_big, TEAL, fade, True)
            elif kind == "bonk":
                self._text(s, "BONK", x, y - a * 40, self.f_mid, WHITE, fade, True)
            elif kind == "out":
                self._text(s, "OUT!", x, y - a * 40, self.f_mid, GOLD, fade, True)
            elif kind == "king":
                self._text(s, "KING OF THE COURT", x, y - 30 - a * 20, self.f_title, GOLD, fade, True)
            elif kind == "press":
                self._text(s, "PRESSED", x, y - 22, self.f_mid, TEAL, fade, True)
            elif kind == "expired":
                self._text(s, "SHOT CLOCK!", x, y - 34, self.f_mid, DANGER, fade, True)
            elif kind == "hit" and a < .5:
                self._ring(s, DANGER, x, y, 16 + a * 50, 3, int(255 * (1 - a / .5)))
            elif kind == "wave" and a < .6:
                # pierścień fali rośnie do promienia R ze zdarzenia (R zależy od liczby mooków)
                k = min(1.0, a / .25)
                self._ring(s, GOLD, x, y, data * (0.3 + 0.7 * k), 4, int(255 * (1 - a / .6)))
            elif kind == "crown" and a < .7:
                self._ring(s, GOLD, x, y, 10 + a * 60, 3, int(255 * (1 - a / .7)))

    # -------------------------------------------------------------------- HUD

    def _chip(self, x, y, label, value, color=WHITE, bar=None, bar_color=GREEN):
        """Etykieta nad wartością, opcjonalnie pasek postępu; zwraca x następnego elementu."""
        s = self.screen
        lab = self.f_small.render(label.upper(), True, MUTED)
        val = self.f_body.render(value, True, color)
        w = max(lab.get_width(), val.get_width(), 70 if bar is not None else 0)
        s.blit(lab, (x, y))
        s.blit(val, (x, y + 15))
        if bar is not None:
            pygame.draw.rect(s, PANEL_2, (x, y + 36, w, 4), border_radius=2)
            pygame.draw.rect(s, bar_color, (x, y + 36, int(w * clamp(bar, 0, 1)), 4), border_radius=2)
        return x + w + 26

    def _hud(self, g, label):
        s = self.screen
        y0 = self.ch + 10
        x = 16
        tag = self.f_body.render(f"{C.RELEASE}  ·  D{g.difficulty}", True, ORANGE)
        s.blit(tag, (x, y0 + 15))
        x += tag.get_width() + 26
        x = self._chip(x, y0, "wynik", str(g.score), GOLD)
        hx = x
        s.blit(self.f_small.render("SERCA", True, MUTED), (hx, y0))
        for i in range(C.HEARTS):
            self._heart(hx + 8 + i * 20, y0 + 22, 16, DANGER if i < g.hearts else PANEL_2)
        x = hx + C.HEARTS * 20 + 26
        if g.hoop is not None:
            frac = g.hoop.time / g.hoop.time_max
            x = self._chip(x, y0, "zegar obręczy", f"{g.hoop.time:.1f} s", WHITE, frac, GREEN if frac > .35 else DANGER)
        else:
            x = self._chip(x, y0, "zegar obręczy", "przerwa", DANGER, 0)
        x = self._chip(x, y0, "ładunek", f"{int(g.charge * 100)}% · {int(g.reach())} px", WHITE, g.charge, ORANGE)
        if g.king > 0:
            x = self._chip(x, y0, "king", f"{g.king:.1f} s", GOLD, g.king / C.KING_TIME, GOLD)
        x = self._chip(x, y0, "czas", f"{g.ticks * C.DT:.0f} s · krok {g.steps}")
        if label:
            s.blit(self.f_body.render(label, True, GOLD), (16, y0 + 48))
        help_txt = "strzałki/WASD ruch · spacja rzut · R restart · 1–3 trudność · O podgląd · TAB autopilot · F tempo · P pauza"
        s.blit(self.f_small.render(help_txt, True, MUTED), (16, y0 + 68))
