

class ConnectFour:
    def __init__(self, rows=4, cols=4, connect=3, player='X'):
        self.rows = rows
        self.cols = cols
        self.connect = connect
        self.board = [[None]*cols for _ in range(rows)]
        self.player = player  # 'X' (max) or 'O' (min)

    def copy(self):
        new_state = ConnectFour(self.rows, self.cols, self.connect, self.player)
        new_state.board = [row[:] for row in self.board]
        return new_state

    def legal_actions(self):
        return [c for c in range(self.cols) if self.board[0][c] is None]

    def apply_action(self, col):
        new_state = self.copy()
        for r in reversed(range(self.rows)):
            if new_state.board[r][col] is None:
                new_state.board[r][col] = self.player
                break
        new_state.player = 'O' if self.player == 'X' else 'X'
        return new_state

    def winner(self):
        # Check rows, cols, diagonals for connect-in-a-row
        for r in range(self.rows):
            for c in range(self.cols):
                if self.board[r][c] is None:
                    continue
                if self.check_line(r, c):
                    return self.board[r][c]
        return None

    def check_line(self, r, c):
        # Count consecutive pieces of the same player in both directions.
        if self.board[r][c] is None:
            return False
        player = self.board[r][c]
        directions = [(1,0),(0,1),(1,1),(1,-1)]
        for dr, dc in directions:
            count = 1
            # forward direction
            for i in range(1, self.connect):
                rr, cc = r + dr*i, c + dc*i
                if 0 <= rr < self.rows and 0 <= cc < self.cols and self.board[rr][cc] == player:
                    count += 1
                else:
                    break
            # backward direction
            for i in range(1, self.connect):
                rr, cc = r - dr*i, c - dc*i
                if 0 <= rr < self.rows and 0 <= cc < self.cols and self.board[rr][cc] == player:
                    count += 1
                else:
                    break
            if count >= self.connect:
                return True
        return False

    def is_terminal(self):
        return self.winner() is not None or all(self.board[0][c] is not None for c in range(self.cols))

    def utility(self):
        w = self.winner()
        if w == 'X': return 1
        if w == 'O': return -1
        return 0

    def display(self):
        for row in self.board:
            print(" | ".join(cell if cell else ' ' for cell in row))
        print("-"* (self.cols*4-1))

# def play_game():
#     game = ConnectFour(rows=4, cols=4, connect=3, player='X')
#     print("Welcome to Connect Four (4x4, connect 3)!")
#     game.display()

#     while not game.is_terminal():
#         print(f"Player {game.player}'s turn.")
#         legal = game.legal_actions()
#         print(f"Legal moves: {legal}")

#         # Ask for input until valid
#         while True:
#             try:
#                 col = int(input("Choose a column: "))
#                 if col in legal:
#                     break
#                 else:
#                     print("Invalid move. Try again.")
#             except ValueError:
#                 print("Please enter a valid number.")

#         game = game.apply_action(col)
#         game.display()

#     # Game over
#     winner = game.winner()
#     if winner:
#         print(f"Game over! Player {winner} wins!")
#     else:
#         print("Game over! It's a draw.")

# if __name__ == "__main__":
#     play_game()
import math

def evaluate_board(state):
    """Heuristic evaluation for non-terminal states."""
    # If terminal, return a large value for win/loss.
    w = state.winner()
    if w == 'X':
        return 10000
    if w == 'O':
        return -10000

    score = 0
    directions = [(1,0),(0,1),(1,1),(1,-1)]

    # Center control bonus
    center_col = state.cols // 2
    for r in range(state.rows):
        if state.board[r][center_col] == 'X':
            score += 3
        elif state.board[r][center_col] == 'O':
            score -= 3

    # For each possible window of length `connect`, evaluate potential
    for r in range(state.rows):
        for c in range(state.cols):
            for dr, dc in directions:
                cells = []
                for i in range(state.connect):
                    rr, cc = r + dr*i, c + dc*i
                    if 0 <= rr < state.rows and 0 <= cc < state.cols:
                        cells.append(state.board[rr][cc])
                    else:
                        cells = []
                        break
                if not cells:
                    continue
                count_x = cells.count('X')
                count_o = cells.count('O')
                if count_x > 0 and count_o > 0:
                    continue
                if count_x > 0:
                    # more pieces in window -> exponentially more valuable
                    score += 10 ** count_x
                if count_o > 0:
                    score -= 10 ** count_o

    return score


def minimax(state, depth, alpha, beta, maximizing_player):
    # Terminal state
    if state.is_terminal():
        return state.utility() * 10000, None
    if depth == 0:
        return evaluate_board(state), None

    actions = state.legal_actions()
    if not actions:
        return evaluate_board(state), None

    if maximizing_player:  # Player X (max)
        max_eval = -math.inf
        best_action = None
        for action in actions:
            child = state.apply_action(action)
            val, _ = minimax(child, depth - 1, alpha, beta, False)
            if val > max_eval:
                max_eval = val
                best_action = action
            alpha = max(alpha, val)
            if beta <= alpha:
                break
        return max_eval, best_action
    else:  # Player O (min)
        min_eval = math.inf
        best_action = None
        for action in actions:
            child = state.apply_action(action)
            val, _ = minimax(child, depth - 1, alpha, beta, True)
            if val < min_eval:
                min_eval = val
                best_action = action
            beta = min(beta, val)
            if beta <= alpha:
                break
        return min_eval, best_action


def play_game_vs_ai():
    game = ConnectFour(rows=4, cols=4, connect=3, player='X')
    print("Welcome to Connect Four (4x4, connect 3)!")
    game.display()

    while not game.is_terminal():
        if game.player == 'X':  # Human
            print(f"Player {game.player}'s turn.")
            legal = game.legal_actions()
            print(f"Legal moves: {legal}")

            while True:
                try:
                    col = int(input("Choose a column: "))
                    if col in legal:
                        break
                    else:
                        print("Invalid move. Try again.")
                except ValueError:
                    print("Please enter a valid number.")

            game = game.apply_action(col)
        else:  # AI (Player O)
            print("AI is thinking...")
            _, col = minimax(game, depth=5, alpha=-math.inf, beta=math.inf, maximizing_player=False)
            game = game.apply_action(col)
            print(f"AI chooses column {col}")

        game.display()

    winner = game.winner()
    if winner:
        print(f"Game over! Player {winner} wins!")
    else:
        print("Game over! It's a draw.")


if __name__ == "__main__":
    play_game_vs_ai()
