"""
Text-based runner for Tic-Tac-Toe vs minimax AI.
"""

import tictactoe as ttt


def print_board(board):
    symbols = {ttt.X: "X", ttt.O: "O", ttt.EMPTY: " "}
    print()
    for i, row in enumerate(board):
        print(" " + " | ".join(symbols[c] for c in row))
        if i < 2:
            print("---+---+---")
    print()


def ask_human_move(board):
    while True:
        raw = input("Your move as 'row col' (0-2 each): ").strip().split()
        if len(raw) != 2:
            print("Enter two numbers, e.g. '1 2'.")
            continue
        try:
            i, j = int(raw[0]), int(raw[1])
        except ValueError:
            print("Numbers only.")
            continue
        if (i, j) not in ttt.actions(board):
            print("That cell is not available.")
            continue
        return (i, j)


def main():
    print("Tic-Tac-Toe vs Minimax AI")
    side = ""
    while side not in ("X", "O"):
        side = input("Play as X (first) or O (second)? ").strip().upper()

    human = ttt.X if side == "X" else ttt.O
    board = ttt.initial_state()

    while not ttt.terminal(board):
        print_board(board)
        if ttt.player(board) == human:
            move = ask_human_move(board)
        else:
            print("AI is thinking...")
            move = ttt.minimax(board)
            print(f"AI plays {move}")
        board = ttt.result(board, move)

    print_board(board)
    w = ttt.winner(board)
    if w is None:
        print("Tie game.")
    elif w == human:
        print("You won!")
    else:
        print("AI won.")


if __name__ == "__main__":
    main()
