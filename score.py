import random
import sys
import pygame
from pygame.locals import *
import json
import os

# ============================================
# GAME SETTINGS
# ============================================
FPS = 32
SCREEN_WIDTH = 289
SCREEN_HEIGHT = 511
GROUND_Y = SCREEN_HEIGHT * 0.8

# File paths
PLAYER_IMAGE = 'gamefile/graphics/bird.jpeg'
BACKGROUND_IMAGE = 'gamefile/graphics/background.jpeg'
PIPE_IMAGE = 'gamefile/graphics/pipe.jpeg'
HIGH_SCORE_FILE = 'high_score.json'

# Global storage for images and sounds
graphics = {}
sounds = {}


# ============================================
# HIGH SCORE MANAGEMENT
# ============================================
def load_high_score():
    """Load the high score from file, or return 0 if file doesn't exist"""
    try:
        if os.path.exists(HIGH_SCORE_FILE):
            with open(HIGH_SCORE_FILE, 'r') as f:
                data = json.load(f)
                return data.get('high_score', 0)
    except:
        pass
    return 0


def save_high_score(score):
    """Save the high score to file"""
    try:
        with open(HIGH_SCORE_FILE, 'w') as f:
            json.dump({'high_score': score}, f)
    except:
        print("Could not save high score")


def show_game_over_screen(score, high_score):
    """Display game over screen with score and high score"""
    # Create a semi-transparent overlay
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    overlay.set_alpha(180)
    overlay.fill((0, 0, 0))
    
    # Font for text
    font_large = pygame.font.Font(None, 50)
    font_medium = pygame.font.Font(None, 40)
    font_small = pygame.font.Font(None, 30)
    
    # Check if it's a new high score
    is_new_high_score = score > high_score
    if is_new_high_score:
        high_score = score
        save_high_score(high_score)
    
    # Create text surfaces
    game_over_text = font_large.render('GAME OVER', True, (255, 255, 255))
    score_text = font_medium.render(f'Score: {score}', True, (255, 255, 255))
    high_score_text = font_medium.render(f'High Score: {high_score}', True, (255, 215, 0))
    
    if is_new_high_score:
        new_record_text = font_small.render('NEW HIGH SCORE!', True, (255, 215, 0))
    
    restart_text = font_small.render('Press SPACE to Play Again', True, (200, 200, 200))
    quit_text = font_small.render('Press ESC to Quit', True, (200, 200, 200))
    
    # Calculate positions for centered text
    game_over_x = (SCREEN_WIDTH - game_over_text.get_width()) // 2
    game_over_y = SCREEN_HEIGHT // 4
    
    score_x = (SCREEN_WIDTH - score_text.get_width()) // 2
    score_y = SCREEN_HEIGHT // 2 - 40
    
    high_score_x = (SCREEN_WIDTH - high_score_text.get_width()) // 2
    high_score_y = SCREEN_HEIGHT // 2 + 10
    
    restart_x = (SCREEN_WIDTH - restart_text.get_width()) // 2
    restart_y = SCREEN_HEIGHT * 3 // 4
    
    quit_x = (SCREEN_WIDTH - quit_text.get_width()) // 2
    quit_y = restart_y + 40
    
    # Animation loop
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN and event.key == K_SPACE:
                return  # Start new game
        
        # Draw everything
        screen.blit(overlay, (0, 0))
        screen.blit(game_over_text, (game_over_x, game_over_y))
        screen.blit(score_text, (score_x, score_y))
        screen.blit(high_score_text, (high_score_x, high_score_y))
        
        if is_new_high_score:
            new_record_x = (SCREEN_WIDTH - new_record_text.get_width()) // 2
            new_record_y = high_score_y + 50
            screen.blit(new_record_text, (new_record_x, new_record_y))
        
        screen.blit(restart_text, (restart_x, restart_y))
        screen.blit(quit_text, (quit_x, quit_y))
        
        pygame.display.update()
        clock.tick(FPS)


# ============================================
# GAME INITIALIZATION
# ============================================
def initialize_game():
    """Load all images and sounds needed for the game"""
    pygame.init()
    global screen, clock
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()
    pygame.display.set_caption('BIRDIE BOUNCE by SANSKAR')
    
    # Load number images (0-9)
    graphics['numbers'] = []
    for i in range(10):
        img = pygame.image.load(f'gamefile/graphics/{i}.jpeg').convert_alpha()
        graphics['numbers'].append(img)
    
    # Load game images
    graphics['frontpage'] = pygame.image.load('gamefile/graphics/frontpage.jpeg').convert_alpha()
    graphics['base'] = pygame.image.load('gamefile/graphics/base.jpeg').convert_alpha()
    graphics['background'] = pygame.image.load(BACKGROUND_IMAGE).convert()
    graphics['player'] = pygame.image.load(PLAYER_IMAGE).convert_alpha()
    
    # Load pipe images (upper pipe is rotated)
    pipe_img = pygame.image.load(PIPE_IMAGE).convert_alpha()
    graphics['upper_pipe'] = pygame.transform.rotate(pipe_img, 180)
    graphics['lower_pipe'] = pipe_img
    
    # Load sound effects
    sounds['died'] = pygame.mixer.Sound('gamefile/sound/died.wav')
    sounds['hit'] = pygame.mixer.Sound('gamefile/sound/hit.wav')
    sounds['point'] = pygame.mixer.Sound('gamefile/sound/point.wav')
    sounds['swoosh'] = pygame.mixer.Sound('gamefile/sound/swoosh.wav')
    sounds['wing'] = pygame.mixer.Sound('gamefile/sound/wing.mp3')


# ============================================
# WELCOME SCREEN
# ============================================
def show_welcome_screen():
    """Display the start screen and wait for player to press space"""
    # Calculate positions for centered elements
    player_x = SCREEN_WIDTH // 5
    player_y = (SCREEN_HEIGHT - graphics['player'].get_height()) // 2
    frontpage_x = (SCREEN_WIDTH - graphics['frontpage'].get_width()) // 2
    frontpage_y = int(SCREEN_HEIGHT * 0.13)
    base_x = 0
    
    while True:
        for event in pygame.event.get():
            # Check if player wants to quit
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                pygame.quit()
                sys.exit()
            
            # Check if player wants to start game
            if event.type == KEYDOWN and (event.key == K_SPACE or event.key == K_UP):
                return  # Exit welcome screen and start game
        
        # Draw welcome screen
        screen.blit(graphics['background'], (0, 0))
        screen.blit(graphics['player'], (player_x, player_y))
        screen.blit(graphics['frontpage'], (frontpage_x, frontpage_y))
        screen.blit(graphics['base'], (base_x, GROUND_Y))
        pygame.display.update()
        clock.tick(FPS)


# ============================================
# PIPE GENERATION
# ============================================
def create_new_pipe():
    """Create a pair of pipes (upper and lower) at random heights"""
    pipe_height = graphics['upper_pipe'].get_height()
    gap_offset = SCREEN_HEIGHT / 3
    
    # Random y position for lower pipe
    lower_pipe_y = gap_offset + random.randrange(
        0, 
        int(SCREEN_HEIGHT - graphics['base'].get_height() - 1.2 * gap_offset)
    )
    
    # Calculate upper pipe position
    upper_pipe_y = pipe_height - lower_pipe_y + gap_offset
    pipe_x = SCREEN_WIDTH + 10
    
    return [
        {'x': pipe_x, 'y': -upper_pipe_y},  # Upper pipe
        {'x': pipe_x, 'y': lower_pipe_y}     # Lower pipe
    ]


# ============================================
# COLLISION DETECTION
# ============================================
def check_collision(player_x, player_y, upper_pipes, lower_pipes):
    """Check if the bird hit the ground, ceiling, or pipes"""
    player_height = graphics['player'].get_height()
    
    # Check if bird hit ground or ceiling
    if player_y > GROUND_Y - 25 or player_y < 0:
        sounds['hit'].play()
        return True
    
    # Check collision with upper pipes
    for pipe in upper_pipes:
        pipe_height = graphics['upper_pipe'].get_height()
        pipe_width = graphics['upper_pipe'].get_width()
        
        # Bird is within pipe's vertical range and horizontal range
        if (player_y < pipe_height + pipe['y'] and 
            abs(player_x - pipe['x']) < pipe_width):
            sounds['hit'].play()
            return True
    
    # Check collision with lower pipes
    for pipe in lower_pipes:
        pipe_width = graphics['lower_pipe'].get_width()
        
        # Bird's bottom is below pipe's top and bird is horizontally aligned
        if (player_y + player_height > pipe['y'] and 
            abs(player_x - pipe['x']) < pipe_width):
            sounds['hit'].play()
            return True
    
    return False


# ============================================
# DRAW SCORE
# ============================================
def draw_score(score):
    """Display the current score at the top of screen"""
    # Convert score to list of digit images
    score_digits = [int(digit) for digit in str(score)]
    
    # Calculate total width of score
    total_width = sum(graphics['numbers'][d].get_width() for d in score_digits)
    
    # Center the score horizontally
    x_position = (SCREEN_WIDTH - total_width) / 2
    
    # Draw each digit
    for digit in score_digits:
        screen.blit(graphics['numbers'][digit], (x_position, SCREEN_HEIGHT * 0.12))
        x_position += graphics['numbers'][digit].get_width()


# ============================================
# MAIN GAME LOOP
# ============================================
def play_game(high_score):
    """Main game logic - runs until player crashes"""
    score = 0
    player_x = SCREEN_WIDTH // 5
    player_y = SCREEN_WIDTH // 2
    base_x = 0
    
    # Physics variables for bird movement
    player_velocity_y = -9      # Current vertical speed
    player_max_velocity = 10     # Max falling speed
    player_gravity = 1           # Gravity acceleration
    player_flap_power = -8       # Upward boost when flapping
    player_flapped = False       # Track if bird just flapped
    
    # Create initial pipes
    pipe1 = create_new_pipe()
    pipe2 = create_new_pipe()
    
    upper_pipes = [
        {'x': SCREEN_WIDTH + 200, 'y': pipe1[0]['y']},
        {'x': SCREEN_WIDTH + 200 + (SCREEN_WIDTH / 2), 'y': pipe2[0]['y']}
    ]
    
    lower_pipes = [
        {'x': SCREEN_WIDTH + 200, 'y': pipe1[1]['y']},
        {'x': SCREEN_WIDTH + 200 + (SCREEN_WIDTH / 2), 'y': pipe2[1]['y']}
    ]
    
    pipe_speed = -4  # Pipes move left
    
    # Main game loop
    while True:
        # Handle user input
        for event in pygame.event.get():
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                pygame.quit()
                sys.exit()
            
            # Player pressed space or up arrow to flap
            if event.type == KEYDOWN and (event.key == K_SPACE or event.key == K_UP):
                if player_y > 0:
                    player_velocity_y = player_flap_power
                    player_flapped = True
                    sounds['wing'].play()
        
        # Check for collision
        if check_collision(player_x, player_y, upper_pipes, lower_pipes):
            show_game_over_screen(score, high_score)
            return  # Game over, return to welcome screen
        
        # Check if player scored (passed a pipe)
        player_center = player_x + graphics['player'].get_width() / 2
        for pipe in upper_pipes:
            pipe_center = pipe['x'] + graphics['upper_pipe'].get_width() / 2
            # If player just passed the center of a pipe
            if pipe_center <= player_center < pipe_center + 4:
                score += 1
                print(f"Your Score is {score}")
                sounds['point'].play()
        
        # Apply gravity to bird
        if player_velocity_y < player_max_velocity and not player_flapped:
            player_velocity_y += player_gravity
        
        if player_flapped:
            player_flapped = False
        
        # Update bird position
        player_height = graphics['player'].get_height()
        player_y += min(player_velocity_y, GROUND_Y - player_y - player_height)
        
        # Move pipes to the left
        for upper_pipe, lower_pipe in zip(upper_pipes, lower_pipes):
            upper_pipe['x'] += pipe_speed
            lower_pipe['x'] += pipe_speed
        
        # Add new pipe when first pipe is about to go off screen
        if 0 < upper_pipes[0]['x'] < 5:
            new_pipe = create_new_pipe()
            upper_pipes.append(new_pipe[0])
            lower_pipes.append(new_pipe[1])
        
        # Remove pipes that are off screen
        if upper_pipes[0]['x'] < -graphics['upper_pipe'].get_width():
            upper_pipes.pop(0)
            lower_pipes.pop(0)
        
        # ============================================
        # DRAW EVERYTHING
        # ============================================
        screen.blit(graphics['background'], (0, 0))
        
        # Draw pipes
        for upper_pipe, lower_pipe in zip(upper_pipes, lower_pipes):
            screen.blit(graphics['upper_pipe'], (upper_pipe['x'], upper_pipe['y']))
            screen.blit(graphics['lower_pipe'], (lower_pipe['x'], lower_pipe['y']))
        
        # Draw base, player, and score
        screen.blit(graphics['base'], (base_x, GROUND_Y))
        screen.blit(graphics['player'], (player_x, player_y))
        draw_score(score)
        
        # Update display
        pygame.display.update()
        clock.tick(FPS)


# ============================================
# START THE GAME
# ============================================
if __name__ == "__main__":
    initialize_game()
    high_score = load_high_score()
    
    # Game loop: show welcome screen, play game, repeat
    while True:
        show_welcome_screen()
        play_game(high_score)
        high_score = load_high_score()  # Reload in case it was updated
        