# ochi_88/main.py
import pygame
import random

WIDTH, HEIGHT = 320, 640
FPS = 60

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("落ち物キャッチ")

def get_font(size):
    for name in ["meiryo", "Meiryo UI", "msgothic", "Yu Gothic UI", None]:
        try:
            return pygame.font.SysFont(name, size)
        except Exception:
            continue
    return pygame.font.SysFont(None, size)

font_s = get_font(18)
font_m = get_font(22)
font_l = get_font(40)

clock = pygame.time.Clock()

BG_TOP = (246, 250, 255)
BG_BOTTOM = (220, 234, 252)
BALL_COLOR = (255, 168, 196)
HILITE = (255, 220, 236)
TEXT = (40, 60, 80)

BALL_R = 34
SPEED_MIN = 16.0  # さらに少し速く
SPEED_MAX = 28.0
SPAWN_DELAY_MIN = 0.7
SPAWN_DELAY_MAX = 2.3
MARGIN_X = 26
LIFE_MAX = 2

STATE_PLAY = 0
STATE_OVER = 1

def draw_bg():
    for y in range(HEIGHT):
        t = y / (HEIGHT - 1)
        r = int(BG_TOP[0] * (1 - t) + BG_BOTTOM[0] * t)
        g = int(BG_TOP[1] * (1 - t) + BG_BOTTOM[1] * t)
        b = int(BG_TOP[2] * (1 - t) + BG_BOTTOM[2] * t)
        pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))

def now_ms():
    return pygame.time.get_ticks()

def reset_game(keep_best=0):
    return {
        "state": STATE_PLAY,
        "score": 0,
        "life": LIFE_MAX,
        "best": keep_best,
        "ball_active": False,
        "bx": 0.0,
        "by": 0.0,
        "vy": 0.0,
        "next_spawn": now_ms() + int(random.uniform(SPAWN_DELAY_MIN, SPAWN_DELAY_MAX) * 1000),
    }

game = reset_game()

running = True
while running:
    dt = clock.tick(FPS)
    t = now_ms()

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False
        elif e.type == pygame.KEYDOWN and e.key == pygame.K_r:
            game = reset_game(keep_best=max(game["best"], game["score"]))
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and game["state"] == STATE_PLAY:
            if game["ball_active"]:
                mx, my = e.pos
                if (mx - game["bx"])**2 + (my - game["by"])**2 <= BALL_R**2:
                    game["score"] += 1
                    game["ball_active"] = False
                    game["next_spawn"] = t + int(random.uniform(SPAWN_DELAY_MIN, SPAWN_DELAY_MAX) * 1000)

    draw_bg()

    if game["state"] == STATE_PLAY:
        # 出現管理
        if not game["ball_active"] and t >= game["next_spawn"]:
            game["ball_active"] = True
            game["bx"] = random.randint(MARGIN_X, WIDTH - MARGIN_X)
            game["by"] = -BALL_R - 6
            spd = min(SPEED_MIN + game["score"] * 0.4, SPEED_MAX)
            game["vy"] = spd

        # 落下処理
        if game["ball_active"]:
            game["by"] += game["vy"]
            pygame.draw.circle(screen, BALL_COLOR, (int(game["bx"]), int(game["by"])), BALL_R)
            pygame.draw.circle(
                screen, HILITE,
                (int(game["bx"] - BALL_R * 0.35), int(game["by"] - BALL_R * 0.35)),
                max(5, int(BALL_R * 0.28))
            )

            if game["by"] - BALL_R > HEIGHT:
                game["life"] -= 1
                game["ball_active"] = False
                game["next_spawn"] = t + int(random.uniform(SPAWN_DELAY_MIN, SPAWN_DELAY_MAX) * 1000)
                if game["life"] <= 0:
                    game["state"] = STATE_OVER
                    game["best"] = max(game["best"], game["score"])

        # スコアと残り回数のみ表示
        info = f"スコア {game['score']}   残り {game['life']}"
        screen.blit(font_s.render(info, True, TEXT), (10, 8))

    else:
        msg = font_l.render("ゲームオーバー", True, TEXT)
        screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2 - 110))
        sc = font_m.render(f"スコア {game['score']}   ベスト {game['best']}", True, TEXT)
        screen.blit(sc, (WIDTH//2 - sc.get_width()//2, HEIGHT//2 - 30))
        tip = font_m.render("Rでリスタート", True, TEXT)
        screen.blit(tip, (WIDTH//2 - tip.get_width()//2, HEIGHT//2 + 25))

    pygame.display.flip()

pygame.quit()
