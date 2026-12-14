from flask import Flask, render_template_string, request, jsonify
import random
import threading
import os

WINS = [
    (0,1,2), (3,4,5), (6,7,8),
    (0,3,6), (1,4,7), (2,5,8),
    (0,4,8), (2,4,6)
]

def winner(b):
    for a,c,d in WINS:
        if b[a] != " " and b[a] == b[c] == b[d]:
            return b[a]
    return None

def moves(b):
    return [i for i,v in enumerate(b) if v == " "]

def other(p):
    return "O" if p == "X" else "X"

def terminal(b):
    return winner(b) is not None or " " not in b

def minimax(b, turn, stats):
    stats[0] += 1
    w = winner(b)

    if w:
        return 1 if w == "X" else -1

    if " " not in b:
        return 0

    best = -2 if turn == "X" else 2

    for m in moves(b):
        b[m] = turn
        s = minimax(b, other(turn), stats)
        b[m] = " "

        best = max(best, s) if turn == "X" else min(best, s)

    return best

def alphabeta(b, turn, alpha, beta, stats):
    stats[0] += 1
    w = winner(b)

    if w:
        return 1 if w == "X" else -1

    if " " not in b:
        return 0

    if turn == "X":
        best = -2

        for m in moves(b):
            b[m] = turn
            best = max(best, alphabeta(b, "O", alpha, beta, stats))
            b[m] = " "

            alpha = max(alpha, best)

            if alpha >= beta:
                break

        return best

    best = 2

    for m in moves(b):
        b[m] = turn
        best = min(best, alphabeta(b, "X", alpha, beta, stats))
        b[m] = " "

        beta = min(beta, best)

        if alpha >= beta:
            break

    return best

def pick(agent, b, turn, stats):
    if agent == "random":
        return random.choice(moves(b))

    bm, bs = None, None

    for m in moves(b):
        b[m] = turn

        if agent == "minimax":
            s = minimax(b, other(turn), stats)
        else:
            s = alphabeta(b, other(turn), -2, 2, stats)

        b[m] = " "

        better = (
            bs is None or
            (turn == "X" and s > bs) or
            (turn == "O" and s < bs)
        )

        if better:
            bm, bs = m, s

    return bm


app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tic Tac Toe AI</title>

<style>
body {
    font-family: Arial;
    background: #0f172a;
    color: white;
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 100vh;
    margin: 0;
}

.card {
    background: #1e293b;
    padding: 20px;
    border-radius: 16px;
    width: 340px;
    text-align: center;
}

.board {
    display: grid;
    grid-template-columns: repeat(3,1fr);
    gap: 8px;
    margin: 20px 0;
}

.cell {
    aspect-ratio: 1;
    font-size: 48px;
    font-weight: bold;
    background: #334155;
    border: 2px solid #475569;
    border-radius: 12px;
    color: white;
    cursor: pointer;
}

.reset {
    background: #22c55e;
    color: black;
    font-weight: bold;
    width: 100%;
    padding: 12px;
    border: none;
    border-radius: 8px;
    cursor: pointer;
}

#status {
    font-size: 20px;
    font-weight: bold;
    margin: 10px;
}

select {
    padding: 6px;
    border-radius: 6px;
    margin: 4px;
}
</style>
</head>

<body>

<div class="card">

<h2>Tic Tac Toe AI</h2>

<div>
    You:
    <select id="human">
        <option value="X">X First</option>
        <option value="O">O Second</option>
    </select>

    AI:
    <select id="agent">
        <option value="alphabeta">AlphaBeta</option>
        <option value="minimax">Minimax</option>
        <option value="random">Random</option>
    </select>
</div>

<div id="status">Your turn!</div>

<div class="board" id="board"></div>

<button class="reset" onclick="resetGame()">New Game</button>

</div>

<script>

let board = [" "," "," "," "," "," "," "," "," "];
let human = "X";
let over = false;

const boardDiv = document.getElementById("board");
const statusDiv = document.getElementById("status");

function draw() {
    boardDiv.innerHTML = "";

    for (let i = 0; i < 9; i++) {
        let btn = document.createElement("button");

        btn.className = "cell";
        btn.innerText = board[i];

        btn.disabled = board[i] != " " || over;

        btn.onclick = function() {
            playerMove(i);
        };

        boardDiv.appendChild(btn);
    }
}

function checkWin(b) {
    const W = [
        [0,1,2], [3,4,5], [6,7,8],
        [0,3,6], [1,4,7], [2,5,8],
        [0,4,8], [2,4,6]
    ];

    for (let [a,c,d] of W) {
        if (b[a] != " " && b[a] == b[c] && b[c] == b[d])
            return b[a];
    }

    return null;
}

function playerMove(i) {

    if (board[i] != " " || over) return;

    board[i] = human;
    draw();

    let w = checkWin(board);

    if (w || !board.includes(" ")) {
        endGame(w);
        return;
    }

    statusDiv.innerText = "AI thinking...";

    fetch("/move", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            board: board,
            human: human,
            agent: document.getElementById("agent").value
        })
    })
    .then(r => r.json())
    .then(data => {
        board = data.board;
        draw();
        endGame(data.winner);
    });
}

function endGame(w) {

    if (w) {
        statusDiv.innerText =
            w == human ? "You Win!" : "AI Wins! " + w;

        over = true;
    }

    else if (!board.includes(" ")) {
        statusDiv.innerText = "Draw!";
        over = true;
    }

    else {
        statusDiv.innerText = "Your turn!";
    }

    draw();
}

function resetGame() {

    human = document.getElementById("human").value;

    board = [" "," "," "," "," "," "," "," "," "];

    over = false;

    statusDiv.innerText = "Your turn!";

    draw();

    if (human == "O") {

        statusDiv.innerText = "AI thinking...";

        fetch("/move", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                board: board,
                human: human,
                agent: document.getElementById("agent").value
            })
        })
        .then(r => r.json())
        .then(data => {
            board = data.board;
            draw();
            endGame(data.winner);
        });
    }
}

draw();

</script>
</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/move", methods=["POST"])
def move():

    data = request.json

    b = data["board"]
    human = data["human"]
    agent = data["agent"]

    x = b.count("X")
    o = b.count("O")

    turn = "X" if x == o else "O"

    ai = other(human)

    if turn != ai:
        return jsonify(board=b, winner=winner(b))

    if terminal(b):
        return jsonify(board=b, winner=winner(b))

    m = pick(agent, b, turn, [0])

    b[m] = ai

    return jsonify(board=b, winner=winner(b))


if __name__ == "__main__":

    threading.Timer(
        1.5,
        lambda: os.startfile(
            "microsoft-edge:http://127.0.0.1:5000"
        )
    ).start()

    app.run(debug=True, use_reloader=False)