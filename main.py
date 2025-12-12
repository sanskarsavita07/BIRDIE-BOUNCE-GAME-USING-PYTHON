import random #for generating random numbers
import sys #we use for sys.exit for exit the program
import pygame
from pygame.locals import * #Basic pygame imports

#Global variables for the game 
FPS = 32
SCREEN_WIDTH = 289
SCREEN_HEIGHT = 511
SCREEN = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
GROUNDY = SCREEN_HEIGHT * 0.8
GAME_GRAPHICS = {}
GAME_SOUND = {}
PLAYER = 'gamefile/graphics/bird.jpeg'
BACKGROUND = 'gamefile/graphics/background.jpeg'
PIPE = 'gamefile/graphics/pipe.jpeg'

def welcomeScreen():
    """
    Shows welcome images on the screen
    """
    playerx = int(SCREEN_WIDTH/5)
    playery = int((SCREEN_HEIGHT - GAME_GRAPHICS['player'].get_height())/2)
    frontpagex = int(((SCREEN_WIDTH - GAME_GRAPHICS['frontpage'].get_width()))/2)
    frontpagey = int(SCREEN_HEIGHT*0.13)
    basex = 0
    while True:
        for event in pygame.event.get():
            #if user clickon cross button close the game
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                pygame.quit()
                sys.exit()
            #if the user press space or up key, start game for them
            elif event.type == KEYDOWN and (event.key == K_SPACE or event.key == K_UP):
                return
            else:
                SCREEN.blit(GAME_GRAPHICS['background'],(0, 0))
                SCREEN.blit(GAME_GRAPHICS['player'],(playerx, playery))
                SCREEN.blit(GAME_GRAPHICS['frontpage'],(frontpagex, frontpagey))
                SCREEN.blit(GAME_GRAPHICS['base'],(basex, GROUNDY))
                pygame.display.update()
                FPSCLOCK.tick(FPS)

def mainGame():
    score = 0
    playerx = int(SCREEN_WIDTH/5)
    playery = int(SCREEN_WIDTH/2)
    basex = 0

    #create two pipes for blitthing on the screen
    newPipe1 = getRandomPipe()
    newPipe2 = getRandomPipe()

    #list of upper pipe 
    upperPipes = [
        {'x': SCREEN_WIDTH+200, 'y':newPipe1[0]['y']},
        {'x': SCREEN_WIDTH+200+(SCREEN_WIDTH/2), 'y':newPipe2[0]['y']},
    ]
    #list of lower pipe
    lowerPipes = [
        {'x': SCREEN_WIDTH+200, 'y':newPipe1[1]['y']},
        {'x': SCREEN_WIDTH+200+(SCREEN_WIDTH/2), 'y':newPipe2[1]['y']},
    ]

    pipeVelX = -4

    playerVelY = -9
    playerMaxVelY = 10
    playerMinVelY = -8
    playerAccY = 1

    playerFlapAccv = -8 #velocity of flapping bird
    playerFlapped = False #it's true only when the bird flapping

    while True:
        for event in pygame.event.get():
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN and (event.key == K_SPACE or event.key == K_UP):
                if playery > 0:
                    playerVelY = playerFlapAccv
                    playerFlapped = True
                    GAME_SOUND['wing'].play()

        crashTest = isCollide(playerx, playery, upperPipes, lowerPipes) #this function will return true if player crashed
        if crashTest:
            return
        #check for score
        playerMidPos = playerx + GAME_GRAPHICS['player'].get_width()/2
        for pipe in upperPipes:
            pipeMidPos = pipe['x'] + GAME_GRAPHICS['pipe'][0].get_width()/2
            if pipeMidPos<= playerMidPos < pipeMidPos +4:
                score +=1
                print(f"Your Score is {score}")
                GAME_SOUND['point'].play()

        if playerVelY< playerMaxVelY and not playerFlapped:
            playerVelY += playerAccY
        if playerFlapped:
            playerFlapped = False
        playerHeight = GAME_GRAPHICS['player'].get_height()
        playery = playery + min(playerVelY, GROUNDY - playery - playerHeight)

        #moves pipe to the left
        for upperPipe, lowerPipe in zip(upperPipes, lowerPipes):
            upperPipe['x'] += pipeVelX
            lowerPipe['x'] += pipeVelX
        
        #add a new pipe when the first is about to cross the leftmost part of the screen
        if 0<upperPipes[0]['x']<5:
            newpipe = getRandomPipe()
            upperPipes.append(newpipe[0])
            lowerPipes.append(newpipe[1])

        #if the pipe is out of screen remove it
        if upperPipes[0]['x'] < - GAME_GRAPHICS['pipe'][0].get_width():
            upperPipes.pop(0)
            lowerPipes.pop(0)

        #lets blit the sprites now
        SCREEN.blit(GAME_GRAPHICS['background'],(0, 0))
        for upperPipe, lowerPipe in zip(upperPipes, lowerPipes):
            SCREEN.blit(GAME_GRAPHICS['pipe'][0], (upperPipe['x'], upperPipe['y']))
            SCREEN.blit(GAME_GRAPHICS['pipe'][1], (lowerPipe['x'], lowerPipe['y']))

        SCREEN.blit(GAME_GRAPHICS['base'], (basex, GROUNDY))
        SCREEN.blit(GAME_GRAPHICS['player'],(playerx, playery))
        myDigits = [int(x) for x in list(str(score))]
        width = 0
        for digit in myDigits:
            width += GAME_GRAPHICS['numbers'][digit].get_width()
        Xoffset = (SCREEN_WIDTH - width)/2
        for digit in myDigits:
            SCREEN.blit(GAME_GRAPHICS['numbers'][digit], (Xoffset, SCREEN_HEIGHT*0.12))
            Xoffset += GAME_GRAPHICS['numbers'][digit].get_width()
        pygame.display.update()
        FPSCLOCK.tick(FPS)

def isCollide(playerx, playery, upperPipes, lowerPipes):
    if playery > GROUNDY - 25 or playery < 0:
        GAME_SOUND['hit'].play()
        return True
    for pipe in upperPipes:
        pipeHeight = GAME_GRAPHICS['pipe'][0].get_height()
        if(playery < pipeHeight + pipe['y'] and abs(playerx - pipe['x']) < GAME_GRAPHICS['pipe'][0].get_width()):
            GAME_SOUND['hit'].play()
            return True
    for pipe in lowerPipes:
        if (playery + GAME_GRAPHICS['player'].get_height() > pipe['y']) and abs(playerx - pipe['x']) < GAME_GRAPHICS['pipe'][0].get_width():
            GAME_SOUND['hit'].play()
            return True
    
    return False

def getRandomPipe():
    """
    generate positions of two pipes (one bottom and one at top rotated) for blitting on the screen
    """

    pipeHeight = GAME_GRAPHICS['pipe'][0].get_height()
    offset = SCREEN_HEIGHT/3
    y2 = offset + random.randrange(0, int(SCREEN_HEIGHT - GAME_GRAPHICS['base'].get_height() - 1.2 *offset))
    pipeX = SCREEN_WIDTH + 10
    y1 = pipeHeight - y2 + offset
    pipe = [
        {'x': pipeX, 'y': -y1}, #upperpipe
        {'x': pipeX, 'y': y2} #lowerpipe
    ]
    return pipe 

if __name__ == "__main__":
    #this is the main point from where our game will start
    pygame.init() #initialize all pygame's modules
    FPSCLOCK = pygame.time.Clock()
    pygame.display.set_caption('BIRDIE BOUNCE by SANSKAR')
    GAME_GRAPHICS['numbers'] = (
        pygame.image.load('gamefile/graphics/0.jpeg').convert_alpha(),
        pygame.image.load('gamefile/graphics/1.jpeg').convert_alpha(),
        pygame.image.load('gamefile/graphics/2.jpeg').convert_alpha(),
        pygame.image.load('gamefile/graphics/3.jpeg').convert_alpha(),
        pygame.image.load('gamefile/graphics/4.jpeg').convert_alpha(),
        pygame.image.load('gamefile/graphics/5.jpeg').convert_alpha(),
        pygame.image.load('gamefile/graphics/6.jpeg').convert_alpha(),
        pygame.image.load('gamefile/graphics/7.jpeg').convert_alpha(),
        pygame.image.load('gamefile/graphics/8.jpeg').convert_alpha(),
        pygame.image.load('gamefile/graphics/9.jpeg').convert_alpha(),
    )

    GAME_GRAPHICS['frontpage'] =pygame.image.load('gamefile/graphics/frontpage.jpeg').convert_alpha()
    GAME_GRAPHICS['base'] =pygame.image.load('gamefile/graphics/base.jpeg').convert_alpha()
    GAME_GRAPHICS['pipe'] = (pygame.transform.rotate(pygame.image.load(PIPE).convert_alpha(), 180),
        pygame.image.load(PIPE).convert_alpha()
    )
    #GAME sounds
    GAME_SOUND['died'] = pygame.mixer.Sound('gamefile/sound/died.wav')
    GAME_SOUND['hit'] = pygame.mixer.Sound('gamefile/sound/hit.wav')
    GAME_SOUND['point'] = pygame.mixer.Sound('gamefile/sound/point.wav')
    GAME_SOUND['swoosh'] = pygame.mixer.Sound('gamefile/sound/swoosh.wav')
    GAME_SOUND['wing'] = pygame.mixer.Sound('gamefile/sound/wing.mp3')

    GAME_GRAPHICS['background'] = pygame.image.load(BACKGROUND).convert()
    GAME_GRAPHICS['player'] = pygame.image.load(PLAYER).convert_alpha()

    while True:
       welcomeScreen() #show welcome screen till user press a button
       mainGame() #this is main game function
       
       