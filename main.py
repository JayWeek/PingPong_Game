import pygame
import sys

# 1. Initialize Pygame & Audio Mixer
pygame.init()
pygame.mixer.init()

# 2. Window Configurations
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Custom Ping Pong")

# 3. Colors (RGB format)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (150, 150, 150)

# 4. Game Clock
clock = pygame.time.Clock()

# --- LOAD SOUND EFFECTS ---
try:
    point_sound = pygame.mixer.Sound("point.wav")
    point_sound.set_volume(0.3)  # Reduces volume to 30% to prevent piercing
except pygame.error:
    print("Warning: point.wav file not found.")
    point_sound = None

try:
    game_over_sound = pygame.mixer.Sound("game-over.wav")
    game_over_sound.set_volume(0.6)  # Balanced volume for the game over theme
except pygame.error:
    print("Warning: game-over.wav file not found.")
    game_over_sound = None

# Define Game Objects
paddle_width = 15
paddle_height = 100

player_paddle = pygame.Rect(50, SCREEN_HEIGHT // 2 - paddle_height // 2, paddle_width, paddle_height)
opponent_paddle = pygame.Rect(SCREEN_WIDTH - 50 - paddle_width, SCREEN_HEIGHT // 2 - paddle_height // 2, paddle_width, paddle_height)
ball = pygame.Rect(SCREEN_WIDTH // 2 - 15, SCREEN_HEIGHT // 2 - 15, 30, 30)

# Movement Variables
player_speed = 0
opponent_speed_y = 0  # Used only in 2-player mode
paddle_move_speed = 6
ball_speed_x = 5
ball_speed_y = 5
ai_speed = 5          # Used only in 1-player mode

# Score & Font Variables
player_score = 0
opponent_score = 0
game_font = pygame.font.SysFont(None, 60)
menu_font = pygame.font.SysFont(None, 40)

# Game States
game_state = "MENU"
number_of_players = 1
winning_score = 3  
winner_text = ""


def reset_ball():
    global ball_speed_x, ball_speed_y
    ball.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
    ball_speed_x *= -1


# Main Game Loop
while True:
    # ==================== STATE: MENU ====================
    if game_state == "MENU":
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    number_of_players = 1
                    game_state = "SCORE_LIMIT_MENU"
                if event.key == pygame.K_2:
                    number_of_players = 2
                    game_state = "SCORE_LIMIT_MENU"

        # Draw Menu Screen
        screen.fill(BLACK)
        title_text = game_font.render("CLASSIC PING PONG", True, WHITE)
        choice1_text = menu_font.render("Press 1: Single Player (vs AI)", True, WHITE)
        choice2_text = menu_font.render("Press 2: Two Players (Local)", True, WHITE)
        controls_text = menu_font.render("P1: W/S Keys  |  P2: Arrow Keys", True, GRAY)

        screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 150))
        screen.blit(choice1_text, (SCREEN_WIDTH // 2 - choice1_text.get_width() // 2, 280))
        screen.blit(choice2_text, (SCREEN_WIDTH // 2 - choice2_text.get_width() // 2, 340))
        screen.blit(controls_text, (SCREEN_WIDTH // 2 - controls_text.get_width() // 2, 450))

    # ==================== STATE: SCORE_LIMIT_MENU ====================
    elif game_state == "SCORE_LIMIT_MENU":
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if pygame.K_1 <= event.key <= pygame.K_9:
                    winning_score = event.key - pygame.K_0  
                    
                    # Reset game details before starting
                    player_score = 0
                    opponent_score = 0
                    player_paddle.y = SCREEN_HEIGHT // 2 - paddle_height // 2
                    opponent_paddle.y = SCREEN_HEIGHT // 2 - paddle_height // 2
                    ball.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
                    
                    game_state = "GAME"

        # Draw Score Limit Selection Screen
        screen.fill(BLACK)
        score_title = game_font.render("CHOOSE WINNING SCORE", True, WHITE)
        score_instruction = menu_font.render("Press any number key (1 - 9) to set limit", True, WHITE)
        score_tip = menu_font.render("First to reach that score wins the match!", True, GRAY)

        screen.blit(score_title, (SCREEN_WIDTH // 2 - score_title.get_width() // 2, 180))
        screen.blit(score_instruction, (SCREEN_WIDTH // 2 - score_instruction.get_width() // 2, 300))
        screen.blit(score_tip, (SCREEN_WIDTH // 2 - score_tip.get_width() // 2, 380))

    # ==================== STATE: GAME ====================
    elif game_state == "GAME":
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w:
                    player_speed = -paddle_move_speed
                if event.key == pygame.K_s:
                    player_speed = paddle_move_speed
                
                if number_of_players == 2:
                    if event.key == pygame.K_UP:
                        opponent_speed_y = -paddle_move_speed
                    if event.key == pygame.K_DOWN:
                        opponent_speed_y = paddle_move_speed

            if event.type == pygame.KEYUP:
                if event.key == pygame.K_w or event.key == pygame.K_s:
                    player_speed = 0
                
                if number_of_players == 2:
                    if event.key == pygame.K_UP or event.key == pygame.K_DOWN:
                        opponent_speed_y = 0

        # Update Player Paddle Position
        player_paddle.y += player_speed
        if player_paddle.top < 0:
            player_paddle.top = 0
        if player_paddle.bottom > SCREEN_HEIGHT:
            player_paddle.bottom = SCREEN_HEIGHT

        # Update Opponent Paddle Position
        if number_of_players == 1:
            if opponent_paddle.centery < ball.y:
                opponent_paddle.y += ai_speed
            elif opponent_paddle.centery > ball.y:
                opponent_paddle.y -= ai_speed
        else:
            opponent_paddle.y += opponent_speed_y

        if opponent_paddle.top < 0:
            opponent_paddle.top = 0
        if opponent_paddle.bottom > SCREEN_HEIGHT:
            opponent_paddle.bottom = SCREEN_HEIGHT

        # Move Ball & Bounce on Walls
        ball.x += ball_speed_x
        ball.y += ball_speed_y

        if ball.top <= 0 or ball.bottom >= SCREEN_HEIGHT:
            ball_speed_y *= -1

        # Paddle Collisions
        if ball.colliderect(player_paddle) and ball_speed_x < 0:
            ball_speed_x *= -1
        if ball.colliderect(opponent_paddle) and ball_speed_x > 0:
            ball_speed_x *= -1

        # Update Scoring Values & Play Sound
        if ball.left <= 0:
            opponent_score += 1
            if point_sound:
                point_sound.play()
            if opponent_score >= winning_score:
                winner_text = "PLAYER 2 WINS!" if number_of_players == 2 else "AI WINS!"
                
                # Check if player lost against the AI
                if number_of_players == 1 and game_over_sound:
                    if point_sound:
                        point_sound.stop()  # Instantly stop the scoring track to clean up overlapping audio
                    game_over_sound.play()
                
                game_state = "GAME_OVER"
            else:
                reset_ball()
            
        if ball.right >= SCREEN_WIDTH:
            player_score += 1
            if point_sound:
                point_sound.play()
            if player_score >= winning_score:
                winner_text = "PLAYER 1 WINS!"
                game_state = "GAME_OVER"
            else:
                reset_ball()

        # Clear Screen & Draw Game Objects
        screen.fill(BLACK)
        pygame.draw.rect(screen, WHITE, player_paddle)
        pygame.draw.rect(screen, WHITE, opponent_paddle)
        pygame.draw.ellipse(screen, WHITE, ball)
        pygame.draw.aaline(screen, WHITE, (SCREEN_WIDTH // 2, 0), (SCREEN_WIDTH // 2, SCREEN_HEIGHT))

        # Render Score Labels
        player_text = game_font.render(str(player_score), True, WHITE)
        opponent_text = game_font.render(str(opponent_score), True, WHITE)
        screen.blit(player_text, (SCREEN_WIDTH // 4 - player_text.get_width() // 2, 20))
        screen.blit(opponent_text, (3 * SCREEN_WIDTH // 4 - opponent_text.get_width() // 2, 20))

    # ==================== STATE: GAME_OVER ====================
    elif game_state == "GAME_OVER":
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if game_over_sound:
                        game_over_sound.stop()  # Immediately cut the audio track when escaping back to menu
                    game_state = "MENU"

        screen.fill(BLACK)
        over_title = game_font.render(winner_text, True, WHITE)
        retry_instruction = menu_font.render("Press SPACE to Return to Menu", True, GRAY)

        screen.blit(over_title, (SCREEN_WIDTH // 2 - over_title.get_width() // 2, SCREEN_HEIGHT // 2 - 50))
        screen.blit(retry_instruction, (SCREEN_WIDTH // 2 - retry_instruction.get_width() // 2, SCREEN_HEIGHT // 2 + 30))

    # Update Frame Rendering
    pygame.display.flip()
    clock.tick(60)
