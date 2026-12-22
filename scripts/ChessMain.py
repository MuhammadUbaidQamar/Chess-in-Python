#ChessMain.py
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
def drawGameState(screen, gs, validMoves, playerClicks):
    drawBoard(screen)
    drawPieces(screen, gs.board)
    drawPossibleMoves(screen, validMoves, playerClicks)
    drawCoordinates(screen)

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

def drawPossibleMoves(screen, validMoves, playerClicks):
    if len(playerClicks) == 0:
        return
    img = p.transform.scale(p.image.load('assets\\possible_move_circle_indicator.png'), (SQ_SIZE//2, SQ_SIZE//2))
    for move in validMoves:
        if move.startRow == playerClicks[0][0] and move.startCol == playerClicks[0][1]:
            screen.blit(img, p.Rect(move.endCol*SQ_SIZE + SQ_SIZE//4, move.endRow*SQ_SIZE + SQ_SIZE//4, SQ_SIZE, SQ_SIZE))

def drawCoordinates(screen):
    text_fontSize = 16
    text_font = p.font.SysFont('Arial', text_fontSize, bold=True)
    text_col = p.Color('black')
    for row in range(DIMENSION):
        text = str(DIMENSION - row)
        drawText(text, text_font, text_col, 0*SQ_SIZE+2, row*SQ_SIZE+2, screen)
    colLetters = ('a', 'b', 'c', 'd', 'e', 'f', 'g', 'h')
    for col in range(DIMENSION):
        text = colLetters[col]
        drawText(text, text_font, text_col, col*SQ_SIZE+2, 8*SQ_SIZE-text_fontSize-5, screen)

def drawText(text, font, text_col, x, y, screen):
    TextImg = font.render(text, True, text_col)
    screen.blit(TextImg, (x, y))

# main game loop
def main():
    p.init()

    screen = p.display.set_mode((WIDTH, HEIGHT))
    p.display.set_caption('Chess in Python')
    clock = p.time.Clock()
    screen.fill(p.Color('white'))

    gs = ChessEngine.GameState()

    validMoves = gs.getValidMoves()
    moveMade = False
    
    loadImages()

    run = True
    sqSelected = () # latest sq selected by player
    playerClicks = [] # up to last 2 sq selected (for move)
    while run:

        for event in p.event.get():
            # cross window
            if event.type == p.QUIT:
                run = False
            
            # click a square
            elif event.type == p.MOUSEBUTTONDOWN:
                location = p.mouse.get_pos() # (mouse.x, mouse.y)
                col = location[0] // SQ_SIZE
                row = location[1] // SQ_SIZE
                if sqSelected == (row, col): # if click on same sq, reset
                    sqSelected = ()
                    playerClicks = []
                else:
                    sqSelected = (row, col)
                    playerClicks.append(sqSelected)

                if len(playerClicks) == 2:
                    move = ChessEngine.Move(playerClicks[0], playerClicks[1], gs.board)
                    if move in validMoves: # checks validity
                        gs.makeMove(move)
                        print('move: ', move.getChessNotation())
                        moveMade = True
                    
                        sqSelected = () # reset click log
                        playerClicks = []
                    else:
                        # if 2 clicks made but it was invalid move, set the latest square as first click
                        # prevents having to click again to select new piece
                        playerClicks = [sqSelected]

            # key presses
            elif event.type == p.KEYDOWN:
                if event.key == p.K_z: # z key pressed, undo
                    gs.undoMove()
                    moveMade = True

        if moveMade:
            # generates new moves only after a move is successful (or after undo-ing) to minimize processing
            validMoves = gs.getValidMoves()
            moveMade = False
        
        clock.tick(MAX_FPS)
        drawGameState(screen, gs, validMoves, playerClicks)
        p.display.flip()

    p.quit()

if __name__ == '__main__':
    main()
