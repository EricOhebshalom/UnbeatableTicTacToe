import numpy as np
import pygame
import time
import random
import sys

#represents blank spaces and tie games. One character because it looks better in test arrays with 1 and 0
B = -1

#checks if a game has ended and returns who won, B if tie, or None if game is not in a terminal state
def isEnd(board):
    # Check rows
    for row in board:
        if row[0] != B and np.all(row == row[0]):
            return row[0]
    # Check columns
    for col in board.T:
        if col[0] != B and np.all(col == col[0]):
            return col[0]
    #check diagonal
    if(board[0][0] != B and board[0][0] == board[1][1] == board[2][2]):
        return board[0][0]
    if(board[2][0] != B and board[2][0] == board[1][1] == board[0][2]):
        return board[2][0]
    #return -1 if no more blank spaces to represent tie
    if(not B in board):
        return B
    #return None to represent continued states
    return None

#generates all possible symmetries
def generateSymmetries(board):
    return np.array([
        board,
        np.rot90(board, 1),
        np.rot90(board, 2),
        np.rot90(board, 3),
        np.fliplr(board),
        np.flipud(board),
        np.fliplr(np.rot90(board, 1)),
        np.flipud(np.rot90(board, 1)),
    ])

#represents who wins in a given state assuming perfect play
endFound = {}

#always use generateWinner when implementing winners to also put in all symmetries
def generateWinner(board, winner):
    for sym in generateSymmetries(board): 
        endFound[sym.tobytes()] = winner  

#represents if a game state or one of its symmetries have been found
found = {}

#represents all the states of the previous turns
oldStates = {}

#represents all the states of the current turn
newStates = {}

#all states from all number of turns including the blank space in first index
allStates = [{} for _ in range(10)]

#puts in a game state and all of its symmetries 
def putIn(board):
    copy = board.copy()
    #put in all symmetries 
    for sym in generateSymmetries(board):        
        found[sym.tobytes()] = copy

    winner = isEnd(board) 

    #add if game can continue
    if winner == None:
        newStates[board.tobytes()] = copy
    else:
        generateWinner(board, winner)
    return winner

#Blank board
start = np.full((3, 3), B)

#for testing. Edit this to change start position 
start = np.array([
    [B, B, B],
    [B, B, B],
    [B, B, B],
])

putIn(start)

#if there are already shapes on the board, start turn later
startTurn = 0
for i in range(3):
    for j in range(3):
        if start[i][j] != B:
            startTurn += 1

for turn in range(startTurn, 10):
    player = turn % 2

    #preserve all states
    allStates[turn] = oldStates
    oldStates = newStates
    newStates = {}

    #get all states that havent terminated yet
    for state in oldStates.values():
        hasWon = None
        for i in range(3):
            for j in range(3):
                if state[i][j] == B:
                    next = state.copy()
                    next[i][j] = player

                    if next.tobytes() not in found:
                        if(putIn(next)) != None:
                            if(hasWon != player):
                                hasWon = endFound[next.tobytes()] 
                        
                    if next.tobytes() in endFound:
                        if(hasWon != player):
                            hasWon = endFound[next.tobytes()]

        if hasWon != None:
            generateWinner(state, hasWon)
    
#prioritizes winning over ties and ties over losing 
priority = {
        None : -1,
        #opponent: 0,
        B: 1,
        #player: 2
    }

#represents what's the best move to make for each state
bestNext = {}

#backpropagation
for turn in range(8, -1, -1):
    #change player and priority values
    opponent = turn % 2
    player = (turn + 1) % 2 
    priority[opponent] = 0
    priority[player] = 2
    
    for state in allStates[turn].values():
        if state.tobytes() not in endFound:
            hasWon = None
            goodNext = []
            for i in range(3):
                for j in range(3):
                    if state[i][j] == B:
                        next = state.copy()
                        next[i][j] = player 
                        if next.tobytes() in endFound:
                            if(priority[hasWon] < priority[endFound[next.tobytes()]]):
                                hasWon = endFound[next.tobytes()]
                                goodNext = [next]
                            
                            elif(priority[hasWon] == priority[endFound[next.tobytes()]]):
                                hasWon = endFound[next.tobytes()]
                                goodNext.append(next)

            if hasWon != None:
                generateWinner(state, hasWon)
                stateSym = generateSymmetries(state)
                #randomly chooses if multiple bests
                bestNextSym = generateSymmetries(goodNext[random.randint(0, len(goodNext) - 1)])
                for i in range(len(stateSym)):
                    bestNext[stateSym[i].tobytes()] = bestNextSym[i]
    

#pygame constants
SIDESIZE = 500
LINE_WIDTH = 5
SQUARE_SIZE = SIDESIZE // 3
CROSS_SIZE = SQUARE_SIZE // 4
CROSS_WIDTH = SQUARE_SIZE // 7
SLEEPTIME = 1

# Colors
BG_COLOR = (28, 170, 156)
LINE_COLOR = (23, 145, 135)
CIRCLE_COLOR = (239, 231, 200) 
CROSS_COLOR = (84, 84, 84) 
HOVER_COLOR = tuple(x / 2 for x in BG_COLOR) 

pygame.init()
pygame.display.set_caption('Tic Tac Toe')
#print(start)
screen = pygame.display.set_mode((SIDESIZE, SIDESIZE))

def removeHover(screen, centerX, centerY):
    pygame.draw.circle(screen, BG_COLOR, center=(centerX, centerY), radius=SQUARE_SIZE/3)

#draws board pieces
def drawBoard(board, screen):
    for i in range(3):
        for j in range(3):
            centerX = j * SQUARE_SIZE + SQUARE_SIZE // 2
            centerY = i * SQUARE_SIZE + SQUARE_SIZE // 2
            removeHover(screen, centerX, centerY)

            #draw cross
            if(board[i][j] == 0):
                pygame.draw.line(screen, CROSS_COLOR, (centerX - CROSS_SIZE, centerY - CROSS_SIZE), (centerX + CROSS_SIZE, centerY + CROSS_SIZE), CROSS_WIDTH)
                pygame.draw.line(screen, CROSS_COLOR, (centerX - CROSS_SIZE, centerY + CROSS_SIZE), (centerX + CROSS_SIZE, centerY - CROSS_SIZE), CROSS_WIDTH)
            #draw circle
            if(board[i][j] == 1):
                pygame.draw.circle(screen, CIRCLE_COLOR, center=(centerX, centerY), radius=SQUARE_SIZE/3)
                pygame.draw.circle(screen, BG_COLOR, center=(centerX, centerY), radius=SQUARE_SIZE/4)
    pygame.display.update()

#draws the lines separating squares
def draw_lines(screen):
    for i in range(1, 3):
        pygame.draw.line(screen, LINE_COLOR, (0, i * SQUARE_SIZE), (SIDESIZE, i * SQUARE_SIZE), LINE_WIDTH)
        pygame.draw.line(screen, LINE_COLOR, (i * SQUARE_SIZE, 0), (i * SQUARE_SIZE, SIDESIZE), LINE_WIDTH)

def drawHover(board, screen, hoveredRow, hoveredCol):
    if(board[hoveredRow][hoveredCol] == B):
        #removes any previously drawn hover
        for i in range(3):
            for j in range(3):
                if(board[i][j] == B):    
                    centerX = j * SQUARE_SIZE + SQUARE_SIZE // 2
                    centerY = i * SQUARE_SIZE + SQUARE_SIZE // 2
                    removeHover(screen, centerX, centerY)

        centerX = hoveredCol * SQUARE_SIZE + SQUARE_SIZE // 2
        centerY = hoveredRow * SQUARE_SIZE + SQUARE_SIZE // 2
        pygame.draw.circle(screen, HOVER_COLOR, center=(centerX, centerY), radius=SQUARE_SIZE/3)
        pygame.display.update()

def drawWinLine(board, screen):
    #0 for cross, 1 for circle
    colors = [tuple(x / 2 for x in CROSS_COLOR), tuple(x / 2 for x in CIRCLE_COLOR) ]
    #used to represent where to draw
    line = -1
    #check row. 0-2 represent row 
    index = 0
    for row in board:
        if row[0] != B and np.all(row == row[0]):
            line = index
            color = colors[row[0]]
        index += 1
    # Check columns. 3-5 represent col
    for col in board.T:
        if col[0] != B and np.all(col == col[0]):
            line = index
            color = colors[col[0]]
        index += 1
    #check diagonal. 6-7 represent diagonal
    if(board[0][0] != B and board[0][0] == board[1][1] == board[2][2]):
        line = index
        color = colors[board[0][0]]
    index += 1
    if(board[2][0] != B and board[2][0] == board[1][1] == board[0][2]):
        line = index
        color = colors[board[2][0]]

    #draws line
    if(line >= 0 and line <= 2):
        pygame.draw.line(screen, color, (0, line * SQUARE_SIZE + SQUARE_SIZE/2), (SIDESIZE, line * SQUARE_SIZE + SQUARE_SIZE/2), LINE_WIDTH * 2)
    if(line >= 3 and line <= 5):
        line -= 3
        pygame.draw.line(screen, color, (line * SQUARE_SIZE + SQUARE_SIZE/2, 0), (line * SQUARE_SIZE + SQUARE_SIZE/2, SIDESIZE), LINE_WIDTH * 2)
    if(line == 6):
        pygame.draw.line(screen, color, (0, 0), (SIDESIZE, SIDESIZE), LINE_WIDTH * 2)
    if(line == 7):
        pygame.draw.line(screen, color, (SIDESIZE, 0), (0, SIDESIZE), LINE_WIDTH * 2)
    pygame.display.update()   

#prints winner, draws line, and changes flag that stops the game
def endState(bestScore, board):
    if bestScore != None:
        if bestScore == HUMAN:
            print("You win")
        if bestScore == AI:
            print("AI wins")
        if bestScore == B:
            print("tie game")
        
        print("click screen to reset")
        drawBoard(board, screen)
        drawWinLine(board, screen)
        return True

#randomly decides who goes first
HUMAN = random.randint(0, 1)
AI = (HUMAN + 1) % 2

def main():
    screen.fill(BG_COLOR)
    draw_lines(screen)

    board = start.copy()
    
    drawBoard(board, screen)
    pygame.event.pump()

    count = startTurn
    
    if(HUMAN == count % 2):
        print("You go first")
    else:
        print("AI goes first")
    
    running = True
    gameOver = False
    if isEnd(board) != None:
        gameOver = endState(isEnd(board), board)
        
    #First AI move if you decide to go second
    elif(HUMAN != count % 2):
        time.sleep(SLEEPTIME)
        
        board = bestNext[board.tobytes()].copy()
        drawBoard(board, screen)       
        count += 1   

        if isEnd(board) != None:
            gameOver = endState(isEnd(board), board)
    
    hoveredRow = 0
    hoveredCol = 0

    while running:
        if not gameOver:
            #implement mouse hover over empty squares
            x, y = pygame.mouse.get_pos()
            testRow = max(0, min(2, (y // SQUARE_SIZE)))
            testCol = max(0, min(2, (x // SQUARE_SIZE)))
            if(board[testRow][testCol] == B):
                hoveredRow = testRow
                hoveredCol = testCol
            
            if(board[hoveredRow][hoveredCol] != B):
                for i in range(3):
                    for j in range(3):
                        if(board[i][j] == B):
                            hoveredCol = i
                            hoveredRow = j

            drawHover(board, screen, hoveredRow, hoveredCol)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            #reset game when clicked and game is already over
            elif event.type == pygame.MOUSEBUTTONDOWN and gameOver:
                return
            elif event.type == pygame.MOUSEBUTTONDOWN and not gameOver:
                if(board[hoveredRow][hoveredCol]) == B:
                    count += 1
                    #print(count)
                    board[hoveredRow][hoveredCol] = HUMAN
                    drawBoard(board, screen)
                    
                    if isEnd(board) != None:
                        gameOver = endState(isEnd(board), board)
                    
                    elif(board.tobytes() in bestNext and count <= 8 ):
                        time.sleep(SLEEPTIME)
                        board = bestNext[board.tobytes()].copy()
                        drawBoard(board, screen)  
                        count += 1
                        #print(count)
                    
                    #end state
                    else:
                        time.sleep(SLEEPTIME)
                        bestCopy = board
                        bestScore = B
                        for i in range(3):
                            for j in range(3):
                                if(board[i][j] == B):
                                    copy = board.copy()
                                    copy[i][j] = AI
                                    if bestScore != AI:
                                        bestScore = isEnd(copy)
                                        bestCopy = copy
                        board = bestCopy
                        gameOver = endState(bestScore, board)

if __name__ == "__main__":
    #while loop so that resetting is easy
    while(True):
        main()
