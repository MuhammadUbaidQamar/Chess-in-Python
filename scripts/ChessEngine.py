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
        self.whiteToMove = True
        self.moveLog = []

    def makeMove(self, move):
        self.board[move.startRow][move.startCol] = "--"
        self.board[move.endRow][move.endCol] = move.pieceMoved
        self.moveLog.append(move)
        self.whiteToMove = not self.whiteToMove

    def undoMove(self):
        if len(self.moveLog) > 0:
            move = self.moveLog.pop() # removes the last element and stores into move
            self.board[move.startRow][move.startCol] = move.pieceMoved
            self.board[move.endRow][move.endCol] = move.pieceCaptured
            self.whiteToMove = not self.whiteToMove

    def getValidMoves(self):
        return self.getAllPossibleMoves()

    def getAllPossibleMoves(self):
        moves = []

        #TEST MOVES - actual moves will be added by other functions
        moves.append(Move((6, 4), (4, 4), self.board))
        moves.append(Move((1, 4), (3, 4), self.board))
        moves.append(Move((7, 6), (5, 5), self.board))
        moves.append(Move((0, 1), (2, 2), self.board))
        moves.append(Move((7, 5), (4, 2), self.board))
        moves.append(Move((0, 6), (2, 5), self.board))
        moves.append(Move((6, 3), (4, 3), self.board))
        moves.append(Move((1, 5), (2, 5), self.board))
        moves.append(Move((7, 4), (7, 6), self.board))
        moves.append(Move((0, 4), (0, 6), self.board))

        for row in range(len(self.board)):
            for col in range(len(self.board[row])):
                turn = self.board[row][col][0] # 'w' or 'b' or '-'
                if (turn == 'w' and self.whiteToMove) and (turn == 'b' and not(self.whiteToMove)):
                    piece = self.board[row][col][1]

                    # check for each piece type
                    if piece == 'p':
                        self.getPawnMoves(row, col, moves)
                    elif piece == 'R':
                        self.getRookMoves(row, col, moves)
                    elif piece == 'N':
                        self.getKnightMoves(row, col, moves)
                    elif piece == 'B':
                        self.getBishopMoves(row, col, moves)
                    elif piece == 'Q':
                        self.getQueenMoves(row, col, moves)
                    elif piece == 'K':
                        self.getKingMoves(row, col, moves)

        return moves

    def getPawnMoves(self, row, col, moves):
        pass

    def getRookMoves(self, row, col, moves):
        pass

    def getKnightMoves(self, row, col, moves):
        pass

    def getBishopMoves(self, row, col, moves):
        pass

    def getQueenMoves(self, row, col, moves):
        pass

    def getKingMoves(self, row, col, moves):
        pass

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
        print('moveID: ', self.moveID)

    def __eq__(self, other):
        # this will override == method in "if move in validMoves:"
        # this will only compare moveID instead of whole Move object
        # 
        if isinstance(other, Move):
            return self.moveID == other.moveID
        return False

    def getChessNotation(self):
        return self.getRankFile(self.startRow, self.startCol) + self.getRankFile(self.endRow, self.endCol)

    def getRankFile(self, row, col):
        return self.colsToFiles[col] + self.rowsToRanks[row]