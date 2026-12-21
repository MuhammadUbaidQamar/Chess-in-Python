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
        # Algorithm 1 (inefficient)
        # get all possible current moves
        moves = self.getAllPossibleMoves()
        # go through all moves and make the moves 
        for i in range(len(moves)-1, -1, -1): # go backwards becoz removing elements shifts indexes
            self.makeMove(moves[i]) # make each move, switches turn too
            self.whiteToMove = not self.whiteToMove # turn switch to consider checks only for own piece

            if self.inCheck(): # this gets opponents moves and then checks if king in check
                # moves.remove(moves[i]) # remove this move from possible moves becoz invalid
                del moves[i]

            self.whiteToMove = not self.whiteToMove # turn switch back
            self.undoMove() # undo move to reset board state, switch turns too resetting back to normal

        if len(moves) == 0: # no valid moves if checkmate/stalemate
            if self.inCheck():
                self.checkmate = True
            else:
                self.stalemate = True
        else:
            self.checkmate = False
            self.stalemate = False
        print('checkmate:', self.checkmate, ' stalemate:', self.stalemate)
        return moves

    def inCheck(self): # checks if current player is in check
        if self.whiteToMove:
            return self.squareUnderAttack(self.whiteKingLocation[0], self.whiteKingLocation[1])
        else:
            return self.squareUnderAttack(self.blackKingLocation[0], self.blackKingLocation[1])

    def squareUnderAttack(self, row, col): # determines if enemy can attack square(row, col)
        self.whiteToMove = not self.whiteToMove # switch turn
        oppMoves = self.getAllPossibleMoves() # get all moves of opponent
        self.whiteToMove = not self.whiteToMove # switch turn again back to original

        for move in oppMoves:
            if move.endRow == row and move.endCol == col: # if that sq is in possible opp moves
                return True
        return False # if sq not in possible opp moves

    def getAllPossibleMoves(self): # gets all possible moves by all pieces, regardless of checks
        moves = []
        for row in range(len(self.board)):
            for col in range(len(self.board[row])):
                turn = self.board[row][col][0] # 'w' or 'b' or '-'
                if (turn == 'w' and self.whiteToMove) or (turn == 'b' and not self.whiteToMove):
                    piece = self.board[row][col][1] # gets piece type
                    self.moveFunctions[piece](row, col, moves) # runs the function based on piece type

        return moves

    def getPawnMoves(self, row, col, moves):
        if self.whiteToMove: # white pawn
            if self.board[row-1][col] == '--': # 1 sq advancing
                moves.append(Move((row, col), (row-1, col), self.board))
                if row == 6 and self.board[row-2][col] == '--': # 2 sq starting move
                    moves.append(Move((row, col), (row-2, col), self.board))
            if col > 0: # not at the left most column
                if self.board[row-1][col-1][0] == 'b': # capture to left diagonal
                    moves.append(Move((row, col), (row-1, col-1), self.board))
            if col < 7: # not at the right most column
                if self.board[row-1][col+1][0] == 'b': # capture to right diagonal
                    moves.append(Move((row, col), (row-1, col+1), self.board))
        else: # black pawn
            if self.board[row+1][col] == '--': # 1 sq advancing
                moves.append(Move((row, col), (row+1, col), self.board))
                if row == 1 and self.board[row+2][col] == '--': # 2 sq starting move
                    moves.append(Move((row, col), (row+2, col), self.board))
            if col > 0: # not at the left most column
                if self.board[row+1][col-1][0] == 'w': # capture to left diagonal
                    moves.append(Move((row, col), (row+1, col-1), self.board))
            if col < 7: # not at the right most column
                if self.board[row+1][col+1][0] == 'w': # capture to left diagonal
                    moves.append(Move((row, col), (row+1, col+1), self.board))

    def getRookMoves(self, row, col, moves):
        ''' My solution, can b improved
        if self.whiteToMove:
            eat_piece = 'b'
        else:
            eat_piece = 'w'
        if row > 0: # not on top most row, check for moves upwards
            square_jumped = 1
            while (row - square_jumped) >= 0:
                if self.board[row-square_jumped][col] == '--':
                    moves.append(Move((row, col), (row-square_jumped, col), self.board))
                elif self.board[row-square_jumped][col][0] == eat_piece:
                    moves.append(Move((row, col), (row-square_jumped, col), self.board))
                    break # takes piece but cannot jump over piece
                else:
                    break # cannot take same colour piece
                square_jumped += 1
        if row < 7: # not on bottom most row, check for moves downwards
            square_jumped = 1
            while (row + square_jumped) <= 7:
                if self.board[row+square_jumped][col] == '--':
                    moves.append(Move((row, col), (row+square_jumped, col), self.board))
                elif self.board[row+square_jumped][col][0] == eat_piece:
                    moves.append(Move((row, col), (row+square_jumped, col), self.board))
                    break
                else:
                    break
                square_jumped += 1
        if col < 7: # not on right most col, check for moves to right
            square_jumped = 1
            while (col + square_jumped) <= 7:
                if self.board[row][col+square_jumped] == '--':
                    moves.append(Move((row, col), (row, col+square_jumped), self.board))
                elif self.board[row][col+square_jumped][0] == eat_piece:
                    moves.append(Move((row, col), (row, col+square_jumped), self.board))
                    break
                else:
                    break
                square_jumped += 1
        if col > 0: # not on left most col, check for moves to left
            square_jumped = 1
            while (col - square_jumped) >= 0:
                if self.board[row][col-square_jumped] == '--':
                    moves.append(Move((row, col), (row, col-square_jumped), self.board))
                elif self.board[row][col-square_jumped][0] == eat_piece:
                    moves.append(Move((row, col), (row, col-square_jumped), self.board))
                    break
                else:
                    break
                square_jumped += 1
        '''
        # better solution by yt guy
        enemyPieceColour = 'b' if self.whiteToMove else 'w'
        directions = ((-1,0), (0,-1), (1,0), (0,1)) # up, left, down, right
        for direction in directions:
            for i in range(1, 8): # max 7 possible squares in any direction
                targetRow = row + direction[0]*i
                targetCol = col + direction[1]*i

                if 0 <= targetRow < 8 and 0 <= targetCol < 8: # on board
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
        enemyPieceColour = 'b' if self.whiteToMove else 'w'
        # knights move in L shape
        directions = ((2,1), (2,-1), (1,2), (-1,2), (-2,1), (-2,-1), (1,-2), (-1,-2))
        for direction in directions:
            targetRow = row + direction[0]
            targetCol = col + direction[1]

            if 0 <= targetRow < 8 and 0 <= targetCol < 8: # on board
                targetPieceColour = self.board[targetRow][targetCol][0]
                if targetPieceColour == '-': # empty sq
                    moves.append(Move((row, col), (targetRow, targetCol), self.board))
                elif targetPieceColour == enemyPieceColour:
                    moves.append(Move((row, col), (targetRow, targetCol), self.board))

    def getBishopMoves(self, row, col, moves):
        enemyPieceColour = 'b' if self.whiteToMove else 'w'
        directions = ((1,1), (1,-1), (-1,1), (-1,-1)) # right+up, right+down, left+up, left+down
        for direction in directions:
            for i in range(1, 8): # max 7 possible squares in any direction
                targetRow = row + direction[0]*i
                targetCol = col + direction[1]*i

                if 0 <= targetRow < 8 and 0 <= targetCol < 8: # on board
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
        enemyPieceColour = 'b' if self.whiteToMove else 'w'
        # king can move to 1 sq in any direction
        kingMoves = ((-1,1), (0,1), (1,1), (1,0), (1,-1), (0,-1), (-1,-1), (-1,0))
        for i in range(8):
            targetRow = row + kingMoves[i][0]
            targetCol = col + kingMoves[i][1]

            if 0 <= targetRow < 8 and 0 <= targetCol < 8: # on board
                targetPieceColour = self.board[targetRow][targetCol][0]
                if targetPieceColour == '-': # empty sq
                    moves.append(Move((row, col), (targetRow, targetCol), self.board))
                elif targetPieceColour == enemyPieceColour:
                    moves.append(Move((row, col), (targetRow, targetCol), self.board))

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