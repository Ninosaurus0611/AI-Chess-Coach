from flask import Flask, request, render_template
import chess.pgn
import io
import subprocess

app = Flask(__name__)

STOCKFISH_PATH = "C:\Users\ninod\OneDrive\Dingen Nino\Projecten\AI Chess Coach\stockfish.exe"

def analyze_position(fen):
    process = subprocess.Popen(
        [STOCKFISH_PATH],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True
    )

    process.stdin.write(f"position fen {fen}\n")
    process.stdin.write("go depth 12\n")
    process.stdin.flush()

    eval_score = 0
    best_move = None

    while True:
        line = process.stdout.readline()

        if "score cp" in line:
            eval_score = int(line.split("score cp")[1].strip()[0])

        if "bestmove" in line:
            best_move = line.split()[1]
            break

    process.stdin.write("quit\n")

    return best_move, eval_score


def classify_move(diff):
    diff = abs(diff)

    if diff < 20:
        return "Best 💡"
    elif diff < 80:
        return "Great 🔥"
    elif diff < 150:
        return "Good ✅"
    elif diff < 300:
        return "Inaccuracy ➖"
    elif diff < 600:
        return "Mistake ⚠️"
    else:
        return "Blunder ❌"


def explain_move(player_move, best_move, move_type):
    if "Blunder" in move_type or "Mistake" in move_type:
        style = "Explain like a strict chess coach. Focus on what went wrong and what was missed."
    else:
        style = "Explain like a grandmaster praising a strong move and the idea behind it."

    prompt = f"""
    {style}
    
    Player move: {player_move}
    Best move: {best_move}
    
    Explain:
    - The idea behind the move 
    - Why it's good or bad
    - What pattern to recognize next time 
    """

    result = subprocess.run(
        ["ollama", "run", "mistral"],
        input=prompt,
        text=True,
        capture_output=True
    )

    return result.stdout

@app.route("/", methods=["GET", "POST"])
def index():
    results = []

    if request.method == "POST":
        pgn_text = request.form["pgn"]
        game = chess.pgn.read_game(io.StringIO(pgn_text))

        board = game.board()

        for move in game.mainline_moves():
            fen = board.fen()

            best_move, eval_before = analyze_position(fen)

            board.push(move)

            _, eval_after = analyze_position(board.fen())

            diff = eval_after - eval_before
            move_type = classify_move(diff)

            explanation = explain_move(move.uci(), best_move, move_type)

            results.append({
                "move": move.uci(),
                "best": best_move,
                "type": move_type,
                "diff": diff,
                "explanation": explanation
            })

    return render_template("index.html", results=results)


app.run(host="0.0.0.0", port=5000, debug=True)

