import argparse
import random
import time

WINS = [(0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6)]

def winner(b):
    for a, c, d in WINS:
        if b[a] != " " and b[a] == b[c] == b[d]:
            return b[a]
    return None

def moves(b):
    return [i for i, v in enumerate(b) if v == " "]

def terminal(b):
    return winner(b) is not None or " " not in b

def other(p):
    return "O" if p == "X" else "X" 

def show(b):
    rows = [" " + " | ".join(b[i:i + 3]) for i in (0, 3, 6)]
    return "\n---+---+---\n".join(rows)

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
    best_move, best_score = None, None
    for m in moves(b):
        b[m] = turn
        if agent == "minimax":
            s = minimax(b, other(turn), stats)
        else:
            s = alphabeta(b, other(turn), -2, 2, stats)
        b[m] = " "
        better = (best_score is None or
                  (turn == "X" and s > best_score) or
                  (turn == "O" and s < best_score))
        if better:
            best_move, best_score = m, s
    return best_move

def play_game(agent_x, agent_o, verbose=False):
    b = [" "] * 9
    turn = "X"
    stats = [0]
    while not terminal(b):
        m = pick(agent_x if turn == "X" else agent_o, b, turn, stats)
        b[m] = turn
        if verbose:
            print(f"\n{turn} plays cell {m + 1}\n{show(b)}")
        turn = other(turn)
    return winner(b), stats[0]

def mode_play(args):
    human = args.human
    ai = other(human)
    b = [" "] * 9
    turn = "X"
    print("Cells are numbered 1-9 (left to right, top to bottom).")
    while not terminal(b):
        print("\n" + show(b))
        if turn == human:
            try:
                m = int(input(f"Your move ({human}): ")) - 1
            except ValueError:
                print("Enter a number 1-9.")
                continue
            if m not in moves(b):
                print("Invalid or occupied cell.")
                continue
        else:
            m = pick(args.agent, b, turn, [0])
            print(f"AI ({ai}) plays {m + 1}")
        b[m] = turn
        turn = other(turn)
    print("\n" + show(b))
    w = winner(b)
    print("Result:", "Draw" if w is None else ("You win!" if w == human else "AI wins!"))

def mode_demo(args):
    random.seed(args.seed)
    w, _ = play_game("alphabeta", "alphabeta", verbose=True)
    print("\nResult:", "Draw" if w is None else f"{w} wins")

def enumerate_states():
    seen, games = set(), [0]
    def rec(b, turn):
        seen.add("".join(b))
        if terminal(b):
            games[0] += 1
            return
        for m in moves(b):
            b[m] = turn
            rec(b, other(turn))
            b[m] = " "
    rec([" "] * 9, "X")
    return len(seen), games[0]

def tournament(ax, ao, n):
    if "minimax" in (ax, ao):
        n = min(n, 100)
    res = {"X": 0, "O": 0, None: 0}
    for _ in range(n):
        w, _ = play_game(ax, ao)
        res[w] += 1
    return res

def mode_experiment(args):
    random.seed(args.seed)
    n = args.games
    print("=" * 62)
    print(f"EXPERIMENT 1: State space (brute force enumeration)")
    states, games = enumerate_states()
    print(f"  Reachable board states : {states}")
    print(f"  Distinct complete games: {games}")
    print("=" * 62)
    print(f"EXPERIMENT 2: Tournament ({n} games per match-up, seed={args.seed})")
    print(f"  {'X agent':<10}{'O agent':<10}{'X wins':>8}{'O wins':>8}{'Draws':>8}")
    matches = [("random", "random"), ("minimax", "random"), ("random", "minimax"), ("alphabeta", "random"), ("random", "alphabeta")]
    for ax, ao in matches:
        r = tournament(ax, ao, n)
        tot = sum(r.values())
        print(f"  {ax:<10}{ao:<10}{r['X']:>8}{r['O']:>8}{r[None]:>8}   (n={tot})")
    print("=" * 62)
    print("EXPERIMENT 3: Search efficiency, first move on empty board")
    b = [" "] * 9
    for name in ("minimax", "alphabeta"):
        s = [0]
        t = time.perf_counter()
        m = pick(name, b, "X", s)
        dt = (time.perf_counter() - t) * 1000
        print(f"  {name:<10} nodes = {s[0]:>7}   time = {dt:8.2f} ms   move = {m + 1}")
    print("=" * 62)
    print("EXPERIMENT 4: Average nodes per full game (AI as X vs random O)")
    for name, k in (("minimax", 20), ("alphabeta", 200)):
        tot = 0
        for _ in range(k):
            _, nodes = play_game(name, "random")
            tot += nodes
        print(f"  {name:<10} avg nodes/game = {tot / k:9.1f}   (n={k})")

def main():
    p = argparse.ArgumentParser(description="Tic Tac Toe AI mini project")
    p.add_argument("mode", choices=["play", "demo", "experiment"])
    p.add_argument("--agent", default="alphabeta", choices=["random", "minimax", "alphabeta"])
    p.add_argument("--human", default="X", choices=["X", "O"])
    p.add_argument("--games", type=int, default=1000)
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args()
    {"play": mode_play, "demo": mode_demo, "experiment": mode_experiment}[args.mode](args)

if __name__ == "__main__":
    main()