import pygame
import math
import random
import sys

# ── Constants ──────────────────────────────────────────────────────────────
WIDTH, HEIGHT = 650, 720
ROWS, COLS = 10, 12
BUBBLE_R = 25
TOP_OFFSET = 70
FPS = 60
SHOOT_SPEED = 15

COLORS = {
    "red":    (220, 50,  50),
    "blue":   (50,  100, 220),
    "green":  (50,  190, 80),
    "yellow": (230, 200, 40),
    "purple": (160, 60,  200),
    "orange": (230, 130, 40),
    "cyan":   (40,  200, 210),
}
COLOR_NAMES = list(COLORS.keys())

BG_TOP    = (30,  30,  60)
BG_BOT    = (10,  10,  30)
WALL_CLR  = (80,  80, 120)
TEXT_CLR  = (240, 240, 255)
DARK      = (10,  10,  20)


def hex_center(row, col):
    x = BUBBLE_R + col * BUBBLE_R * 2
    if row % 2 == 1:
        x += BUBBLE_R
    y = TOP_OFFSET + row * int(BUBBLE_R * 1.72)
    return x, y


def draw_bubble_3d(surface, color, cx, cy, r):
    """Draw a 3D-looking bubble with gradient shading."""
    cr, cg, cb = color

    # Shadow
    shadow_surf = pygame.Surface((r*2+6, r*2+6), pygame.SRCALPHA)
    pygame.draw.circle(shadow_surf, (0, 0, 0, 80), (r+4, r+6), r)
    surface.blit(shadow_surf, (cx - r - 2, cy - r - 2))

    # Base layers (dark → mid → color) for depth
    for i in range(r, 0, -1):
        t = i / r
        dr = int(cr * t * 0.85)
        dg = int(cg * t * 0.85)
        db = int(cb * t * 0.85)
        pygame.draw.circle(surface, (dr, dg, db), (cx, cy), i)

    # Bright rim highlight
    pygame.draw.circle(surface, (min(cr+80,255), min(cg+80,255), min(cb+80,255)), (cx, cy), r, 2)

    # Main specular highlight (top-left)
    hl_surf = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
    hl_x, hl_y = r - r//3, r - r//3
    for rad in range(r//2, 0, -1):
        alpha = int(180 * (1 - rad/(r//2)))
        pygame.draw.circle(hl_surf, (255, 255, 255, alpha), (hl_x, hl_y), rad)
    surface.blit(hl_surf, (cx - r, cy - r))

    # Small secondary highlight (bottom-right, subtle)
    s2 = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
    pygame.draw.circle(s2, (255, 255, 255, 40), (r + r//3, r + r//3), r//4)
    surface.blit(s2, (cx - r, cy - r))

    # Outline
    pygame.draw.circle(surface, DARK, (cx, cy), r, 1)


class Bubble:
    def __init__(self, row, col, color_name):
        self.row = row
        self.col = col
        self.color_name = color_name
        self.color = COLORS[color_name]
        self.cx, self.cy = hex_center(row, col)
        self.alive = True
        self.falling = False
        self.fall_vx = 0
        self.fall_vy = 0

    def draw(self, surface):
        draw_bubble_3d(surface, self.color, int(self.cx), int(self.cy), BUBBLE_R)


class Shot:
    def __init__(self, cx, cy, angle_deg, color_name):
        self.cx = float(cx)
        self.cy = float(cy)
        self.color_name = color_name
        self.color = COLORS[color_name]
        rad = math.radians(angle_deg)
        self.vx = math.cos(rad) * SHOOT_SPEED
        self.vy = -math.sin(rad) * SHOOT_SPEED
        self.alive = True

    def update(self):
        self.cx += self.vx
        self.cy += self.vy
        if self.cx - BUBBLE_R < 0:
            self.cx = BUBBLE_R
            self.vx = abs(self.vx)
        if self.cx + BUBBLE_R > WIDTH:
            self.cx = WIDTH - BUBBLE_R
            self.vx = -abs(self.vx)
        if self.cy - BUBBLE_R < TOP_OFFSET:
            self.alive = False

    def draw(self, surface):
        draw_bubble_3d(surface, self.color, int(self.cx), int(self.cy), BUBBLE_R)


class Particle:
    def __init__(self, x, y, color):
        self.x = float(x)
        self.y = float(y)
        self.color = color
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2, 7)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed - 3
        self.life = random.randint(20, 40)
        self.max_life = self.life
        self.r = random.randint(3, 7)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.25
        self.life -= 1

    def draw(self, surface):
        alpha = int(255 * self.life / self.max_life)
        s = pygame.Surface((self.r*2, self.r*2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha), (self.r, self.r), self.r)
        surface.blit(s, (int(self.x)-self.r, int(self.y)-self.r))


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Bubble Shooter 3D")
        self.clock = pygame.time.Clock()
        self.font_big = pygame.font.SysFont("Arial", 40, bold=True)
        self.font_med = pygame.font.SysFont("Arial", 26, bold=True)
        self.font_sm  = pygame.font.SysFont("Arial", 19)
        self.bg_surf  = self._make_bg()
        self.reset()

    def _make_bg(self):
        surf = pygame.Surface((WIDTH, HEIGHT))
        for y in range(HEIGHT):
            t = y / HEIGHT
            r = int(BG_TOP[0] + (BG_BOT[0]-BG_TOP[0])*t)
            g = int(BG_TOP[1] + (BG_BOT[1]-BG_TOP[1])*t)
            b = int(BG_TOP[2] + (BG_BOT[2]-BG_TOP[2])*t)
            pygame.draw.line(surf, (r,g,b), (0,y), (WIDTH,y))
        return surf

    def reset(self):
        self.grid: list[list[Bubble | None]] = []
        self.score = 0
        self.shots_left = 60
        self.shot: Shot | None = None
        self.next_color = random.choice(COLOR_NAMES)
        self.game_over = False
        self.win = False
        self.falling: list[Bubble] = []
        self.particles: list[Particle] = []
        self.cannon_angle = 90
        self._build_grid(7)

    def _build_grid(self, filled_rows):
        self.grid = []
        for r in range(ROWS):
            cols_in_row = COLS if r % 2 == 0 else COLS - 1
            row_list = []
            for c in range(cols_in_row):
                if r < filled_rows:
                    row_list.append(Bubble(r, c, random.choice(COLOR_NAMES)))
                else:
                    row_list.append(None)
            self.grid.append(row_list)

    # ── grid helpers ────────────────────────────────────────────────────────
    def _grid_at(self, r, c):
        if 0 <= r < ROWS and 0 <= c < len(self.grid[r]):
            return self.grid[r][c]
        return None

    def _neighbours(self, r, c):
        even = (r % 2 == 0)
        offsets = [
            (-1, -1 if even else 0), (-1, 0 if even else 1),
            (0, -1), (0, 1),
            (1, -1 if even else 0), (1, 0 if even else 1),
        ]
        result = []
        for dr, dc in offsets:
            nr, nc = r+dr, c+dc
            if 0 <= nr < ROWS and 0 <= nc < len(self.grid[nr]):
                result.append((nr, nc))
        return result

    def _nearest_empty(self, px, py):
        best, best_d = None, 1e9
        for r in range(ROWS):
            for c in range(len(self.grid[r])):
                if self.grid[r][c] is None:
                    cx, cy = hex_center(r, c)
                    d = math.hypot(px-cx, py-cy)
                    if d < best_d:
                        best_d = d
                        best = (r, c)
        return best

    def _flood_color(self, r, c, color_name):
        """Return all cells of same color connected to (r,c)."""
        visited, stack = set(), [(r, c)]
        while stack:
            cur = stack.pop()
            if cur in visited:
                continue
            visited.add(cur)
            nr, nc = cur
            b = self._grid_at(nr, nc)
            if b and b.color_name == color_name:
                for nb in self._neighbours(nr, nc):
                    if nb not in visited:
                        stack.append(nb)
        return visited

    def _connected_to_top(self):
        connected, queue = set(), []
        for c in range(len(self.grid[0])):
            if self.grid[0][c]:
                queue.append((0, c))
                connected.add((0, c))
        while queue:
            r, c = queue.pop()
            for nr, nc in self._neighbours(r, c):
                if (nr, nc) not in connected and self._grid_at(nr, nc):
                    connected.add((nr, nc))
                    queue.append((nr, nc))
        return connected

    def _snap_bubble(self, px, py, color_name):
        pos = self._nearest_empty(px, py)
        if not pos:
            return
        r, c = pos
        self.grid[r][c] = Bubble(r, c, color_name)

        # Check same-color cluster
        cluster = self._flood_color(r, c, color_name)

        if len(cluster) >= 3:
            # Pop matched bubbles — SCORE ONLY HERE
            for (gr, gc) in cluster:
                b = self._grid_at(gr, gc)
                if b:
                    for _ in range(8):
                        self.particles.append(Particle(b.cx, b.cy, b.color))
                    self.grid[gr][gc] = None
            self.score += len(cluster) * 10   # points for matched cluster only

            # Drop disconnected bubbles — NO points
            connected = self._connected_to_top()
            for row in range(ROWS):
                for col in range(len(self.grid[row])):
                    b = self.grid[row][col]
                    if b and (row, col) not in connected:
                        b.falling = True
                        b.fall_vy = random.uniform(1, 4)
                        b.fall_vx = random.uniform(-2, 2)
                        self.falling.append(b)
                        self.grid[row][col] = None
                        # NO score for fallen bubbles
        # If cluster < 3: bubble stays, no points

    # ── checks ──────────────────────────────────────────────────────────────
    def _check_win(self):
        return all(b is None for row in self.grid for b in row)

    def _check_lose(self):
        for row in range(ROWS):
            for col in range(len(self.grid[row])):
                b = self.grid[row][col]
                if b:
                    _, cy = hex_center(row, col)
                    if cy + BUBBLE_R > HEIGHT - 130:
                        return True
        return self.shots_left <= 0 and self.shot is None

    # ── cannon ──────────────────────────────────────────────────────────────
    def _cannon_pos(self):
        return WIDTH // 2, HEIGHT - 90

    def _fire(self):
        if self.shot is None and self.shots_left > 0:
            cx, cy = self._cannon_pos()
            self.shot = Shot(cx, cy, self.cannon_angle, self.next_color)
            self.shots_left -= 1
            self.next_color = random.choice(COLOR_NAMES)

    # ── update ──────────────────────────────────────────────────────────────
    def update(self):
        if self.game_over or self.win:
            return

        for p in self.particles[:]:
            p.update()
            if p.life <= 0:
                self.particles.remove(p)

        for b in self.falling[:]:
            b.cx += b.fall_vx
            b.cy += b.fall_vy
            b.fall_vy += 0.35
            if b.cy > HEIGHT + 60:
                self.falling.remove(b)

        if not self.shot:
            return

        self.shot.update()

        # Hit ceiling
        if not self.shot.alive:
            self._snap_bubble(self.shot.cx, self.shot.cy, self.shot.color_name)
            self.shot = None
            if self._check_win():   self.win = True
            elif self._check_lose(): self.game_over = True
            return

        # Hit a bubble in grid
        for row in range(ROWS):
            for col in range(len(self.grid[row])):
                b = self.grid[row][col]
                if b:
                    if math.hypot(self.shot.cx - b.cx, self.shot.cy - b.cy) < BUBBLE_R * 1.9:
                        self._snap_bubble(self.shot.cx, self.shot.cy, self.shot.color_name)
                        self.shot = None
                        if self._check_win():   self.win = True
                        elif self._check_lose(): self.game_over = True
                        return

    # ── draw ────────────────────────────────────────────────────────────────
    def draw(self):
        self.screen.blit(self.bg_surf, (0, 0))

        # Top border glow
        pygame.draw.rect(self.screen, (100, 120, 200), (0, TOP_OFFSET-6, WIDTH, 6))
        pygame.draw.rect(self.screen, (60, 70, 140), (0, TOP_OFFSET-10, WIDTH, 4))

        # Grid bubbles
        for row in self.grid:
            for b in row:
                if b:
                    b.draw(self.screen)

        # Falling bubbles
        for b in self.falling:
            draw_bubble_3d(self.screen, b.color, int(b.cx), int(b.cy), BUBBLE_R)

        # Particles
        for p in self.particles:
            p.draw(self.screen)

        # Shot
        if self.shot:
            self.shot.draw(self.screen)

        # Aim dotted line
        cx, cy = self._cannon_pos()
        if not self.shot:
            rad = math.radians(self.cannon_angle)
            x, y = float(cx), float(cy)
            vx = math.cos(rad) * SHOOT_SPEED
            vy = -math.sin(rad) * SHOOT_SPEED
            for _ in range(18):
                x += vx * 2
                y += vy * 2
                if x < BUBBLE_R:
                    x = BUBBLE_R; vx = abs(vx)
                if x > WIDTH - BUBBLE_R:
                    x = WIDTH - BUBBLE_R; vx = -abs(vx)
                if y < TOP_OFFSET:
                    break
                pygame.draw.circle(self.screen, (180, 180, 255, 120), (int(x), int(y)), 3)

        # Cannon base
        pygame.draw.circle(self.screen, (80, 80, 130), (cx, cy), BUBBLE_R + 10)
        pygame.draw.circle(self.screen, (110, 110, 170), (cx, cy), BUBBLE_R + 10, 3)

        # Cannon barrel
        rad = math.radians(self.cannon_angle)
        ex = cx + math.cos(rad) * 46
        ey = cy - math.sin(rad) * 46
        pygame.draw.line(self.screen, (60, 60, 110), (cx, cy), (int(ex), int(ey)), 14)
        pygame.draw.line(self.screen, (130, 130, 190), (cx, cy), (int(ex), int(ey)), 8)

        # Current bubble on cannon
        draw_bubble_3d(self.screen, COLORS[self.next_color], cx, cy, BUBBLE_R)

        # HUD bar at bottom
        pygame.draw.rect(self.screen, (20, 20, 45), (0, HEIGHT-44, WIDTH, 44))
        pygame.draw.line(self.screen, (80, 80, 140), (0, HEIGHT-44), (WIDTH, HEIGHT-44), 2)

        score_s = self.font_med.render(f"Score: {self.score}", True, (255, 220, 80))
        shots_s = self.font_sm.render(f"Shots: {self.shots_left}", True, TEXT_CLR)
        hint_s  = self.font_sm.render("Click to shoot", True, (150, 150, 200))
        self.screen.blit(score_s, (14, HEIGHT-36))
        self.screen.blit(shots_s, (WIDTH//2 - 40, HEIGHT-36))
        self.screen.blit(hint_s,  (WIDTH - 160, HEIGHT-36))

        # Overlays
        if self.win:
            self._overlay("YOU WIN! 🎉", f"Score: {self.score}", (80, 220, 100))
        elif self.game_over:
            self._overlay("GAME OVER", f"Score: {self.score}", (220, 70, 70))

        pygame.display.flip()

    def _overlay(self, title, subtitle, color):
        surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        surf.fill((0, 0, 0, 160))
        self.screen.blit(surf, (0, 0))
        t = self.font_big.render(title, True, color)
        s = self.font_med.render(subtitle, True, (240, 240, 240))
        r = self.font_sm.render("Click or press R to restart  •  ESC to quit", True, (180, 180, 200))
        self.screen.blit(t, t.get_rect(center=(WIDTH//2, HEIGHT//2 - 55)))
        self.screen.blit(s, s.get_rect(center=(WIDTH//2, HEIGHT//2)))
        self.screen.blit(r, r.get_rect(center=(WIDTH//2, HEIGHT//2 + 55)))

    # ── main loop ───────────────────────────────────────────────────────────
    def run(self):
        while True:
            mx, my = pygame.mouse.get_pos()
            cx, cy = self._cannon_pos()
            dx, dy = mx - cx, cy - my
            if dx != 0 or dy != 0:
                angle = math.degrees(math.atan2(dy, dx))
                self.cannon_angle = max(12, min(168, angle))

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()
                    if event.key == pygame.K_r:
                        self.reset()
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.game_over or self.win:
                        self.reset()
                    else:
                        self._fire()

            self.update()
            self.draw()
            self.clock.tick(FPS)


if __name__ == "__main__":
    Game().run()
