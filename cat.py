"""
The Midnight Cat-Burglar
Student: Le Manh Cuong  |  ID: 72575923
Faculty of Environment and Information Studies, 1st year

---- TUNABLE BALANCE VARIABLES (tweak here during testing) ----
"""

# === PHASE 1 TUNING ===
CAT_SPEED           = 1.5     # pixels per frame, normal movement
SLIDE_SPEED         = 2.5     # pixels per frame while sliding on water
SLIDE_DURATION      = 90      # frames the slide effect lasts
HAZARD_COUNTDOWN    = 120     # frames before a hazard triggers
HAZARD_ALERT_INC    = 25      # alert % added when a hazard fires
MAX_ALERT           = 100     # alert level that ends the game

# === PHASE 2 TUNING ===
TREATS_PER_FRAME    = 0.4     # treats earned per frame while lid is open
ASLEEP_MIN          = 90      # min frames the human stays Asleep
ASLEEP_MAX          = 180     # max frames the human stays Asleep
STIRRING_MIN        = 60      # min frames the human stays Stirring
STIRRING_MAX        = 120     # max frames the human stays Stirring
LOOKING_DURATION    = 90      # frames the human stays Looking
INNOCENT_DURATION   = 60      # frames of innocent paw-lick animation

# ---------------------------------------------------------------

import pyxel
import random
import math

# Screen
W, H = 256, 192

# Game states
STATE_PHASE1   = "phase1"
STATE_PHASE2   = "phase2"
STATE_GAMEOVER = "gameover"

# Human awareness states (Phase 2)
HUMAN_ASLEEP   = 0
HUMAN_STIRRING = 1
HUMAN_LOOKING  = 2

# Colour palette indices (Pyxel default palette)
BLACK  = 0
DARK   = 1
PURPLE = 2
GREEN  = 3
BROWN  = 4
NAVY   = 5
GREY   = 6
WHITE  = 7
RED    = 8
ORANGE = 9
YELLOW = 10
LIME   = 11
CYAN   = 12
BLUE   = 13
PINK   = 14
PEACH  = 15

# ---------- tiny sprite helpers (pixel-art drawn in code) -------

def draw_cat(x, y, direction=1, slide=False, innocent=False):
    """Draw a simple 16x12 pixel cat."""
    px = int(x)
    py = int(y)
    body_col  = GREY
    eye_col   = YELLOW
    nose_col  = PINK
    tail_col  = GREY

    # body
    pyxel.rect(px, py+3, 12, 9, body_col)
    # head
    pyxel.rect(px+2, py, 8, 7, body_col)
    # ears
    pyxel.pset(px+2, py-1, body_col)
    pyxel.pset(px+3, py-2, body_col)
    pyxel.pset(px+7, py-1, body_col)
    pyxel.pset(px+8, py-2, body_col)

    # eyes (blink if innocent)
    if innocent:
        pyxel.line(px+4, py+2, px+5, py+2, eye_col)
        pyxel.line(px+7, py+2, px+8, py+2, eye_col)
    else:
        pyxel.pset(px+4, py+2, eye_col)
        pyxel.pset(px+7, py+2, eye_col)

    # nose
    pyxel.pset(px+6, py+4, nose_col)

    # tail
    if slide:
        # tail puffed up
        pyxel.line(px+12, py+4, px+15, py+1, tail_col)
        pyxel.pset(px+15, py+0, WHITE)
    else:
        pyxel.line(px+12, py+6, px+15, py+3, tail_col)

    # legs
    leg_y = py + 12
    if innocent:
        # one paw raised
        pyxel.pset(px+2, leg_y, body_col)
        pyxel.pset(px+5, leg_y, body_col)
        pyxel.pset(px+8, leg_y - 2, body_col)
    else:
        pyxel.pset(px+2, leg_y, body_col)
        pyxel.pset(px+5, leg_y, body_col)
        pyxel.pset(px+8, leg_y, body_col)

    # direction arrow hint
    if direction < 0:
        pyxel.pset(px+2, py+2, CYAN)
    else:
        pyxel.pset(px+9, py+2, CYAN)


def draw_wine_glass(x, y, warning_frac=0.0):
    """Draw a small wine glass hazard. warning_frac 0..1 flashes red."""
    col = RED if (warning_frac > 0 and (pyxel.frame_count // 8) % 2 == 0) else PEACH
    pyxel.rect(x+3, y, 4, 5, col)     # bowl
    pyxel.line(x+4, y+5, x+5, y+8, col)   # stem
    pyxel.rect(x+2, y+9, 6, 2, col)   # base


def draw_plate(x, y, warning_frac=0.0):
    """Draw a wobbly plate hazard."""
    col = RED if (warning_frac > 0 and (pyxel.frame_count // 8) % 2 == 0) else WHITE

    # Fake ellipse using overlapping circles
    pyxel.circ(x + 3, y + 4, 2, col)
    pyxel.circ(x + 5, y + 4, 2, col)
    pyxel.circ(x + 7, y + 4, 2, col)

    pyxel.rect(x + 2, y + 2, 6, 4, col)


def draw_puddle(x, y):
    pyxel.circ(x + 3, y + 5, 2, CYAN)
    pyxel.circ(x + 6, y + 5, 3, CYAN)
    pyxel.circ(x + 9, y + 5, 2, CYAN)


def draw_counter():
    """Draw kitchen counter background for Phase 1."""
    # wall / background
    pyxel.cls(NAVY)
    # moon outside window
    pyxel.circ(200, 30, 18, YELLOW)
    pyxel.circ(205, 26, 14, NAVY)   # crescent effect
    # window frame
    pyxel.rectb(170, 10, 70, 70, GREY)
    pyxel.line(205, 10, 205, 80, GREY)
    pyxel.line(170, 45, 240, 45, GREY)
    # counter surface
    pyxel.rect(0, H - 50, W, 50, BROWN)
    pyxel.rect(0, H - 50, W, 4, PEACH)    # counter edge highlight
    # cabinet below
    pyxel.rect(0, H - 20, W, 20, DARK)
    for i in range(0, W, 40):
        pyxel.rectb(i+4, H-18, 32, 14, GREY)


def draw_jar(lid_offset, progress):
    """Draw treat jar for Phase 2."""
    pyxel.cls(DARK)
    # background bedroom hints
    pyxel.rect(0, 0, W, H//2, NAVY)
    # stars
    for sx, sy in [(20,10),(60,25),(130,8),(180,20),(220,15)]:
        pyxel.pset(sx, sy, WHITE)
    # human silhouette in background
    human_x = 160
    # body
    pyxel.rect(human_x, 80, 40, 60, BROWN)
    # head
    pyxel.circ(human_x+20, 72, 14, PEACH)
    # hair
    pyxel.rect(human_x+6, 58, 28, 10, DARK)

    # jar body
    jx, jy = 70, 70
    jw, jh = 60, 80
    # glass (semi-transparent look with layering)
    pyxel.rect(jx, jy, jw, jh, CYAN)
    pyxel.rect(jx+4, jy+4, jw-8, jh-8, BLUE)  # darker glass interior
    # treats inside
    treat_height = int((jh - 20) * min(progress / 200, 1.0))
    pyxel.rect(jx+5, jy + jh - 10 - treat_height, jw-10, treat_height, ORANGE)
    # scattered treat dots
    for i in range(min(int(progress//5), 20)):
        tx = jx + 6 + (i * 17) % (jw - 12)
        ty = jy + jh - 12 - (i * 7) % (treat_height + 1)
        pyxel.pset(tx, ty, YELLOW)
    # jar rim
    pyxel.rect(jx - 4, jy - 4, jw + 8, 8, GREY)
    # jar label
    pyxel.rect(jx+8, jy+25, jw-16, 20, WHITE)
    pyxel.text(jx+12, jy+29, "TREATS", DARK)

    # lid (moves up with spacebar)
    lid_y = jy - 16 - lid_offset
    pyxel.rect(jx - 6, lid_y, jw + 12, 16, GREY)
    pyxel.rect(jx - 2, lid_y - 4, jw + 4, 6, GREY)    # lid knob
    pyxel.line(jx - 6, lid_y, jx + jw + 6, lid_y, WHITE)  # lid highlight


def draw_human_status(state, timer, state_dur):
    """Draw human awareness indicator."""
    labels = ["Asleep", "Stirring!", "LOOKING!!"]
    colors  = [GREEN,   YELLOW,     RED]
    label   = labels[state]
    col     = colors[state]

    pyxel.rect(0, 0, 80, 14, BLACK)
    pyxel.text(4, 3, f"Human: {label}", col)
    # timer bar
    frac = timer / max(state_dur, 1)
    pyxel.rect(4, 10, 72, 3, DARK)
    pyxel.rect(4, 10, int(72 * frac), 3, col)


def draw_alert_bar(alert):
    """Draw alertness bar for Phase 1."""
    pyxel.text(4, 4, "ALERT:", RED)
    pyxel.rect(40, 4, 80, 7, DARK)
    fill_col = RED if alert > 66 else ORANGE if alert > 33 else GREEN
    pyxel.rect(40, 4, int(80 * alert / MAX_ALERT), 7, fill_col)
    pyxel.rectb(40, 4, 80, 7, WHITE)


def draw_score(treats):
    pyxel.text(W - 80, 4, f"Treats: {int(treats)}", YELLOW)


# ---------- Hazard class ----------------------------------------

class Hazard:
    def __init__(self, x, y, kind):
        self.x = x
        self.y = y
        self.kind = kind       # "glass" or "plate"
        self.countdown = HAZARD_COUNTDOWN
        self.active    = False  # True = cat is near
        self.triggered = False
        self.dead      = False

    def update(self, cat_x, cat_y, counter_y):
        if self.dead:
            return 0
        dist = abs(cat_x + 8 - (self.x + 5))
        self.active = dist < 18
        if self.active:
            self.countdown -= 1
            if self.countdown <= 0:
                self.triggered = True
                self.dead = True
                return HAZARD_ALERT_INC
        else:
            # slowly recover
            self.countdown = min(HAZARD_COUNTDOWN, self.countdown + 1)
        return 0

    def draw(self, counter_y):
        if self.dead:
            return
        frac = 1.0 - self.countdown / HAZARD_COUNTDOWN
        if self.kind == "glass":
            draw_wine_glass(self.x, self.y, frac)
        else:
            draw_plate(self.x, self.y, frac)
        # countdown pip
        if self.active and self.countdown < HAZARD_COUNTDOWN:
            pips = int(5 * (1 - self.countdown / HAZARD_COUNTDOWN))
            for p in range(5):
                col = RED if p < pips else DARK
                pyxel.pset(self.x + 2 + p*2, self.y - 4, col)


# ---------- Main game class -------------------------------------

class Game:
    def __init__(self):
        pyxel.init(W, H, title="The Midnight Cat-Burglar", fps=60)
        self.reset()
        pyxel.run(self.update, self.draw)

    def reset(self):
        self.state       = STATE_PHASE1
        self.alert       = 0.0
        self.treats      = 0.0
        self.survive_time = 0
        self.hazards_avoided = 0

        # Phase 1
        self.cat_x      = 10.0
        self.cat_y      = H - 50 - 14   # standing on counter
        self.cat_dir    = 1
        self.slide_timer = 0
        self.slide_vel   = 0.0

        # Build counter layout
        counter_y = H - 50
        # puddles
        self.puddles = [
            {"x": 60,  "y": counter_y - 8},
            {"x": 130, "y": counter_y - 8},
            {"x": 195, "y": counter_y - 8},
        ]
        # hazards placed between cat start and goal
        self.hazards = [
            Hazard(90,  counter_y - 14, "glass"),
            Hazard(150, counter_y - 12, "plate"),
            Hazard(110, counter_y - 14, "glass"),
            Hazard(170, counter_y - 12, "plate"),
        ]
        # goal marker
        self.goal_x = W - 20

        # Phase 2
        self.lid_offset      = 0.0
        self.lid_max         = 30
        self.progress        = 0.0
        self.human_state     = HUMAN_ASLEEP
        self.human_timer     = 0
        self.human_state_dur = random.randint(ASLEEP_MIN, ASLEEP_MAX)
        self.innocent_timer  = 0
        self.is_innocent     = False

        # Game over stats
        self.go_treats   = 0
        self.go_survived = 0
        self.go_avoided  = 0
        self.go_reason   = ""

    # ---- UPDATE ------------------------------------------------

    def update(self):
        if pyxel.btnp(pyxel.KEY_R):
            self.reset()
            return

        if self.state == STATE_PHASE1:
            self._update_phase1()
        elif self.state == STATE_PHASE2:
            self._update_phase2()

        self.survive_time += 1

    def _update_phase1(self):
        self.alert = max(0.0, self.alert)

        # movement
        moving = False
        if self.slide_timer > 0:
            self.cat_x += self.slide_vel
            self.slide_timer -= 1
        else:
            if pyxel.btn(pyxel.KEY_LEFT):
                self.cat_x -= CAT_SPEED
                self.cat_dir = -1
                moving = True
            if pyxel.btn(pyxel.KEY_RIGHT):
                self.cat_x += CAT_SPEED
                self.cat_dir = 1
                moving = True

        self.cat_x = max(0.0, min(self.cat_x, W - 16.0))

        # puddle check
        for p in self.puddles:
            if abs(self.cat_x + 8 - (p["x"] + 5)) < 12 and self.slide_timer <= 0:
                self.slide_timer = SLIDE_DURATION
                self.slide_vel   = SLIDE_SPEED * self.cat_dir

        # hazard updates
        for h in self.hazards:
            alert_add = h.update(self.cat_x, self.cat_y, H - 50)
            if alert_add > 0:
                self.alert += alert_add
            elif not h.triggered and h.dead is False:
                pass  # might count avoided when dead=True and not triggered
        for h in self.hazards:
            if h.dead and not h.triggered:
                pass  # already counted

        # check alert game over
        if self.alert >= MAX_ALERT:
            self._game_over("Caught by the noise!")

        # check goal
        if self.cat_x >= self.goal_x:
            # count avoided
            self.hazards_avoided = sum(1 for h in self.hazards if not h.triggered)
            self.state = STATE_PHASE2

    def _update_phase2(self):
        holding = pyxel.btn(pyxel.KEY_SPACE)

        if holding and not self.is_innocent:
            self.lid_offset = min(self.lid_offset + 0.8, self.lid_max)
            self.treats     += TREATS_PER_FRAME
        else:
            if self.lid_offset > 0 and not holding:
                self.lid_offset = max(self.lid_offset - 2.0, 0)
                if not self.is_innocent and not holding:
                    self.is_innocent = True
                    self.innocent_timer = INNOCENT_DURATION

        # innocent animation countdown
        if self.is_innocent:
            self.innocent_timer -= 1
            if self.innocent_timer <= 0:
                self.is_innocent = False

        # human state machine
        self.human_timer += 1
        if self.human_timer >= self.human_state_dur:
            self.human_timer = 0
            if self.human_state == HUMAN_ASLEEP:
                self.human_state = HUMAN_STIRRING
                self.human_state_dur = random.randint(STIRRING_MIN, STIRRING_MAX)
            elif self.human_state == HUMAN_STIRRING:
                self.human_state = HUMAN_LOOKING
                self.human_state_dur = LOOKING_DURATION
            elif self.human_state == HUMAN_LOOKING:
                self.human_state = HUMAN_ASLEEP
                self.human_state_dur = random.randint(ASLEEP_MIN, ASLEEP_MAX)

        # caught check
        if self.human_state == HUMAN_LOOKING and self.lid_offset > 2:
            self._game_over("Caught red-handed!")

    def _game_over(self, reason):
        self.go_treats   = int(self.treats)
        self.go_survived = self.survive_time // 60
        self.go_avoided  = self.hazards_avoided
        self.go_reason   = reason
        self.state       = STATE_GAMEOVER

    # ---- DRAW --------------------------------------------------

    def draw(self):
        if self.state == STATE_PHASE1:
            self._draw_phase1()
        elif self.state == STATE_PHASE2:
            self._draw_phase2()
        elif self.state == STATE_GAMEOVER:
            self._draw_gameover()

    def _draw_phase1(self):
        draw_counter()

        counter_y = H - 50
        # goal glimmer
        for gf in range(4):
            if (pyxel.frame_count // 10 + gf) % 4 == 0:
                pyxel.pset(self.goal_x + 2, counter_y - 20 + gf * 5, YELLOW)

        # puddles
        for p in self.puddles:
            draw_puddle(p["x"], p["y"])

        # hazards
        for h in self.hazards:
            h.draw(counter_y)

        # cat
        is_sliding = self.slide_timer > 0
        draw_cat(self.cat_x, self.cat_y, self.cat_dir, slide=is_sliding)

        # goal label
        pyxel.text(self.goal_x - 8, counter_y - 30, "JAR!", YELLOW)

        # HUD
        draw_alert_bar(self.alert)
        draw_score(self.treats)
        pyxel.text(4, H - 14, "Arrow Keys: Move", GREY)

        # slide indicator
        if is_sliding:
            pyxel.text(int(self.cat_x) - 4, int(self.cat_y) - 10, "SLIP!", CYAN)

    def _draw_phase2(self):
        draw_jar(self.lid_offset, self.treats)

        # human body + state expression
        hx = 160
        if self.human_state == HUMAN_ASLEEP:
            # eyes closed, ZZZ
            pyxel.text(hx + 22, 58, "z z z", GREY)
            pyxel.line(hx+10, 72, hx+16, 72, DARK)
            pyxel.line(hx+24, 72, hx+30, 72, DARK)
        elif self.human_state == HUMAN_STIRRING:
            # one eye open
            t = (pyxel.frame_count // 10) % 2
            pyxel.text(hx + 22, 58, "...", YELLOW)
            if t:
                pyxel.pset(hx+13, 70, DARK)
                pyxel.line(hx+24, 72, hx+30, 72, DARK)
            else:
                pyxel.line(hx+10, 72, hx+16, 72, DARK)
                pyxel.line(hx+24, 72, hx+30, 72, DARK)
        elif self.human_state == HUMAN_LOOKING:
            # wide eyes, facing forward
            pyxel.pset(hx+13, 70, DARK)
            pyxel.pset(hx+27, 70, DARK)
            pyxel.circ(hx+13, 70, 3, WHITE)
            pyxel.circ(hx+27, 70, 3, WHITE)
            pyxel.pset(hx+13, 70, DARK)
            pyxel.pset(hx+27, 70, DARK)
            # exclamation
            t = pyxel.frame_count // 5
            if t % 2 == 0:
                pyxel.text(hx+20, 50, "!!", RED)

        draw_human_status(self.human_state, self.human_timer, self.human_state_dur)
        draw_score(self.treats)

        # innocent cat in corner
        if self.is_innocent:
            draw_cat(20, H - 30, innocent=True)
        else:
            draw_cat(20, H - 30)

        # instructions
        if self.human_state != HUMAN_LOOKING:
            pyxel.text(4, H - 14, "SPACE: Hold to steal treats!", GREY)
        else:
            pyxel.text(4, H - 14, "RELEASE SPACE NOW!", RED)

        # progress bar (treats)
        pyxel.rect(4, H - 24, int(min(self.treats / 200 * (W - 8), W - 8)), 5, ORANGE)
        pyxel.rectb(4, H - 24, W - 8, 5, WHITE)

    def _draw_gameover(self):
        pyxel.cls(BLACK)

        # title
        pyxel.text(W//2 - 40, 20, "GAME OVER", RED)
        pyxel.text(W//2 - len(self.go_reason)*2, 32, self.go_reason, ORANGE)

        # ASCII cat
        lines = [
            "  /\\_/\\  ",
            " ( x x ) ",
            "  > . <  ",
            " /|   |\\ ",
        ]
        for i, l in enumerate(lines):
            pyxel.text(W//2 - 36, 50 + i*8, l, GREY)

        # stats
        pyxel.text(W//2 - 50, 90,  f"Treats Stolen : {self.go_treats}", YELLOW)
        pyxel.text(W//2 - 50, 102, f"Hazards Dodged: {self.go_avoided}", GREEN)
        pyxel.text(W//2 - 50, 114, f"Survival Time : {self.go_survived}s", CYAN)

        # grade
        if self.go_treats >= 100:
            grade, gcol = "MASTER BURGLAR!", YELLOW
        elif self.go_treats >= 50:
            grade, gcol = "Cunning Kitty",  GREEN
        elif self.go_treats >= 20:
            grade, gcol = "Amateur Paws",   ORANGE
        else:
            grade, gcol = "Caught Napping", RED
        pyxel.text(W//2 - len(grade)*2, 130, grade, gcol)

        pyxel.text(W//2 - 36, 155, "Press R to try again", WHITE)
        pyxel.text(W//2 - 36, 165, "Le Manh Cuong  72575923", GREY)


Game()