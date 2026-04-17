from flask import Flask, render_template, request, jsonify
import random

app = Flask(__name__)

board = [[' ' for _ in range(3)] for _ in range(3)]
current_player = 'X'
game_mode = 'computer'  # 'computer' or 'pvp'

def check_winner(board):
    for i in range(3):
        if board[i][0] == board[i][1] == board[i][2] != ' ':
            return board[i][0]
        if board[0][i] == board[1][i] == board[2][i] != ' ':
            return board[0][i]
    if board[0][0] == board[1][1] == board[2][2] != ' ':
        return board[0][0]
    if board[0][2] == board[1][1] == board[2][0] != ' ':
        return board[0][2]
    if all(cell != ' ' for row in board for cell in row):
        return "Draw"
    return None

def computer_move():
    # Try winning move
    for i in range(3):
        for j in range(3):
            if board[i][j] == ' ':
                board[i][j] = 'O'
                if check_winner(board) == 'O':
                    return
                board[i][j] = ' '
    # Block player
    for i in range(3):
        for j in range(3):
            if board[i][j] == ' ':
                board[i][j] = 'X'
                if check_winner(board) == 'X':
                    board[i][j] = 'O'
                    return
                board[i][j] = ' '
    # Random move
    empty_cells = [(i,j) for i in range(3) for j in range(3) if board[i][j] == ' ']
    if empty_cells:
        i,j = random.choice(empty_cells)
        board[i][j] = 'O'

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/set_mode', methods=['POST'])
def set_mode():
    global game_mode, board, current_player
    data = request.get_json()
    mode = data.get('mode')
    if mode not in ('computer', 'pvp'):
        return jsonify({"error": "Invalid mode"}), 400
    game_mode = mode
    # reset when mode changes (optional but usually desired)
    board = [[' ' for _ in range(3)] for _ in range(3)]
    current_player = 'X'
    return jsonify({"mode": game_mode, "board": board, "current_player": current_player})

@app.route('/move', methods=['POST'])
def move():
    global board, current_player
    data = request.get_json()
    row, col = data.get('row'), data.get('col')

    # basic validation
    if not isinstance(row, int) or not isinstance(col, int) or not (0 <= row < 3 and 0 <= col < 3):
        return jsonify({"error": "Invalid cell coordinates"}), 400

    if board[row][col] != ' ':
        return jsonify({"error":"Invalid move"}), 400

    # place player's move
    board[row][col] = current_player
    winner = check_winner(board)

    # if playing vs computer and human just moved (we assume human is 'X'), let computer play
    if game_mode == 'computer' and winner is None and current_player == 'X':
        computer_move()
        winner = check_winner(board)

    # Switch player only in PvP mode
    if game_mode == 'pvp':
        current_player = 'O' if current_player == 'X' else 'X'
    else:
        # keep human as 'X' in computer mode so UI expects human turn next
        current_player = 'X'

    return jsonify({"board": board, "winner": winner, "current_player": current_player})

@app.route('/reset', methods=['POST'])
def reset():
    global board, current_player
    board = [[' ' for _ in range(3)] for _ in range(3)]
    current_player = 'X'
    return jsonify({"board": board, "current_player": current_player, "mode": game_mode})

if __name__ == "__main__":
    app.run(debug=True)
