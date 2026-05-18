import pygame
import sys
import math
import random

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tag Game")
clock = pygame.time.Clock()

pygame.mouse.set_visible(True)

font = pygame.font.SysFont("Arial", 26, bold=True)
final_font = pygame.font.SysFont("Arial", 50, bold=True)

BOX_SIZE = 35
BASE_RED_SPEED = 5
BASE_BLUE_SPEED = 5
COOLDOWN_DURATION = 1500
TOTAL_GAME_TIME = 60000
WALL_CHANGE_INTERVAL = 12000


def reset_game():
    global red_x, red_y, blue_x, blue_y
    global red_speed, blue_speed
    global red_boost_timer, blue_boost_timer, red_slow_timer, blue_slow_timer
    global red_is_hunter, red_score, blue_score, cooldown_time
    global game_over, obstacles, wall_timer, boost_rect, boost_spawn_timer, BOOST_SPAWN_INTERVAL, time_left

    red_x, red_y = 60, 60
    blue_x, blue_y = WIDTH - 110, HEIGHT - 110

    red_speed = BASE_RED_SPEED
    blue_speed = BASE_BLUE_SPEED

    red_boost_timer = 0
    blue_boost_timer = 0
    red_slow_timer = 0
    blue_slow_timer = 0

    red_is_hunter = random.choice([True, False])
    red_score = 0
    blue_score = 0
    cooldown_time = 0
    game_over = False

    wall_timer = 0
    boost_rect = None
    boost_spawn_timer = 0
    BOOST_SPAWN_INTERVAL = random.randint(7000, 10000)
    time_left = TOTAL_GAME_TIME


def generate_random_walls(r_x, r_y, b_x, b_y):
    new_walls = []
    r_rect = pygame.Rect(r_x, r_y, BOX_SIZE, BOX_SIZE)
    b_rect = pygame.Rect(b_x, b_y, BOX_SIZE, BOX_SIZE)

    attempts = 0
    while len(new_walls) < 4 and attempts < 100:
        attempts += 1
        if random.choice([0, 1]) == 0:
            w, h = random.randint(100, 200), 40
        else:
            w, h = 40, random.randint(100, 200)

        x = random.randint(50, WIDTH - 50 - w)
        y = random.randint(50, HEIGHT - 50 - h)
        candidate_rect = pygame.Rect(x, y, w, h)

        if not candidate_rect.colliderect(r_rect) and not candidate_rect.colliderect(b_rect):
            if not any(candidate_rect.colliderect(w) for w in new_walls):
                new_walls.append(candidate_rect)

    return new_walls


def check_obstacle_collision(player_rect, old_x, old_y, is_red):
    global red_slow_timer, blue_slow_timer
    for obs in obstacles:
        if player_rect.colliderect(obs):
            if is_red:
                red_slow_timer = 1500
            else:
                blue_slow_timer = 1500
            return old_x, old_y
    return player_rect.x, player_rect.y


reset_game()
obstacles = generate_random_walls(red_x, red_y, blue_x, blue_y)
restart_btn_rect = pygame.Rect(WIDTH // 2 - 120, HEIGHT // 2 + 90, 240, 50)

while True:
    dt = clock.tick(60)
    mouse_x, mouse_y = pygame.mouse.get_pos()

    mouse_clicked = False
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_clicked = True

    if not game_over:
        time_left -= dt
        if time_left <= 0:
            time_left = 0
            game_over = True

        if cooldown_time > 0:
            cooldown_time -= dt

        wall_timer += dt
        if wall_timer >= WALL_CHANGE_INTERVAL:
            obstacles = generate_random_walls(red_x, red_y, blue_x, blue_y)
            wall_timer = 0

        if boost_rect is None:
            boost_spawn_timer += dt
            if boost_spawn_timer >= BOOST_SPAWN_INTERVAL:
                bx = random.randint(50, WIDTH - 80)
                by = random.randint(50, HEIGHT - 80)
                boost_rect = pygame.Rect(bx, by, 30, 30)
                boost_spawn_timer = 0
                BOOST_SPAWN_INTERVAL = random.randint(7000, 10000)

        if red_boost_timer > 0:
            red_boost_timer -= dt
            current_red_speed = BASE_RED_SPEED + 3
        elif red_slow_timer > 0:
            red_slow_timer -= dt
            current_red_speed = BASE_RED_SPEED // 2
        else:
            current_red_speed = BASE_RED_SPEED

        if blue_boost_timer > 0:
            blue_boost_timer -= dt
            current_blue_speed = BASE_BLUE_SPEED + 3
        elif blue_slow_timer > 0:
            blue_slow_timer -= dt
            current_blue_speed = BASE_BLUE_SPEED // 2
        else:
            current_blue_speed = BASE_BLUE_SPEED

        old_red_x, old_red_y = red_x, red_y
        old_blue_x, old_blue_y = blue_x, blue_y

        keys = pygame.key.get_pressed()

        if keys[pygame.K_a]: red_x -= current_red_speed
        if keys[pygame.K_d]: red_x += current_red_speed
        if keys[pygame.K_w]: red_y -= current_red_speed
        if keys[pygame.K_s]: red_y += current_red_speed

        red_x = max(0, min(red_x, WIDTH - BOX_SIZE))
        red_y = max(0, min(red_y, HEIGHT - BOX_SIZE))
        red_rect = pygame.Rect(red_x, red_y, BOX_SIZE, BOX_SIZE)
        red_x, red_y = check_obstacle_collision(red_rect, old_red_x, old_red_y, is_red=True)

        blue_center_x = blue_x + BOX_SIZE // 2
        blue_center_y = blue_y + BOX_SIZE // 2
        dx = mouse_x - blue_center_x
        dy = mouse_y - blue_center_y
        distance = math.hypot(dx, dy)

        if distance > 2:
            step = min(current_blue_speed, distance)
            blue_x += (dx / distance) * step
            blue_y += (dy / distance) * step

        blue_x = max(0, min(blue_x, WIDTH - BOX_SIZE))
        blue_y = max(0, min(blue_y, HEIGHT - BOX_SIZE))
        blue_rect = pygame.Rect(blue_x, blue_y, BOX_SIZE, BOX_SIZE)
        blue_x, blue_y = check_obstacle_collision(blue_rect, old_blue_x, old_blue_y, is_red=False)

        red_rect = pygame.Rect(red_x, red_y, BOX_SIZE, BOX_SIZE)
        blue_rect = pygame.Rect(blue_x, blue_y, BOX_SIZE, BOX_SIZE)

        if boost_rect is not None:
            if red_rect.colliderect(boost_rect):
                red_boost_timer = 3000
                red_slow_timer = 0
                boost_rect = None
            elif blue_rect.colliderect(boost_rect):
                blue_boost_timer = 3000
                blue_slow_timer = 0
                boost_rect = None

        if red_rect.colliderect(blue_rect) and cooldown_time <= 0:
            if red_is_hunter:
                blue_score += 1
            else:
                red_score += 1
            red_is_hunter = not red_is_hunter
            cooldown_time = COOLDOWN_DURATION

    screen.fill((25, 25, 25))

    for obs in obstacles:
        pygame.draw.rect(screen, (60, 60, 65), obs, border_radius=6)

    if boost_rect is not None and not game_over:
        pygame.draw.circle(screen, (46, 204, 113), boost_rect.center, 15)
        pygame.draw.circle(screen, (255, 255, 255), boost_rect.center, 6)

    pygame.draw.rect(screen, (255, 50, 50), (red_x, red_y, BOX_SIZE, BOX_SIZE), border_radius=8)
    if red_is_hunter and not game_over:
        hunter_color = (150, 150, 150) if cooldown_time > 0 else (255, 255, 255)
        pygame.draw.rect(screen, hunter_color, (red_x - 4, red_y - 4, BOX_SIZE + 8, BOX_SIZE + 8), width=3,
                         border_radius=10)

    pygame.draw.rect(screen, (50, 150, 255), (blue_x, blue_y, BOX_SIZE, BOX_SIZE), border_radius=8)
    if not red_is_hunter and not game_over:
        hunter_color = (150, 150, 150) if cooldown_time > 0 else (255, 255, 255)
        pygame.draw.rect(screen, hunter_color, (blue_x - 4, blue_y - 4, BOX_SIZE + 8, BOX_SIZE + 8), width=3,
                         border_radius=10)

    seconds_left = int(math.ceil(time_left / 1000))
    info_text = font.render(f"Красный: {red_score}   |   Время: {seconds_left}с   |   Синий: {blue_score}", True,
                            (200, 200, 200))
    screen.blit(info_text, (WIDTH // 2 - info_text.get_width() // 2, 20))

    if game_over:
        if red_score > blue_score:
            winner_text = "Победил Красный!"
            winner_color = (255, 50, 50)
        elif blue_score > red_score:
            winner_text = "Победил Синий!"
            winner_color = (50, 150, 255)
        else:
            winner_text = "Ничья по очкам!"
            winner_color = (200, 200, 200)

        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))

        over_render = final_font.render("ВРЕМЯ ИСТЕКЛО!", True, (255, 255, 255))
        win_render = final_font.render(winner_text, True, winner_color)

        screen.blit(over_render, (WIDTH // 2 - over_render.get_width() // 2, HEIGHT // 2 - 80))
        screen.blit(win_render, (WIDTH // 2 - win_render.get_width() // 2, HEIGHT // 2 - 10))

        button_color = (46, 204, 113) if restart_btn_rect.collidepoint(mouse_x, mouse_y) else (39, 174, 96)
        pygame.draw.rect(screen, button_color, restart_btn_rect, border_radius=10)

        btn_text = font.render("Играть снова", True, (255, 255, 255))
        screen.blit(btn_text, (restart_btn_rect.centerx - btn_text.get_width() // 2,
                               restart_btn_rect.centery - btn_text.get_height() // 2))

        if mouse_clicked and restart_btn_rect.collidepoint(mouse_x, mouse_y):
            reset_game()
            obstacles = generate_random_walls(red_x, red_y, blue_x, blue_y)

    pygame.display.flip()
