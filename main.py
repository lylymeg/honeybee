import pygame
import random
import math
import sys

pygame.init()

WIDTH, HEIGHT = 950, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Voxel Honeybees & Flower Meadow — Minecraft Style")
clock = pygame.time.Clock()

# Palette Voxel / Minecraft Nocturne & Prairie Fleurie
SKY_BG = (15, 19, 36)
GRASS_TOP = (96, 174, 76)
GRASS_SIDE = (74, 140, 58)
DIRT_BLOCK = (116, 80, 54)
DIRT_DARK = (88, 60, 40)
BEE_YELLOW = (252, 212, 68)
BEE_STRIPE = (38, 34, 48)
BEE_WING = (225, 245, 255)
HIVE_WOOD = (188, 128, 66)
HIVE_DARK = (146, 94, 46)
POLLEN_GOLD = (255, 226, 110)
OUTLINE = (24, 22, 34)
TEXT_COLOR = (245, 246, 255)
GRAY = (138, 146, 172)

FLOWER_STYLES = [
    {"name": "Coquelicot", "petal": (238, 72, 96), "center": (255, 225, 90)},
    {"name": "Bleuet", "petal": (108, 178, 252), "center": (255, 242, 165)},
    {"name": "Lavande", "petal": (188, 138, 252), "center": (255, 235, 130)},
    {"name": "Pêche", "petal": (252, 152, 112), "center": (255, 246, 185)},
]

font_medium = pygame.font.SysFont("Arial", 20, bold=True)
font_small = pygame.font.SysFont("Arial", 14)


class PixelHeart:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.vy = random.uniform(-1.3, -0.8)
        self.life = 75
        self.max_life = 75

    def update(self):
        self.y += self.vy
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, min(255, int((self.life / self.max_life) * 255)))
        s = pygame.Surface((18, 16), pygame.SRCALPHA)
        col = (255, 105, 150, alpha)
        pixels = [
            (1, 0), (2, 0), (4, 0), (5, 0),
            (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (6, 1),
            (0, 2), (1, 2), (2, 2), (3, 2), (4, 2), (5, 2), (6, 2),
            (1, 3), (2, 3), (3, 3), (4, 3), (5, 3),
            (2, 4), (3, 4), (4, 4),
            (3, 5),
        ]
        for px, py in pixels:
            pygame.draw.rect(s, col, (px * 2, py * 2, 2, 2))
        surface.blit(s, (int(self.x) - 7, int(self.y) - 6))


class PollenSpark:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.vx = random.uniform(-0.7, 0.7)
        self.vy = random.uniform(-0.8, 0.6)
        self.life = random.randint(45, 85)
        self.max_life = self.life

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, min(230, int((self.life / self.max_life) * 230)))
        s = pygame.Surface((8, 8), pygame.SRCALPHA)
        pygame.draw.rect(s, (*POLLEN_GOLD, alpha), (1, 1, 5, 5))
        surface.blit(s, (int(self.x) - 4, int(self.y) - 4))


class VoxelFlower:
    def __init__(self, x, y, style):
        self.x = float(x)
        self.y = float(y)
        self.style = style
        self.sway_phase = random.uniform(0, math.pi * 2)

    def draw(self, surface, ticks):
        sway = int(math.sin(ticks * 0.003 + self.sway_phase) * 2)
        ix, iy = int(self.x), int(self.y)

        # Tige cubique verte
        pygame.draw.rect(surface, OUTLINE, (ix - 2, iy - 16, 6, 18))
        pygame.draw.rect(surface, GRASS_TOP, (ix - 1, iy - 15, 4, 16))

        # Corolle cubique de la fleur
        fx, fy = ix + sway, iy - 24
        pygame.draw.rect(surface, OUTLINE, (fx - 8, fy - 8, 18, 18))
        pygame.draw.rect(surface, self.style["petal"], (fx - 6, fy - 6, 14, 14))
        pygame.draw.rect(surface, self.style["center"], (fx - 2, fy - 2, 6, 6))


class VoxelBee:
    def __init__(self, x, y, hive_pos):
        self.x = float(x)
        self.y = float(y)
        self.hive_x, self.hive_y = hive_pos
        self.vx = random.choice([-1.4, 1.4])
        self.vy = random.uniform(-0.8, 0.8)
        self.facing_right = self.vx > 0
        self.wing_phase = random.uniform(0, math.pi * 2)
        self.pollen_timer = 0
        self.wander_timer = random.randint(40, 110)

    def update(self, flowers, sparks, hearts):
        self.wing_phase += 0.65
        self.pollen_timer += 1
        if self.pollen_timer >= 28:
            self.pollen_timer = 0
            sparks.append(PollenSpark(self.x, self.y + 4))

        target_flower = None
        if flowers:
            target_flower = min(flowers, key=lambda f: math.hypot(f.x - self.x, (f.y - 24) - self.y))

        if target_flower:
            tx, ty = target_flower.x, target_flower.y - 34
            dx = tx - self.x
            dy = ty - self.y
            dist = math.hypot(dx, dy)
            if dist > 4:
                self.vx = (dx / dist) * 1.95
                self.vy = (dy / dist) * 1.65
                self.facing_right = self.vx >= 0
            if dist < 14 and random.random() < 0.025:
                hearts.append(PixelHeart(self.x + random.randint(-10, 10), self.y - 20))
                self.vx = random.choice([-1.6, 1.6])
                self.vy = -1.2
        else:
            self.wander_timer -= 1
            if self.wander_timer <= 0:
                self.wander_timer = random.randint(45, 115)
                self.vx = random.uniform(-1.7, 1.7)
                self.vy = random.uniform(-1.1, 1.1)
                self.facing_right = self.vx >= 0

        self.x += self.vx
        self.y += self.vy + math.sin(self.wing_phase * 0.2) * 0.4

        if self.x < 50:
            self.x = 50
            self.vx = abs(self.vx)
            self.facing_right = True
        elif self.x > WIDTH - 50:
            self.x = WIDTH - 50
            self.vx = -abs(self.vx)
            self.facing_right = False

        if self.y < 105:
            self.y = 105
            self.vy = abs(self.vy)
        elif self.y > 410:
            self.y = 410
            self.vy = -abs(self.vy)

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        d = 1 if self.facing_right else -1
        wing_lift = int(math.sin(self.wing_phase) * 4)

        # Aile cubique translucide au-dessus du corps
        pygame.draw.rect(surface, OUTLINE, (ix - 6, iy - 13 - wing_lift, 12, 8))
        pygame.draw.rect(surface, BEE_WING, (ix - 4, iy - 11 - wing_lift, 8, 5))

        # Corps cubique jaune avec rayures sombres
        pygame.draw.rect(surface, OUTLINE, (ix - 12, iy - 7, 24, 15))
        pygame.draw.rect(surface, BEE_YELLOW, (ix - 10, iy - 5, 20, 11))
        pygame.draw.rect(surface, BEE_STRIPE, (ix - 5, iy - 5, 4, 11))
        pygame.draw.rect(surface, BEE_STRIPE, (ix + 2, iy - 5, 4, 11))

        # Petit dard à l'arrière
        stinger_x = ix - d * 14
        pygame.draw.rect(surface, BEE_STRIPE, (stinger_x, iy - 1, 3, 3))

        # Œil pixelisé à l'avant
        eye_x = ix + d * 7
        pygame.draw.rect(surface, (20, 20, 28), (eye_x - 1, iy - 3, 3, 3))


def draw_voxel_hive(surface, x, y):
    # Ruche cubique posée sur la prairie à gauche
    pygame.draw.rect(surface, OUTLINE, (x - 32, y - 56, 64, 56))
    pygame.draw.rect(surface, HIVE_WOOD, (x - 30, y - 54, 60, 52))
    # Rainures horizontales de la ruche
    for ry in (-40, -26, -12):
        pygame.draw.rect(surface, HIVE_DARK, (x - 30, y + ry, 60, 3))
    # Petite entrée sombre
    pygame.draw.rect(surface, OUTLINE, (x - 8, y - 18, 16, 12))
    pygame.draw.rect(surface, (28, 22, 24), (x - 6, y - 16, 12, 10))


def draw_voxel_meadow_scene(surface, ground_top_y, hive_pos, ticks):
    surface.fill(SKY_BG)

    # Étoiles cubiques
    for i in range(30):
        sx = (i * 151 + 42) % (WIDTH - 50) + 25
        sy = (i * 71 + 82) % (ground_top_y - 120) + 75
        if math.sin(ticks * 0.003 + i) > -0.25:
            pygame.draw.rect(surface, (235, 242, 255), (sx, sy, 4, 4))

    # Lune cubique
    moon_x, moon_y = WIDTH - 150, 110
    pygame.draw.rect(surface, (255, 246, 210), (moon_x, moon_y, 42, 42))
    pygame.draw.rect(surface, (232, 220, 175), (moon_x + 22, moon_y + 12, 10, 10))

    # Prairie composée de blocs voxel
    block_size = 40
    for bx in range(0, WIDTH + block_size, block_size):
        for by in range(ground_top_y, HEIGHT + block_size, block_size):
            pygame.draw.rect(surface, DIRT_BLOCK, (bx, by, block_size, block_size))
            pygame.draw.rect(surface, OUTLINE, (bx, by, block_size, block_size), 2)
            if by == ground_top_y:
                pygame.draw.rect(surface, GRASS_TOP, (bx, by, block_size, 14))
                pygame.draw.rect(surface, GRASS_SIDE, (bx, by + 14, block_size, 6))

    draw_voxel_hive(surface, hive_pos[0], hive_pos[1])


ground_top_y = 445
hive_pos = (135, ground_top_y)

flowers = [
    VoxelFlower(280, ground_top_y + 22, FLOWER_STYLES[0]),
    VoxelFlower(440, ground_top_y + 55, FLOWER_STYLES[1]),
    VoxelFlower(620, ground_top_y + 30, FLOWER_STYLES[2]),
    VoxelFlower(770, ground_top_y + 72, FLOWER_STYLES[3]),
]
bees = [
    VoxelBee(240, 250, hive_pos),
    VoxelBee(510, 210, hive_pos),
    VoxelBee(720, 275, hive_pos),
]
sparks = []
hearts = []

running = True
while running:
    mouse_pos = pygame.mouse.get_pos()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                mx, my = mouse_pos
                if ground_top_y + 8 <= my <= HEIGHT - 25 and 60 <= mx <= WIDTH - 60 and len(flowers) < 22:
                    flowers.append(VoxelFlower(mx, my, random.choice(FLOWER_STYLES)))

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_b:
                if len(bees) < 10:
                    bees.append(VoxelBee(hive_pos[0] + 25, hive_pos[1] - 25, hive_pos))
            elif event.key == pygame.K_p:
                for _ in range(22):
                    sparks.append(PollenSpark(random.uniform(120, WIDTH - 120), random.uniform(140, 380)))
            elif event.key == pygame.K_r:
                flowers = [
                    VoxelFlower(280, ground_top_y + 22, FLOWER_STYLES[0]),
                    VoxelFlower(440, ground_top_y + 55, FLOWER_STYLES[1]),
                    VoxelFlower(620, ground_top_y + 30, FLOWER_STYLES[2]),
                ]
                bees = [
                    VoxelBee(240, 250, hive_pos),
                    VoxelBee(510, 210, hive_pos),
                ]
                sparks = []
                hearts = []

    for bee in bees:
        bee.update(flowers, sparks, hearts)

    for sp in sparks[:]:
        sp.update()
        if sp.life <= 0:
            sparks.remove(sp)

    for h in hearts[:]:
        h.update()
        if h.life <= 0:
            hearts.remove(h)

    # --- RENDU GRAPHIQUE ---
    ticks = pygame.time.get_ticks()
    draw_voxel_meadow_scene(screen, ground_top_y, hive_pos, ticks)

    for fl in flowers:
        fl.draw(screen, ticks)

    for sp in sparks:
        sp.draw(screen)

    for bee in bees:
        bee.draw(screen)

    for h in hearts:
        h.draw(screen)

    # --- HUD ET INSTRUCTIONS ---
    title_txt = font_medium.render("VOXEL HONEYBEES — PRAIRIE FLEURIE & RUCHE DORÉE", True, TEXT_COLOR)
    screen.blit(title_txt, (WIDTH // 2 - title_txt.get_width() // 2, 12))

    stats_txt = font_small.render(
        f"Abeilles : {len(bees)} | Fleurs : {len(flowers)} | Pollen : {len(sparks)}",
        True,
        BEE_YELLOW,
    )
    screen.blit(stats_txt, (40, 42))

    inst_txt = font_small.render("CLIC SUR L'HERBE : Fleur | B : Ajouter Abeille | P : Pollen | R : Reset", True, GRAY)
    screen.blit(inst_txt, (WIDTH - inst_txt.get_width() - 40, 42))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()