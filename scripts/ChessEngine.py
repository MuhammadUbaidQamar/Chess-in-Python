# ChessEngine.py
# Stores current state of game, determines valid moves, keeps a move log

class GameState:
    def __init__(self):
        # first letter is colour, b:black w:white
        # second letter is piece type, K:king Q:queen R:rook B:bishop N:knight P:pawn
        # '--' is empty square
        self.board = [
            ['bR', 'bN', 'bB', 'bQ', 'bK', 'bB', 'bN', 'bR'],
            ['bP', 'bP', 'bP', 'bP', 'bP', 'bP', 'bP', 'bP'],
            ['--', '--', '--', '--', '--', '--', '--', '--'],
            ['--', '--', '--', '--', '--', '--', '--', '--'],
            ['--', '--', '--', '--', '--', '--', '--', '--'],
            ['--', '--', '--', '--', '--', '--', '--', '--'],
            ['wP', 'wP', 'wP', 'wP', 'wP', 'wP', 'wP', 'wP'],
            ['wR', 'wN', 'wB', 'wQ', 'wK', 'wB', 'wN', 'wR']
        ]
        self.moveFunctions = {'P': self.getPawnMoves, 'R': self.getRookMoves, 'N': self.getKnightMoves,
                              'B':self.getBishopMoves, 'Q':self.getQueenMoves, 'K':self.getKingMoves}
        self.whiteToMove = True
        self.moveLog = []

        self.whiteKingLocation = (7, 4)
        self.blackKingLocation = (0, 4)

        self.checkmate = False
        self.stalemate = False
        self.inCheck = False
        self.pins = []
        self.checks = []

    def makeMove(self, move):
        self.board[move.startRow][move.startCol] = "--"
        self.board[move.endRow][move.endCol] = move.pieceMoved
        self.moveLog.append(move)

        if move.pieceMoved == 'wK': # update king positions to consider checks
            self.whiteKingLocation = (move.endRow, move.endCol)
        elif move.pieceMoved == 'bK':
            self.blackKingLocation = (move.endRow, move.endCol)

        self.whiteToMove = not self.whiteToMove

    def undoMove(self):
        if len(self.moveLog) > 0:
            move = self.moveLog.pop() # removes the last element and stores into move
            self.board[move.startRow][move.startCol] = move.pieceMoved
            self.board[move.endRow][move.endCol] = move.pieceCaptured

            if move.pieceMoved == 'wK': # reset king positions
                self.whiteKingLocation = (move.startRow, move.startCol)
            elif move.pieceMoved == 'bK':
                self.blackKingLocation = (move.startRow, move.startCol)

            self.whiteToMove = not self.whiteToMove

    def getValidMoves(self): # gets all possible moves, then filters out invalid moves
        # Algorithm 2 (better), also modifies all getPieceMoves functions
        moves = []
        self.inCheck, self.pins, self.checks = self.checkForPinsAndChecks() # pins/checks in the form [(targetRow, targetCol, direction[0], direction[1]),..]
        if self.whiteToMove:
            kingRow = self.whiteKingLocation[0]
            kingCol = self.whiteKingLocation[1]
        else:
            kingRow = self.blackKingLocation[0]
            kingCol = self.blackKingLocation[1]

        if self.inCheck:
            if len(self.checks) == 1: # only 1 check, block or move king
                moves = self.getAllPossibleMoves()
                check = self.checks[0] # the first check in list
                checkRow = check[0]
                checkCol = check[1]
                pieceChecking = self.board[checkRow][checkCol] # attacking piece
                validSquares = [] # valid squares for pieces to move to

                if pieceChecking[1] == 'N': # if knight attacking, must capture or move king, cant block
                    validSquares.append((checkRow, checkCol))
                else:
                    for i in range(1,8): # add the whole attack direction as a valid sq, block the attack or take the piece
                        validSquare = (kingRow + check[2]*i, kingCol + check[3]*i) # (check[2],check[3]) is the direction vector of attack
                        validSquares.append(validSquare)
                        if validSquare[0] == checkRow and validSquare[1] == checkCol: # reach attacking piece
                            break

                #remove the moves that 1)dont block check, 2)take attacking piece or 3)move king
                for i in range(len(moves)-1, -1, -1):
                    if moves[i].pieceMoved[1] != 'K':
                        if not (moves[i].endRow, moves[i].endCol) in validSquares:
                            moves.remove(moves[i])
                
            else: # more than 1 piece attacking, can ONLY move king
                self.getKingMoves(kingRow, kingCol, moves)
        else: # not in check, every move possible (pins taken care of in every getPieceMoves)
            moves = self.getAllPossibleMoves()

        return moves

    def getAllPossibleMoves(self): # gets all possible moves by all pieces, regardless of checks
        moves = []
        for row in range(len(self.board)):
            for col in range(len(self.board[row])):
                turn = self.board[row][col][0] # 'w' or 'b' or '-'
                if (turn == 'w' and self.whiteToMove) or (turn == 'b' and not self.whiteToMove):
                    piece = self.board[row][col][1] # gets piece type
                    self.moveFunctions[piece](row, col, moves) # runs the function based on piece type

        return moves

    def checkForPinsAndChecks(self):
        inCheck = False
        pins = [] # location and direction of pinned piece
        checks = [] # squares where opp is applying check

        if self.whiteToMove:
            enemyPieceColour = 'b'
            allyColour = 'w'
            startRow = self.whiteKingLocation[0]
            startCol = self.whiteKingLocation[1]
        else:
            enemyPieceColour = 'w'
            allyColour = 'b'
            startRow = self.blackKingLocation[0]
            startCol = self.blackKingLocation[1]

        # check in all directions starting from king, look for checks and pins from all pieces except knight
        directions = ((-1,0), (0,-1), (1,0), (0,1), (-1,-1), (-1,1), (1,-1), (1,1)) # 0-3:+, 4-7:x
        for j in range(len(directions)):
            direction = directions[j]
            possiblePin = () # reset possible pin
            for i in range(1, 8):
                targetRow = startRow + direction[0]*i
                targetCol = startCol + direction[1]*i
                
                if 0 <= targetRow < 8 and 0 <= targetCol < 8: # target square on board
                    endPiece = self.board[targetRow][targetCol]
                    if endPiece[0] == allyColour and endPiece[1] != 'K': # own piece, might b pinned
                        if possiblePin == (): # empty means first ally piece in this direction
                            possiblePin = (targetRow, targetCol, direction[0], direction[1])
                        else: # more than 1 ally piece in same direction means no pin/checks
                            break
                    elif endPiece[0] == enemyPieceColour:
                        type = endPiece[1]

                        # conditions with bracket numbers
                        # 1)rook in '+' dir, 2)bishop in 'x' dir, 3)queen in either '+' or 'x' dir
                        # 4)king in any dir 1 sq away, 5)pawn in any dir 1 sq in diagonal
                        if (0<=j<=3 and type=='R') or (4<=j<=7 and type=='B') or (type=='Q') or (i==1 and type=='K') or (i==1 and type=='P' and ((enemyPieceColour=='w' and 6<=j<=7) or (enemyPieceColour=='b' and 4<=j<=5))):
                            if possiblePin == (): # if no piece in between king is in check
                                inCheck = True
                                checks.append((targetRow, targetCol, direction[0], direction[1]))
                                break
                            else: # add this piece to pins
                                pins.append(possiblePin)
                                break
                        else: #piece is enemy but doesn't apply check or pin a piece e.g. rook at diagonal
                            break
                else: # target square off board
                    break
        
        # knight checks
        knightMoves = ((2,1), (2,-1), (1,2), (-1,2), (-2,1), (-2,-1), (1,-2), (-1,-2))
        for move in knightMoves:
            targetRow = startRow + move[0]
            targetCol = startCol + move[1]
            if 0 <= targetRow < 8 and 0 <= targetCol < 8: # target square on board
                endPiece = self.board[targetRow][targetCol]
                if endPiece[0] == enemyPieceColour and endPiece[1] == 'N':
                    inCheck = True
                    checks.append((targetRow, targetCol, move[0], move[1]))
                    
        return inCheck, pins, checks

    def getPawnMoves(self, row, col, moves):
        # check if current pawn is pinned
        piecePinned = False
        pinDirection = ()
        for i in range(len(self.pins)-1, -1, -1):
            if self.pins[i][0] == row and self.pins[i][1] == col:
                piecePinned = True
                pinDirection = (self.pins[i][2], self.pins[i][3])
                self.pins.remove(self.pins[i])
                break

        if self.whiteToMove: # white pawn
            if self.board[row-1][col] == '--': # 1 sq advancing
                if not piecePinned or pinDirection == (-1,0): # if it isn't pinned or is pinned in direction it wants to move, same in every piece
                    moves.append(Move((row, col), (row-1, col), self.board))
                    if row == 6 and self.board[row-2][col] == '--': # 2 sq starting move
                        moves.append(Move((row, col), (row-2, col), self.board))
            
            # captures
            if col > 0: # not at the left most column
                if self.board[row-1][col-1][0] == 'b': # capture to left diagonal
                    if not piecePinned or pinDirection == (-1,-1):
                        moves.append(Move((row, col), (row-1, col-1), self.board))
            if col < 7: # not at the right most column
                if self.board[row-1][col+1][0] == 'b': # capture to right diagonal
                    if not piecePinned or pinDirection == (-1,1):
                        moves.append(Move((row, col), (row-1, col+1), self.board))
            
        else: # black pawn
            if self.board[row+1][col] == '--': # 1 sq advancing
                if not piecePinned or pinDirection == (1,0):
                    moves.append(Move((row, col), (row+1, col), self.board))
                    if row == 1 and self.board[row+2][col] == '--': # 2 sq starting move
                        moves.append(Move((row, col), (row+2, col), self.board))

            # captures
            if col > 0: # not at the left most column
                if self.board[row+1][col-1][0] == 'w': # capture to left diagonal
                    if not piecePinned or pinDirection == (1,-1):
                        moves.append(Move((row, col), (row+1, col-1), self.board))
            if col < 7: # not at the right most column
                if self.board[row+1][col+1][0] == 'w': # capture to left diagonal
                    if not piecePinned or pinDirection == (1,1):
                        moves.append(Move((row, col), (row+1, col+1), self.board))

    def getRookMoves(self, row, col, moves):
        # check if current rook(/queen) is pinned
        piecePinned = False
        pinDirection = ()
        for i in range(len(self.pins)-1, -1, -1):
            if self.pins[i][0] == row and self.pins[i][1] == col:
                piecePinned = True
                pinDirection = (self.pins[i][2], self.pins[i][3])
                if self.board[row][col][1] != 'Q': # only remove if rook, queen also needs to check bishop moves
                    self.pins.remove(self.pins[i])
                break

        enemyPieceColour = 'b' if self.whiteToMove else 'w'
        directions = ((-1,0), (0,-1), (1,0), (0,1)) # up, left, down, right
        for direction in directions:
            for i in range(1, 8): # max 7 possible squares in any direction
                targetRow = row + direction[0]*i
                targetCol = col + direction[1]*i

                if 0 <= targetRow < 8 and 0 <= targetCol < 8: # on board
                    if not piecePinned or pinDirection == direction or pinDirection == (-direction[0], -direction[1]):
                        targetPieceColour = self.board[targetRow][targetCol][0]
                        if targetPieceColour == '-': # empty sq
                            moves.append(Move((row, col), (targetRow, targetCol), self.board))
                        elif targetPieceColour == enemyPieceColour:
                            moves.append(Move((row, col), (targetRow, targetCol), self.board))
                            break # cant jump over piece
                        else: # same colour piece
                            break # cant take, cant jump over
                else: # off board
                    break

    def getKnightMoves(self, row, col, moves):
        # check if current knight is pinned
        piecePinned = False
        for i in range(len(self.pins)-1, -1, -1):
            if self.pins[i][0] == row and self.pins[i][1] == col:
                piecePinned = True
                self.pins.remove(self.pins[i])
                break
        
        allyPieceColour = 'w' if self.whiteToMove else 'b'
        # knights move in L shape
        directions = ((2,1), (2,-1), (1,2), (-1,2), (-2,1), (-2,-1), (1,-2), (-1,-2))
        for direction in directions:
            targetRow = row + direction[0]
            targetCol = col + direction[1]

            if 0 <= targetRow < 8 and 0 <= targetCol < 8: # on board
                if not piecePinned:
                    targetPieceColour = self.board[targetRow][targetCol][0]
                    if targetPieceColour != allyPieceColour: # not own piece
                        moves.append(Move((row, col), (targetRow, targetCol), self.board))

    def getBishopMoves(self, row, col, moves):
        # check if current bishop(/queen) is pinned
        piecePinned = False
        pinDirection = ()
        for i in range(len(self.pins)-1, -1, -1):
            if self.pins[i][0] == row and self.pins[i][1] == col:
                piecePinned = True
                pinDirection = (self.pins[i][2], self.pins[i][3])
                self.pins.remove(self.pins[i])
                break

        enemyPieceColour = 'b' if self.whiteToMove else 'w'
        directions = ((1,1), (1,-1), (-1,1), (-1,-1)) # right+up, right+down, left+up, left+down
        for direction in directions:
            for i in range(1, 8): # max 7 possible squares in any direction
                targetRow = row + direction[0]*i
                targetCol = col + direction[1]*i

                if 0 <= targetRow < 8 and 0 <= targetCol < 8: # on board
                    if not piecePinned or pinDirection == direction or pinDirection == (-direction[0], -direction[1]):
                        targetPieceColour = self.board[targetRow][targetCol][0]
                        if targetPieceColour == '-': # empty sq
                            moves.append(Move((row, col), (targetRow, targetCol), self.board))
                        elif targetPieceColour == enemyPieceColour:
                            moves.append(Move((row, col), (targetRow, targetCol), self.board))
                            break # cant jump over piece
                        else: # same colour piece
                            break # cant take, cant jump over
                else: # off board
                    break

    def getQueenMoves(self, row, col, moves):
        # queen is a mixture of rook and bishop so add both their moves for the queen square
        self.getRookMoves(row, col, moves)
        self.getBishopMoves(row, col, moves)

    def getKingMoves(self, row, col, moves):
        allyPieceColour = 'w' if self.whiteToMove else 'b'
        # king can move to 1 sq in any direction
        kingMoves = ((-1,1), (0,1), (1,1), (1,0), (1,-1), (0,-1), (-1,-1), (-1,0))
        for i in range(8):
            targetRow = row + kingMoves[i][0]
            targetCol = col + kingMoves[i][1]

            if 0 <= targetRow < 8 and 0 <= targetCol < 8: # on board
                targetPieceColour = self.board[targetRow][targetCol][0]
                if targetPieceColour != allyPieceColour: # empty or opp piece
                    # temporarily show king location to b at target sq
                    if allyPieceColour == 'w':
                        self.whiteKingLocation = (targetRow, targetCol)
                    else:
                        self.blackKingLocation = (targetRow, targetCol)
                    # look if the king would b in check in the target sq
                    inCheck, pins, checks = self.checkForPinsAndChecks()
                    if not inCheck: # if sq safe, add move
                        moves.append(Move((row, col), (targetRow, targetCol), self.board))
                    # reset king location
                    if allyPieceColour == 'w':
                        self.whiteKingLocation = (row, col)
                    else:
                        self.blackKingLocation = (row, col)

class Move():
    ranksToRows = {'1': 7, '2': 6, '3': 5, '4': 4, '5': 3, '6': 2, '7': 1, '8': 0}
    rowsToRanks = {v: k for k, v in ranksToRows.items()} # copies the prev dict while swapping keys and values
    filesToCols = {'a': 0, 'b': 1, 'c': 2, 'd': 3, 'e': 4, 'f': 5, 'g': 6, 'h': 7}
    colsToFiles = {v: k for k, v in filesToCols.items()}

    def __init__(self, startSq, endSq, board):
        self.startRow = startSq[0]
        self.startCol = startSq[1]
        self.endRow = endSq[0]
        self.endCol = endSq[1]
        self.pieceMoved = board[self.startRow][self.startCol]
        self.pieceCaptured = board[self.endRow][self.endCol]

        self.moveID = self.startRow*1000 + self.startCol*100 + self.endRow*10 + self.endCol

    def __eq__(self, other):
        # this will override == method in "if move in validMoves:"
        # this will only compare moveID instead of whole Move object
        # so if starting and ending square is same, move is allowed
        if isinstance(other, Move):
            return self.moveID == other.moveID
        return False

    def getChessNotation(self):
        moveNotation = ''
        if self.pieceMoved[1] != 'P':
            moveNotation += self.pieceMoved[1]
        if self.pieceCaptured != '--':
            if self.pieceMoved[1] == 'P':
                moveNotation += self.colsToFiles[self.startCol]
            moveNotation += 'x'
        moveNotation += self.getRankFile(self.endRow, self.endCol)
        return moveNotation

    def getRankFile(self, row, col):
        return self.colsToFiles[col] + self.rowsToRanks[row]

if __name__ == '__main__':
    print('Wrong file doofus!')