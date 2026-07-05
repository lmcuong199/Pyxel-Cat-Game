"""
The Midnight Cat-Burglar (Pyxel)

Phase 1 - Kitchen Escape: dodge hazards for a few seconds.
  Arrows: move        D: become Doraemon (5 treats) and EAT hazards on touch
  S: shield (3 treats, blocks one hit's worth of hazards for a few seconds)
  If the ALERT bar fills up, it's game over.

Phase 2 - Silent Burglary: a fresh random arrow combo every round.
  Hold SPACE, then press the shown combo in order before time runs out.
  A wrong key resets the combo to the start. Getting caught while the
  owner is "LOOKING" (and you're still holding) ends the game too.

Success in Phase 2 pays out treats, then it's back to Phase 1, harder.
Press R on the Game Over screen to restart.
"""

import math
import random
import pyxel

# ============================== CONSTANTS ==============================
SCREEN_W, SCREEN_H, FPS = 160, 120, 30

# Phase 1
PLAYER_SPEED, PLAYER_R = 1.4, 4
HAZARD_R = 3
HAZARD_SPEED, HAZARD_SPEED_GROWTH, HAZARD_SPEED_CAP = 1.0, 0.22, 4.2
SPAWN_BASE, SPAWN_SHRINK, SPAWN_MIN = 42, 4.5, 7
ALERT_MAX = 100
ALERT_HIT, ALERT_HIT_GROWTH, ALERT_HIT_CAP = 18, 1.5, 40
ALERT_DECAY = 0.04
INVULN_FRAMES = 24
SURVIVE_SEC, SURVIVE_GROWTH, SURVIVE_CAP = 10, 1.0, 22
HOMING_FROM_DIFF, HOMING_CHANCE, HOMING_TURN = 3, 0.4, 0.024

START_TREATS = 3
DORAEMON_COST, DORAEMON_SEC = 5, 6
SHIELD_COST, SHIELD_SEC = 3, 4

# Phase 2
ARROWS = ["UP", "DOWN", "LEFT", "RIGHT"]
GLYPH = {"UP": "^", "DOWN": "v", "LEFT": "<", "RIGHT": ">"}
COMBO_LEN, COMBO_LEN_GROWTH, COMBO_LEN_CAP = 4, 0.5, 10
TIME_LIMIT_SEC, TIME_LIMIT_SHRINK, TIME_LIMIT_MIN = 9.0, 0.3, 4.0
AWARE_MIN, AWARE_MAX, AWARE_SHRINK, AWARE_FLOOR = 50, 110, 4, 18
LOOK_CHANCE, LOOK_CHANCE_GROWTH, LOOK_CHANCE_CAP = 0.18, 0.02, 0.55
SLIP_PENALTY = 24
REWARD_BASE, REWARD_GROWTH, REWARD_CAP, REWARD_SPEED_BONUS = 3, 0.4, 9, 3

SLEEPING, STIRRING, LOOKING = "SLEEPING", "STIRRING", "LOOKING"


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def scale_up(base, growth, diff, cap):
    return min(base + growth * (diff - 1), cap)


def scale_down(base, shrink, diff, floor):
    return max(base - shrink * (diff - 1), floor)


class Player:
    """Also draws the cat / Doraemon transformation."""

    def __init__(self):
        self.x, self.y = SCREEN_W / 2, SCREEN_H / 2
        self.invuln = self.shield_t = self.doraemon_t = 0

    def update(self):
        dx = pyxel.btn(pyxel.KEY_RIGHT) - pyxel.btn(pyxel.KEY_LEFT)
        dy = pyxel.btn(pyxel.KEY_DOWN) - pyxel.btn(pyxel.KEY_UP)
        if dx and dy:
            dx, dy = dx * 0.7071, dy * 0.7071
        self.x = clamp(self.x + dx * PLAYER_SPEED, PLAYER_R, SCREEN_W - PLAYER_R)
        self.y = clamp(self.y + dy * PLAYER_SPEED, PLAYER_R + 10, SCREEN_H - PLAYER_R - 12)
        self.invuln = max(0, self.invuln - 1)
        self.shield_t = max(0, self.shield_t - 1)
        self.doraemon_t = max(0, self.doraemon_t - 1)

    def draw(self):
        cx, cy = int(self.x), int(self.y)
        if self.shield_t > 0:
            r = 8 + pyxel.frame_count % 6
            pyxel.circb(cx, cy, r, 12)
            pyxel.circb(cx, cy, r - 1, 12)
        if self.doraemon_t > 0:
            self._draw_doraemon(cx, cy)
        else:
            self._draw_cat(cx, cy)

    def _draw_cat(self, cx, cy):
        blink = self.invuln > 0 and (pyxel.frame_count // 3) % 2 == 0
        col = 8 if blink else 9
        sway = 1 if (pyxel.frame_count // 8) % 2 == 0 else -1
        pyxel.line(cx + 4, cy + 2, cx + 8, cy + sway, col)
        pyxel.line(cx + 8, cy + sway, cx + 9, cy - 3 + sway, col)
        pyxel.tri(cx - 5, cy - 2, cx - 3, cy - 8, cx - 1, cy - 2, col)
        pyxel.tri(cx + 5, cy - 2, cx + 3, cy - 8, cx + 1, cy - 2, col)
        pyxel.tri(cx - 4, cy - 3, cx - 3, cy - 6, cx - 2, cy - 3, 14)
        pyxel.tri(cx + 4, cy - 3, cx + 3, cy - 6, cx + 2, cy - 3, 14)
        pyxel.circ(cx, cy, PLAYER_R + 1, col)
        pyxel.pset(cx - 4, cy + 1, 14)
        pyxel.pset(cx + 4, cy + 1, 14)
        pyxel.circ(cx - 2, cy - 1, 1, 7)
        pyxel.circ(cx + 2, cy - 1, 1, 7)
        pyxel.pset(cx - 2, cy - 1, 0)
        pyxel.pset(cx + 2, cy - 1, 0)
        pyxel.pset(cx - 2, cy - 2, 7)
        pyxel.pset(cx + 2, cy - 2, 7)
        pyxel.pset(cx, cy + 1, 8)
        for s in (-1, 1):
            pyxel.line(cx + 6 * s, cy, cx + 9 * s, cy - 1, 7)
            pyxel.line(cx + 6 * s, cy + 1, cx + 9 * s, cy + 1, 7)

    def _draw_doraemon(self, cx, cy):
        pyxel.circ(cx, cy, PLAYER_R + 2, 12)
        pyxel.circ(cx, cy + 2, PLAYER_R - 1, 7)
        pyxel.rect(cx - 5, cy + 1, 10, 2, 8)
        pyxel.circ(cx, cy + 2, 1, 10)
        pyxel.circ(cx - 2, cy - 3, 2, 7)
        pyxel.circ(cx + 1, cy - 3, 2, 7)
        pyxel.pset(cx - 2, cy - 3, 0)
        pyxel.pset(cx + 1, cy - 3, 0)
        pyxel.circ(cx, cy - 1, 1, 8)
        pyxel.pset(cx - 1, cy - 2, 7)
        for s in (-1, 1):
            pyxel.line(cx + 6 * s, cy - 1, cx + 9 * s, cy - 2, 7)
            pyxel.line(cx + 6 * s, cy, cx + 9 * s, cy, 7)
        if (pyxel.frame_count // 4) % 2 == 0:
            pyxel.pset(cx - 8, cy - 6, 10)
            pyxel.pset(cx + 8, cy - 6, 10)


if __name__ == "__main__":
    Game()
