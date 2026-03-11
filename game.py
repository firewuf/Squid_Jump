import pygame

pygame.init()
import sprites_and_images as sai
import random

SCREEN_WIDTH = 500
SCREEN_HEIGHT = 550
FPS = 60

# Physics
GRAVITY = 0.5
JUMP_STRENGTH = -13
PLAYER_SPEED = 6
PLATFORM_WIDTH = 90
PLATFORM_HEIGHT = 24
COYOTE_TIME = 6  # frames to allow jump after leaving platform


def run_game():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Squid Jump")
    clock = pygame.time.Clock()

    font = pygame.font.Font(None, 36)
    title_font = pygame.font.Font(None, 56)

    if not show_title_screen(screen, clock, font, title_font):
        pygame.quit()
        return

    while True:
        result = play_round(screen, clock, font)
        if result == "quit":
            break
        show_game_over(screen, clock, font, result)

    pygame.quit()


def play_round(screen, clock, font):
    background = sai.Background(SCREEN_WIDTH, SCREEN_HEIGHT).get_background()

    # Player
    player = sai.Squid()
    player_surf = pygame.transform.scale(player.get_resting_state(), (36, 36))
    player_rect = player_surf.get_rect(midbottom=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 60))
    player_vel_y = 0
    player_vel_x = 0
    coyote_counter = 0

    # Platforms - infinite scroll
    platforms = []
    highest_y = SCREEN_HEIGHT
    for _ in range(12):
        highest_y = add_platform(platforms, highest_y)

    score = 0
    max_height_reached = player_rect.bottom

    run = True
    while run:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if coyote_counter > 0 or any(player_rect.colliderect(p) for p in platforms):
                        player_vel_y = JUMP_STRENGTH
                        coyote_counter = 0

        # Input
        keys = pygame.key.get_pressed()
        player_vel_x = (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * PLAYER_SPEED

        # Physics
        player_vel_y += GRAVITY
        player_rect.x += player_vel_x
        player_rect.y += int(player_vel_y)

        # Platform collision
        on_platform = False
        for p in platforms:
            if player_rect.colliderect(p):
                if player_vel_y > 0 and player_rect.bottom - player_vel_y <= p.top + 4:
                    player_rect.bottom = p.top
                    player_vel_y = 0
                    coyote_counter = COYOTE_TIME
                    on_platform = True
                elif player_vel_y < 0 and player_rect.top - player_vel_y >= p.bottom - 4:
                    player_rect.top = p.bottom
                    player_vel_y = 0

        if not on_platform and coyote_counter > 0:
            coyote_counter -= 1

        # Bounds
        player_rect.left = max(0, player_rect.left)
        player_rect.right = min(SCREEN_WIDTH, player_rect.right)

        # Score - based on height reached
        if player_rect.bottom < max_height_reached:
            max_height_reached = player_rect.bottom
            score = max(score, int((SCREEN_HEIGHT - max_height_reached) / 5))

        # Add new platforms as we go up
        while highest_y > -100:
            highest_y = add_platform(platforms, highest_y)

        # Remove platforms below screen
        platforms = [p for p in platforms if p.top < SCREEN_HEIGHT + 50]

        # Game over
        if player_rect.top > SCREEN_HEIGHT:
            return score

        draw_game(screen, background, player_surf, player_rect, platforms, score, font)
        clock.tick(FPS)

    return "quit"


def add_platform(platforms: list, highest_y: int) -> int:
    y = highest_y - random.randint(70, 120)
    x = random.randint(30, SCREEN_WIDTH - PLATFORM_WIDTH - 30)
    platforms.append(pygame.Rect(x, y, PLATFORM_WIDTH, PLATFORM_HEIGHT))
    return y


def draw_game(screen, background, player_surf, player_rect, platforms, score, font):
    screen.blit(background, (0, 0))

    # Platforms - gradient style
    for p in platforms:
        pygame.draw.rect(screen, (70, 130, 180), p)
        pygame.draw.rect(screen, (100, 160, 210), p.inflate(-6, -6))
        pygame.draw.rect(screen, (40, 90, 130), p, 2)

    screen.blit(player_surf, player_rect)

    # Score
    score_text = font.render(f"Score: {score}", True, (255, 255, 255))
    score_text.set_alpha(200)
    screen.blit(score_text, (10, 10))

    pygame.display.flip()


def show_game_over(screen, clock, font, score):
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    overlay.set_alpha(180)
    overlay.fill((0, 0, 0))
    screen.blit(overlay, (0, 0))

    title = font.render("Game Over!", True, (255, 100, 100))
    score_text = font.render(f"Score: {score}", True, (255, 255, 255))
    restart = font.render("Press SPACE to play again", True, (200, 200, 200))
    quit_text = font.render("Press ESC to quit", True, (180, 180, 180))

    screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 180))
    screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 230))
    screen.blit(restart, (SCREEN_WIDTH // 2 - restart.get_width() // 2, 300))
    screen.blit(quit_text, (SCREEN_WIDTH // 2 - quit_text.get_width() // 2, 340))
    pygame.display.flip()

    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    waiting = False
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    exit()
        clock.tick(FPS)


def show_title_screen(screen, clock, font, title_font):
    background = sai.Background(SCREEN_WIDTH, SCREEN_HEIGHT).get_background()
    screen.blit(background, (0, 0))

    title = title_font.render("SQUID JUMP", True, (255, 255, 255))
    title.set_alpha(255)
    screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 150))

    inst = font.render("Arrow keys: Move | Space: Jump", True, (200, 200, 200))
    screen.blit(inst, (SCREEN_WIDTH // 2 - inst.get_width() // 2, 280))
    start = font.render("Press SPACE to start", True, (200, 255, 200))
    screen.blit(start, (SCREEN_WIDTH // 2 - start.get_width() // 2, 350))
    pygame.display.flip()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                return True
        clock.tick(FPS)


if __name__ == "__main__":
    run_game()
