Tic Tac Toe AI

 About the Project

Tic Tac Toe AI is a Python project where you can play the classic Tic Tac Toe game against a computer. Instead of making random moves every time, the computer uses different strategies to decide its next move.

While building this project, I explored how AI makes decisions using algorithms such as Minimax and Alpha-Beta Pruning. The project also includes an option to let two AI agents play against each other.

Project Objectives

- Build a simple Tic Tac Toe game using Python.
- Explore how AI makes decisions during a game.
- Implement different strategies for choosing moves.
- Understand how algorithms like Minimax work.
- Compare the performance of different AI agents.

 Technologies Used

- Python 3
- Artificial Intelligence
- Minimax Algorithm
- Alpha-Beta Pruning
- Recursion
- Python Standard Library

 AI Strategies

This project includes three different approaches:

1. Random Agent

Chooses any available position randomly. It does not analyse the board before making a move.

2. Minimax Algorithm

Looks at the possible moves and their outcomes before making a decision. It tries to choose the best move to win or avoid losing.

3. Alpha-Beta Pruning

Works on the Minimax approach but makes the search more efficient by skipping moves that do not need further evaluation.

 Features

- Play against the computer.
- Watch two AI agents play against each other.
- Choose between different AI strategies.
- AI makes decisions using Minimax and Alpha-Beta Pruning.
- Run experiments to compare AI performance.
- Simple command-line interface.

 Project Structure

```text
TicTacToe-AI/
│
├── aiapp.py
├── aigame.py
├── README.md
└── .gitignore
```

 How to Run the Project

Requirements:
- Python 3.x
- VS Code or any Python-supported editor.

1. Clone the repository

```bash
git clone https://github.com/USERNAME/TicTacToe-AI.git
```

2. Open the project folder

```bash
cd TicTacToe-AI
```

3. Start playing

```bash
python aiapp.py play
```

The project also has two additional modes:

AI vs AI Demo

```bash
python aiapp.py demo
```

Run Experiments

```bash
python aiapp.py experiment
```

 What I Learned

Working on this project helped me understand:

- How basic AI decision-making works.
- How the Minimax algorithm evaluates possible moves.
- How Alpha-Beta Pruning improves search efficiency.
- How recursion is used in game algorithms.
- How to compare different approaches based on their performance.

Future Improvements

I would like to improve this project further by adding a graphical interface, different difficulty levels, and a feature to track previous game results.

Author

R Perarasu

Python Developer | Aspiring Data Professional
