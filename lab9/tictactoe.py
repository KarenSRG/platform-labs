"""
Tic Tac Toe Player
"""

import copy
import math

X = "X"
O = "O"
EMPTY = None


def initial_state():
    """Returns starting state of the board."""
    return [[EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY]]


def player(board):
    """Returns player who has the next turn on a board."""
    x_count = sum(row.count(X) for row in board)
    o_count = sum(row.count(O) for row in board)
    return X if x_count <= o_count else O


def actions(board):
    """Returns set of all possible actions (i, j) available on the board."""
    return {(i, j) for i in range(3) for j in range(3) if board[i][j] is EMPTY}


def result(board, action):
    """Returns the board that results from making move (i, j) on the board."""
    i, j = action
    if board[i][j] is not EMPTY:
        raise Exception("Invalid action")
    new_board = copy.deepcopy(board)
    new_board[i][j] = player(board)
    return new_board


def winner(board):
    """Returns the winner of the game, if there is one."""
    lines = []
    lines.extend(board)
    lines.extend([[board[r][c] for r in range(3)] for c in range(3)])
    lines.append([board[i][i] for i in range(3)])
    lines.append([board[i][2 - i] for i in range(3)])

    for line in lines:
        if line[0] is not EMPTY and line.count(line[0]) == 3:
            return line[0]
    return None


def terminal(board):
    """Returns True if game is over, False otherwise."""
    if winner(board) is not None:
        return True
    return all(cell is not EMPTY for row in board for cell in row)


def utility(board):
    """Returns 1 if X has won, -1 if O has won, 0 otherwise."""
    w = winner(board)
    if w == X:
        return 1
    if w == O:
        return -1
    return 0


def minimax(board):
    """Returns the optimal action for the current player on the board."""
    if terminal(board):
        return None

    current = player(board)

    def max_value(state, alpha, beta):
        if terminal(state):
            return utility(state), None
        v, best = -math.inf, None
        for action in actions(state):
            min_v, _ = min_value(result(state, action), alpha, beta)
            if min_v > v:
                v, best = min_v, action
            alpha = max(alpha, v)
            if alpha >= beta:
                break
        return v, best

    def min_value(state, alpha, beta):
        if terminal(state):
            return utility(state), None
        v, best = math.inf, None
        for action in actions(state):
            max_v, _ = max_value(result(state, action), alpha, beta)
            if max_v < v:
                v, best = max_v, action
            beta = min(beta, v)
            if alpha >= beta:
                break
        return v, best

    if current == X:
        _, move = max_value(board, -math.inf, math.inf)
    else:
        _, move = min_value(board, -math.inf, math.inf)
    return move
