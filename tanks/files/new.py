# -*- coding: utf-8 -*-
import math, random, time, pygame
from paths import image_path, font_path
from server import GameServer
from network import TCP_PORT

players = {}
field = []
ammo_positions = []
server = None
host_name = ""
host_color = "red"
host_join_code = ""
host_port = TCP_PORT

pygame.init()
screen = pygame.display.set_mode((0, 0))
running = True
fps = 60
width, height = screen.get_size()
frames = 0
color = 0
colors = ["red", "orange", "yellow", "green", "blue", "purple", "pink"]
font = pygame.font.Font(font_path(), 20)
small_font = pygame.font.Font(font_path(), 12)
title_font = pygame.font.Font(font_path(), 26)
images = {}

for number in range(1, 4):
    image = pygame.image.load(image_path("tread" + str(number) + ".png")).convert_alpha()
    images["tread" + str(number)] = pygame.transform.scale(image, (80, 80))

for color_name in colors:
    image = pygame.image.load(image_path(color_name + "body.png")).convert_alpha()
    images[color_name] = pygame.transform.scale(image, (106, 160))

left = pygame.transform.scale(pygame.image.load(image_path("left.png")).convert_alpha(), (80, 80))
right = pygame.transform.scale(pygame.image.load(image_path("right.png")).convert_alpha(), (80, 80))
play = pygame.transform.scale(pygame.image.load(image_path("play.png")).convert_alpha(), (90, 80))
username_rect = pygame.Rect((width // 2) - 205, (height // 2) + 170, 410, 30)
timer_rect = pygame.Rect((width // 2) - 205, (height // 2) + 260, 410, 30)
text = "PLAYER" + str(random.randint(1111, 9999))
timer_text = "10"
active = "username"
status = ""
page = 0
scrap_factor = 1.0
ammo_factor = 1.0
health_factor = 1.0
max_players = 8
slider_width = 520
slider_x = width // 2 - slider_width // 2


def factor_from_x(x):
    ratio = max(0.0, min(1.0, (x - slider_x) / slider_width))
    return round((0.1 + ratio * 4.9) * 10) / 10


def factor_x(value):
    return slider_x + int(((value - 0.1) / 4.9) * slider_width)


def players_from_x(x):
    ratio = max(0.0, min(1.0, (x - slider_x) / slider_width))
    index = round(ratio * 7)
    return 2 + index * 2


def players_x(value):
    return slider_x + int(((value - 2) / 14) * slider_width)


def map_size_for(value):
    extra_pairs = (value - 2) // 2
    return max(20, round(20 * math.sqrt(1 + 0.25 * extra_pairs)))


def draw_slider(label, value_text, y, knob_x):
    label_surface = font.render(label, True, (255, 255, 255))
    screen.blit(label_surface, (slider_x, y - 48))
    value_surface = font.render(value_text, True, (255, 220, 120))
    screen.blit(value_surface, value_surface.get_rect(topright=(slider_x + slider_width, y - 48)))
    pygame.draw.line(screen, (130, 130, 130), (slider_x, y), (slider_x + slider_width, y), 8)
    pygame.draw.circle(screen, (255, 255, 255), (knob_x, y), 14)


while running:
    clicked = False
    held = pygame.mouse.get_pressed()[0]

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            clicked = True

            if page == 0:
                if username_rect.collidepoint(event.pos):
                    active = "username"
                elif timer_rect.collidepoint(event.pos):
                    active = "timer"
                else:
                    active = None

        if event.type == pygame.KEYDOWN and page == 0:
            if active == "username":
                if event.key == pygame.K_BACKSPACE:
                    text = text[:-1]
                elif event.key != pygame.K_RETURN and len(text) < 20 and event.unicode.isprintable():
                    text += event.unicode
            elif active == "timer":
                if event.key == pygame.K_BACKSPACE:
                    timer_text = timer_text[:-1]
                elif event.key != pygame.K_RETURN and event.unicode.isdigit() and len(timer_text) < 3:
                    timer_text += event.unicode

    screen.fill((50, 50, 50))
    x, y = pygame.mouse.get_pos()

    if page == 0:
        tread_name = "tread" + str(round(frames / 20) % 3 + 1)
        screen.blit(images[tread_name], ((width // 2) - 40, (height // 2) - 40))

        left_rect = pygame.Rect((width // 2) - 180, (height // 2) - 40, 80, 80)
        right_rect = pygame.Rect((width // 2) + 100, (height // 2) - 40, 80, 80)
        play_rect = pygame.Rect((width // 2) - 45, (height // 2) + 340, 90, 80)
        screen.blit(left, left_rect)
        screen.blit(right, right_rect)
        screen.blit(play, play_rect)

        pygame.draw.rect(screen, (255, 255, 255) if active == "username" else (150, 150, 150), username_rect, 2)
        pygame.draw.rect(screen, (255, 255, 255) if active == "timer" else (150, 150, 150), timer_rect, 2)
        screen.blit(font.render(text, True, (255, 255, 255)), (username_rect.x + 5, username_rect.y + 5))
        timer_surface = font.render(timer_text or "0", True, (255, 255, 255))
        screen.blit(timer_surface, timer_surface.get_rect(center=timer_rect.center))
        nickname_label = font.render("Enter Nickname", True, (255, 255, 255))
        minutes_label = font.render("Match Minutes", True, (255, 255, 255))
        screen.blit(nickname_label, nickname_label.get_rect(center=(width // 2, username_rect.y - 30)))
        screen.blit(minutes_label, minutes_label.get_rect(center=(width // 2, timer_rect.y - 30)))

        join_text = "JOIN CODE: " + (host_join_code or "------")
        join_surface = font.render(join_text, True, (255, 255, 255))
        screen.blit(join_surface, join_surface.get_rect(center=(width // 2, timer_rect.y + 60)))

        if clicked:
            if left_rect.collidepoint(x, y):
                color = (color - 1) % 7
            elif right_rect.collidepoint(x, y):
                color = (color + 1) % 7
            elif play_rect.collidepoint(x, y):
                minutes = int(timer_text or 0)

                if minutes < 1 or minutes > 120:
                    status = "CHOOSE 1-120 MINUTES"
                else:
                    page = 1
                    status = ""

        body = images[colors[color]]
        screen.blit(body, body.get_rect(center=(width // 2, height // 2)))

        if status:
            status_surface = small_font.render(status, True, (255, 180, 120))
            screen.blit(status_surface, status_surface.get_rect(center=(width // 2, height // 2 + 445)))
    else:
        title = title_font.render("GAME SETTINGS", True, (255, 255, 255))
        screen.blit(title, title.get_rect(center=(width // 2, 110)))
        subtitle = small_font.render("1.0x = normal. Spawn sliders multiply the normal player-scaled rates.", True, (190, 190, 190))
        screen.blit(subtitle, subtitle.get_rect(center=(width // 2, 155)))

        scrap_y = 260
        ammo_y = 380
        health_y = 500
        players_y = 620
        draw_slider("SCRAP SPAWN", f"{scrap_factor:.1f}x", scrap_y, factor_x(scrap_factor))
        draw_slider("AMMO SPAWN", f"{ammo_factor:.1f}x", ammo_y, factor_x(ammo_factor))
        draw_slider("HEALTH SPAWN", f"{health_factor:.1f}x", health_y, factor_x(health_factor))
        draw_slider("MAX PLAYERS", str(max_players), players_y, players_x(max_players))
        map_text = small_font.render("MAP: " + str(map_size_for(max_players)) + " x " + str(map_size_for(max_players)) + "  |  ammo gets +0.5x player scaling", True, (200, 200, 200))
        screen.blit(map_text, map_text.get_rect(center=(width // 2, players_y + 55)))

        if held:
            if abs(y - scrap_y) <= 28 and slider_x - 15 <= x <= slider_x + slider_width + 15:
                scrap_factor = factor_from_x(x)
            elif abs(y - ammo_y) <= 28 and slider_x - 15 <= x <= slider_x + slider_width + 15:
                ammo_factor = factor_from_x(x)
            elif abs(y - health_y) <= 28 and slider_x - 15 <= x <= slider_x + slider_width + 15:
                health_factor = factor_from_x(x)
            elif abs(y - players_y) <= 28 and slider_x - 15 <= x <= slider_x + slider_width + 15:
                max_players = players_from_x(x)

        back_rect = pygame.Rect(width // 2 - 220, height - 155, 160, 55)
        start_rect = pygame.Rect(width // 2 + 60, height - 155, 160, 55)
        pygame.draw.rect(screen, (90, 90, 90), back_rect)
        pygame.draw.rect(screen, (90, 90, 90), start_rect)
        pygame.draw.rect(screen, (220, 220, 220), back_rect, 2)
        pygame.draw.rect(screen, (220, 220, 220), start_rect, 2)
        back_text = font.render("BACK", True, (255, 255, 255))
        start_text = font.render("START", True, (255, 255, 255))
        screen.blit(back_text, back_text.get_rect(center=back_rect.center))
        screen.blit(start_text, start_text.get_rect(center=start_rect.center))

        if clicked and back_rect.collidepoint(x, y):
            page = 0
        elif clicked and start_rect.collidepoint(x, y):
            minutes = int(timer_text or 10)
            server = GameServer(match_minutes=minutes, scrap_spawn_factor=scrap_factor, ammo_spawn_factor=ammo_factor, health_spawn_factor=health_factor, max_players=max_players)
            server.start()
            time.sleep(0.2)
            host_name = text or "PLAYER"
            host_color = colors[color]
            host_join_code = server.join_code
            field = server.field
            ammo_positions = server.ammo_positions
            running = False
            import play_host

    pygame.display.flip()
    frames += 1
    time.sleep(1 / fps)
