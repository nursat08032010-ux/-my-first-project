import math
import random
import pygame

pygame.init()
WIDTH, HEIGHT = 900, 560
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Футбол 2D на Pygame")
clock = pygame.time.Clock()

GRASS_DARK = (34, 139, 34)
GRASS_LIGHT = (40, 155, 40)
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
BLUE = (30, 100, 220)
RED = (220, 40, 40)
SKIN = (255, 210, 170)
NET_COLOR = (220, 220, 220)

FIELD_MARGIN = 50
GOAL_WIDTH = 35
GOAL_HEIGHT = 150
GOAL_TOP = HEIGHT // 2 - GOAL_HEIGHT // 2
GOAL_BOTTOM = HEIGHT // 2 + GOAL_HEIGHT // 2

font = pygame.font.SysFont("Arial", 32, bold=True)
small_font = pygame.font.SysFont("Arial", 14, bold=True)


class Player:

  def __init__(self, x, y, color, number, controls):
    self.start_x = x
    self.start_y = y
    self.x = float(x)
    self.y = float(y)
    self.vx = 0.0
    self.vy = 0.0
    self.speed = 4.5
    self.radius = 18
    self.color = color
    self.number = str(number)
    self.controls = controls
    self.step_phase = 0.0
    self.facing = 1 if x < WIDTH // 2 else -1

  def reset(self):
    self.x = float(self.start_x)
    self.y = float(self.start_y)
    self.vx = 0.0
    self.vy = 0.0

  def update(self, keys):
    self.vx = 0.0
    self.vy = 0.0
    if keys[self.controls["up"]]:
      self.vy = -self.speed
    if keys[self.controls["down"]]:
      self.vy = self.speed
    if keys[self.controls["left"]]:
      self.vx = -self.speed
      self.facing = -1
    if keys[self.controls["right"]]:
      self.vx = self.speed
      self.facing = 1

    if self.vx != 0 and self.vy != 0:
      self.vx *= 0.7071
      self.vy *= 0.7071

    self.x += self.vx
    self.y += self.vy

    self.x = max(
        FIELD_MARGIN + self.radius, min(WIDTH - FIELD_MARGIN - self.radius, self.x)
    )
    self.y = max(
        FIELD_MARGIN + self.radius,
        min(HEIGHT - FIELD_MARGIN - self.radius, self.y),
    )

    if self.vx != 0 or self.vy != 0:
      self.step_phase += 0.25
    else:
      self.step_phase = 0.0

  def draw(self, surface):
    ix, iy = int(self.x), int(self.y)
    foot_offset = int(math.sin(self.step_phase) * 7)

    pygame.draw.ellipse(surface, (25, 100, 25), (ix - 15, iy + 12, 30, 10))

    pygame.draw.circle(surface, BLACK, (ix - 6, iy + 12 + foot_offset), 5)
    pygame.draw.circle(surface, BLACK, (ix + 6, iy + 12 - foot_offset), 5)

    pygame.draw.circle(surface, self.color, (ix, iy), 14)
    pygame.draw.circle(surface, WHITE, (ix, iy), 14, 2)

    num_surf = small_font.render(self.number, True, WHITE)
    surface.blit(num_surf, num_surf.get_rect(center=(ix, iy + 1)))

    pygame.draw.circle(surface, SKIN, (ix, iy - 13), 8)
    pygame.draw.arc(surface, BLACK, (ix - 8, iy - 21, 16, 12), 0, math.pi, 3)


class Ball:

  def __init__(self):
    self.radius = 10
    self.friction = 0.985
    self.max_speed = 15.0
    self.reset()

  def reset(self):
    self.x = float(WIDTH // 2)
    self.y = float(HEIGHT // 2)
    self.vx = 0.0
    self.vy = 0.0

  def update(self):
    self.x += self.vx
    self.y += self.vy

    self.vx *= self.friction
    self.vy *= self.friction

    if math.hypot(self.vx, self.vy) < 0.05:
      self.vx, self.vy = 0.0, 0.0

    if self.y - self.radius < FIELD_MARGIN:
      self.y = FIELD_MARGIN + self.radius
      self.vy *= -0.8
    elif self.y + self.radius > HEIGHT - FIELD_MARGIN:
      self.y = HEIGHT - FIELD_MARGIN - self.radius
      self.vy *= -0.8

    in_goal_y = GOAL_TOP < self.y < GOAL_BOTTOM

    if not in_goal_y:
      if self.x - self.radius < FIELD_MARGIN:
        self.x = FIELD_MARGIN + self.radius
        self.vx *= -0.8
      elif self.x + self.radius > WIDTH - FIELD_MARGIN:
        self.x = WIDTH - FIELD_MARGIN - self.radius
        self.vx *= -0.8

  def check_kick(self, player):
    dx = self.x - player.x
    dy = self.y - player.y
    dist = math.hypot(dx, dy)
    min_dist = self.radius + player.radius

    if dist < min_dist and dist > 0:
      nx = dx / dist
      ny = dy / dist
      self.x = player.x + nx * min_dist
      self.y = player.y + ny * min_dist

      player_speed = math.hypot(player.vx, player.vy)
      kick_power = 7.5 + player_speed * 1.4
      kick_power = min(kick_power, self.max_speed)

      self.vx = nx * kick_power + player.vx * 0.3
      self.vy = ny * kick_power + player.vy * 0.3

  def draw(self, surface):
    ix, iy = int(self.x), int(self.y)
    pygame.draw.ellipse(surface, (25, 100, 25), (ix - 8, iy + 6, 16, 7))
    pygame.draw.circle(surface, WHITE, (ix, iy), self.radius)
    pygame.draw.circle(surface, BLACK, (ix, iy), self.radius, 2)
    pygame.draw.circle(surface, BLACK, (ix, iy), 3)


def draw_field():
  stripe_width = 80
  for i in range(0, WIDTH, stripe_width):
    color = GRASS_DARK if (i // stripe_width) % 2 == 0 else GRASS_LIGHT
    pygame.draw.rect(screen, color, (i, 0, stripe_width, HEIGHT))

  field_rect = (
      FIELD_MARGIN,
      FIELD_MARGIN,
      WIDTH - FIELD_MARGIN * 2,
      HEIGHT - FIELD_MARGIN * 2,
  )
  pygame.draw.rect(screen, WHITE, field_rect, 3)
  pygame.draw.line(
      screen, WHITE, (WIDTH // 2, FIELD_MARGIN), (WIDTH // 2, HEIGHT - FIELD_MARGIN), 3
  )
  pygame.draw.circle(screen, WHITE, (WIDTH // 2, HEIGHT // 2), 70, 3)
  pygame.draw.circle(screen, WHITE, (WIDTH // 2, HEIGHT // 2), 5)

  pygame.draw.rect(
      screen, WHITE, (FIELD_MARGIN, HEIGHT // 2 - 120, 110, 240), 3
  )
  pygame.draw.rect(
      screen, WHITE, (WIDTH - FIELD_MARGIN - 110, HEIGHT // 2 - 120, 110, 240), 3
  )

  left_goal = pygame.Rect(
      FIELD_MARGIN - GOAL_WIDTH, GOAL_TOP, GOAL_WIDTH, GOAL_HEIGHT
  )
  right_goal = pygame.Rect(
      WIDTH - FIELD_MARGIN, GOAL_TOP, GOAL_WIDTH, GOAL_HEIGHT
  )

  for goal in (left_goal, right_goal):
    for gx in range(goal.left, goal.right, 7):
      pygame.draw.line(screen, NET_COLOR, (gx, goal.top), (gx, goal.bottom), 1)
    for gy in range(goal.top, goal.bottom, 7):
      pygame.draw.line(screen, NET_COLOR, (goal.left, gy), (goal.right, gy), 1)
    pygame.draw.rect(screen, WHITE, goal, 4)


p1 = Player(
    220,
    HEIGHT // 2,
    BLUE,
    10,
    {"up": pygame.K_w, "down": pygame.K_s, "left": pygame.K_a, "right": pygame.K_d},
)
p2 = Player(
    WIDTH - 220,
    HEIGHT // 2,
    RED,
    7,
    {
        "up": pygame.K_UP,
        "down": pygame.K_DOWN,
        "left": pygame.K_LEFT,
        "right": pygame.K_RIGHT,
    },
)
ball = Ball()

score_blue = 0
score_red = 0
goal_timer = 0

running = True
while running:
  for event in pygame.event.get():
    if event.type == pygame.QUIT:
      running = False

  keys = pygame.key.get_pressed()

  if goal_timer > 0:
    goal_timer -= 1
    if goal_timer == 0:
      p1.reset()
      p2.reset()
      ball.reset()
  else:
    p1.update(keys)
    p2.update(keys)
    ball.update()
    ball.check_kick(p1)
    ball.check_kick(p2)

    if ball.x < FIELD_MARGIN - 10:
      score_red += 1
      goal_timer = 90
    elif ball.x > WIDTH - FIELD_MARGIN + 10:
      score_blue += 1
      goal_timer = 90

  draw_field()
  p1.draw(screen)
  p2.draw(screen)
  ball.draw(screen)

  score_text = font.render(f"СИНИЕ  {score_blue} : {score_red}  КРАСНЫЕ", True, WHITE)
  screen.blit(score_text, score_text.get_rect(center=(WIDTH // 2, 24)))

  if goal_timer > 0:
    goal_msg = font.render("ГОООЛ!", True, (255, 230, 0))
    screen.blit(goal_msg, goal_msg.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50)))

  pygame.display.flip()
  clock.tick(60)

pygame.quit()










# import math
# import pygame

# pygame.init()
# WIDTH, HEIGHT = 1000, 650
# screen = pygame.display.set_mode((WIDTH, HEIGHT))
# pygame.display.set_caption("2D Гонки на Pygame")
# clock = pygame.time.Clock()

# # Цвета
# GRASS = (34, 130, 34)
# ASPHALT = (55, 58, 64)
# KERB_RED = (210, 40, 40)
# KERB_WHITE = (240, 240, 240)
# WHITE = (255, 255, 255)
# BLACK = (20, 20, 20)
# BLUE = (30, 120, 240)
# RED = (230, 50, 50)
# YELLOW = (255, 215, 0)
# CYAN = (0, 220, 255)

# font = pygame.font.SysFont("Arial", 28, bold=True)
# big_font = pygame.font.SysFont("Arial", 48, bold=True)

# # Геометрия кольцевой трассы (овал)
# CX, CY = WIDTH // 2, HEIGHT // 2
# OUTER_RX, OUTER_RY = 440, 270
# INNER_RX, INNER_RY = 250, 115
# TOTAL_LAPS = 3

# # Чекпоинты для честного подсчёта кругов (в радианах вокруг центра)
# # Старт справа (угол 0), нужно пройти верх, лево, низ, чтобы засчитался круг
# FINISH_X = CX + (OUTER_RX + INNER_RX) // 2


# def is_on_track(x, y):
#   dx = x - CX
#   dy = y - CY
#   outer_val = (dx / OUTER_RX) ** 2 + (dy / OUTER_RY) ** 2
#   inner_val = (dx / INNER_RX) ** 2 + (dy / INNER_RY) ** 2
#   return inner_val >= 1.0 and outer_val <= 1.0


# class Car:

#   def __init__(self, x, y, angle, color, is_bot=False):
#     self.x = float(x)
#     self.y = float(y)
#     self.angle = float(angle)  # В градусах, -90 = вверх
#     self.speed = 0.0
#     self.max_speed = 7.2
#     self.accel = 0.16
#     self.friction = 0.97
#     self.turn_speed = 3.6
#     self.color = color
#     self.is_bot = is_bot

#     # Нитро
#     self.nitro = 100.0
#     self.using_nitro = False

#     # Прогресс кругов
#     self.lap = 1
#     self.checkpoint_passed = False
#     self.finished = False

#     # Параметры бота
#     self.bot_offset = 15 if is_bot else 0

#   def update_player(self, keys):
#     if self.finished:
#       self.speed *= 0.95
#       self.move()
#       return

#     # Газ / тормоз
#     if keys[pygame.K_w] or keys[pygame.K_UP]:
#       self.speed += self.accel
#     if keys[pygame.K_s] or keys[pygame.K_DOWN]:
#       self.speed -= self.accel * 1.2

#     # Нитро (Shift или Пробел)
#     if (keys[pygame.K_LSHIFT] or keys[pygame.K_SPACE]) and self.nitro > 0 and self.speed > 1.0:
#       self.using_nitro = True
#       self.nitro = max(0.0, self.nitro - 0.8)
#       current_max = self.max_speed * 1.38
#       self.speed += self.accel * 1.5
#     else:
#       self.using_nitro = False
#       self.nitro = min(100.0, self.nitro + 0.18)
#       current_max = self.max_speed

#     # Замедление на траве
#     if not is_on_track(self.x, self.y):
#       current_max *= 0.55
#       self.speed *= 0.94

#     self.speed = max(-3.0, min(current_max, self.speed))
#     self.speed *= self.friction

#     # Поворот зависит от скорости (на месте машина не крутится)
#     if abs(self.speed) > 0.2:
#       direction = 1 if self.speed > 0 else -1
#       if keys[pygame.K_a] or keys[pygame.K_LEFT]:
#         self.angle -= self.turn_speed * direction
#       if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
#         self.angle += self.turn_speed * direction

#     self.move()

#   def update_bot(self):
#     if self.finished:
#       self.speed *= 0.95
#       self.move()
#       return

#     # Вычисляем текущий угол бота относительно центра трассы и целевую точку впереди
#     cur_theta = math.atan2(self.y - CY, self.x - CX)
#     target_theta = cur_theta - 0.28  # Движение против часовой стрелки
#     mid_rx = (OUTER_RX + INNER_RX) / 2 + self.bot_offset
#     mid_ry = (OUTER_RY + INNER_RY) / 2 + self.bot_offset

#     tx = CX + math.cos(target_theta) * mid_rx
#     ty = CY + math.sin(target_theta) * mid_ry

#     desired_angle = math.degrees(math.atan2(ty - self.y, tx - self.x))
#     diff = (desired_angle - self.angle + 180) % 360 - 180

#     if diff > 2:
#       self.angle += min(self.turn_speed, diff)
#     elif diff < -2:
#       self.angle -= min(self.turn_speed, -diff)

#     self.speed = min(self.max_speed * 0.93, self.speed + self.accel)
#     self.move()

#   def move(self):
#     rad = math.radians(self.angle)
#     self.x += math.cos(rad) * self.speed
#     self.y += math.sin(rad) * self.speed

#     # Границы экрана
#     self.x = max(25, min(WIDTH - 25, self.x))
#     self.y = max(25, min(HEIGHT - 25, self.y))

#     self.check_lap()

#   def check_lap(self):
#     # Чекпоинт на противоположной стороне трассы (левая часть овала)
#     if self.x < CX - INNER_RX and abs(self.y - CY) < 80:
#       self.checkpoint_passed = True

#     # Пересечение линии старта/финиша (справа от центра, движение вверх)
#     if self.checkpoint_passed and self.x > CX + INNER_RX and self.y < CY:
#       self.checkpoint_passed = False
#       self.lap += 1
#       if self.lap > TOTAL_LAPS:
#         self.lap = TOTAL_LAPS
#         self.finished = True

#   def draw(self, surface):
#     # Создаём поверхность машины, чтобы красиво вращать её
#     car_surf = pygame.Surface((42, 24), pygame.SRCALPHA)

#     # Огонь из выхлопной трубы при нитро
#     if self.using_nitro:
#       pygame.draw.polygon(car_surf, CYAN, [(0, 7), (-12, 12), (0, 17)])

#     # Колёса
#     for wx, wy in [(6, 0), (28, 0), (6, 20), (28, 20)]:
#       pygame.draw.rect(car_surf, BLACK, (wx, wy, 9, 4), border_radius=1)

#     # Кузов
#     pygame.draw.rect(car_surf, self.color, (4, 3, 34, 18), border_radius=5)
#     # Лобовое стекло
#     pygame.draw.rect(car_surf, (180, 230, 255), (22, 5, 8, 14), border_radius=2)
#     # Гоночная полоса
#     pygame.draw.rect(car_surf, WHITE, (6, 10, 14, 4))

#     rotated = pygame.transform.rotate(car_surf, -self.angle)
#     rect = rotated.get_rect(center=(int(self.x), int(self.y)))
#     surface.blit(rotated, rect)


# def check_car_collision(c1, c2):
#   dx = c2.x - c1.x
#   dy = c2.y - c1.y
#   dist = math.hypot(dx, dy)
#   min_dist = 28
#   if 0 < dist < min_dist:
#     nx, ny = dx / dist, dy / dist
#     overlap = (min_dist - dist) / 2
#     c1.x -= nx * overlap
#     c1.y -= ny * overlap
#     c2.x += nx * overlap
#     c2.y += ny * overlap
#     c1.speed *= 0.9
#     c2.speed *= 0.9


# def draw_track():
#   screen.fill(GRASS)

#   # Внешний поребрик и асфальт
#   pygame.draw.ellipse(
#       screen, KERB_RED, (CX - OUTER_RX - 8, CY - OUTER_RY - 8, (OUTER_RX + 8) * 2, (OUTER_RY + 8) * 2)
#   )
#   pygame.draw.ellipse(
#       screen, ASPHALT, (CX - OUTER_RX, CY - OUTER_RY, OUTER_RX * 2, OUTER_RY * 2)
#   )

#   # Пунктирная разметка по центру трассы
#   mid_rx = (OUTER_RX + INNER_RX) // 2
#   mid_ry = (OUTER_RY + INNER_RY) // 2
#   for deg in range(0, 360, 10):
#     r1 = math.radians(deg)
#     r2 = math.radians(deg + 5)
#     p1 = (CX + math.cos(r1) * mid_rx, CY + math.sin(r1) * mid_ry)
#     p2 = (CX + math.cos(r2) * mid_rx, CY + math.sin(r2) * mid_ry)
#     pygame.draw.line(screen, (140, 140, 140), p1, p2, 2)

#   # Внутренний поребрик и газон
#   pygame.draw.ellipse(
#       screen, KERB_WHITE, (CX - INNER_RX - 6, CY - INNER_RY - 6, (INNER_RX + 6) * 2, (INNER_RY + 6) * 2)
#   )
#   pygame.draw.ellipse(
#       screen, GRASS, (CX - INNER_RX, CY - INNER_RY, INNER_RX * 2, INNER_RY * 2)
#   )

#   # Линия старт/финиш (шашечки)
#   start_x = CX + INNER_RX
#   track_w = OUTER_RX - INNER_RX
#   square = 12
#   for col in range(track_w // square):
#     for row in range(2):
#       color = WHITE if (col + row) % 2 == 0 else BLACK
#       pygame.draw.rect(
#           screen, color, (start_x + col * square, CY + row * square, square, square)
#       )


# def reset_race():
#   p = Car(CX + 325, CY + 45, -90, BLUE, is_bot=False)
#   b = Car(CX + 370, CY + 45, -90, RED, is_bot=True)
#   return p, b


# player, bot = reset_race()
# winner_text = ""

# running = True
# while running:
#   for event in pygame.event.get():
#     if event.type == pygame.QUIT:
#       running = False
#     if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
#       player, bot = reset_race()
#       winner_text = ""

#   keys = pygame.key.get_pressed()

#   player.update_player(keys)
#   bot.update_bot()
#   check_car_collision(player, bot)

#   if not winner_text:
#     if player.finished:
#       winner_text = "ПОБЕДА! ТЫ ПЕРВЫЙ!"
#     elif bot.finished:
#       winner_text = "БОТ ПРИШЁЛ ПЕРВЫМ!"

#   draw_track()
#   bot.draw(screen)
#   player.draw(screen)

#   # Интерфейс (HUD)
#   lap_surf = font.render(f"КРУГ: {player.lap} / {TOTAL_LAPS}", True, WHITE)
#   screen.blit(lap_surf, (25, 18))

#   speed_kmh = int(abs(player.speed) * 28)
#   speed_surf = font.render(f"СКОРОСТЬ: {speed_kmh} км/ч", True, WHITE)
#   screen.blit(speed_surf, (WIDTH - 290, 18))

#   # Полоска нитро
#   pygame.draw.rect(screen, BLACK, (25, 56, 184, 18), border_radius=4)
#   pygame.draw.rect(screen, CYAN, (27, 58, int(player.nitro * 1.8), 14), border_radius=3)
#   nitro_label = pygame.font.SysFont("Arial", 13, bold=True).render("NITRO (Shift / Space)", True, WHITE)
#   screen.blit(nitro_label, (218, 57))

#   if winner_text:
#     win_surf = big_font.render(winner_text, True, YELLOW)
#     restart_surf = font.render("Нажми R, чтобы начать заново", True, WHITE)
#     screen.blit(win_surf, win_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20)))
#     screen.blit(restart_surf, restart_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 30)))

#   pygame.display.flip()
#   clock.tick(60)

# pygame.quit()
