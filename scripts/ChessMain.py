# Main Driver file, handles input, displays GameState

import pygame as p
import ChessEngine

WIDTH = HEIGHT = 512
DIMENSION = 8
SQ_SIZE = HEIGHT // DIMENSION
MAX_FPS = 15
IMAGES = {}

# initialise global dict of imgs
def loadImages():
    pieces = ['wK', 'wQ', 'wR', 'wB', 'wN', 'wP', 'bK', 'bQ', 'bR', 'bB', 'bN', 'bP']
    for piece in pieces:
        IMAGES[piece] = p.transform.scale(p.image.load('assets\\' + piece + '.png'), (SQ_SIZE, SQ_SIZE))

# drawing graphics
def drawGameState(screen, gs):
    drawBoard(screen)
    drawPieces(screen, gs.board)

def drawBoard(screen): # draws squares
    colors = [p.Color('chocolate1'), p.Color('brown')] # https://www.pygame.org/docs/ref/color_list.html

    for row in range(DIMENSION):
        for column in range(DIMENSION):
            color = colors[(row + column) % 2]
            p.draw.rect(screen, color, p.Rect(column*SQ_SIZE, row*SQ_SIZE, SQ_SIZE, SQ_SIZE))

def drawPieces(screen, board):
    for row in range(DIMENSION):
        for column in range(DIMENSION):
            piece = board[row][column]
            if piece == '--':
                continue
            screen.blit(IMAGES[piece], p.Rect(column*SQ_SIZE, row*SQ_SIZE, SQ_SIZE, SQ_SIZE))


# main game loop
def main():
    p.init()

    screen = p.display.set_mode((WIDTH, HEIGHT))
    p.display.set_caption('Chess in Python')
    clock = p.time.Clock()
    screen.fill(p.Color('white'))

    gs = ChessEngine.GameState()
    loadImages()

    run = True
    while run:

        for event in p.event.get():
            if event.type == p.QUIT:
                run = False
        
        clock.tick(MAX_FPS)
        drawGameState(screen, gs)
        p.display.flip()

    p.quit()

if __name__ == '__main__':
    main()
