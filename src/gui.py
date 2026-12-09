
import tkinter as tk
from tkinter import ttk, messagebox
from visualization import draw_knight

# Window Settings
root = tk.Tk()
root.title("Knight's Tour Solver")
root.geometry("650x740")
root.configure(bg="#F5F5F5")

BOARD_PIXELS = 360
current_board_size = 8
start_position = [0, 0]

# Title
title = tk.Label(
    root,
    text="Knight's Tour Solver",
    font=("Arial", 22, "bold"),
    bg="#F5F5F5"
)
title.pack(pady=20)

# Settings
settings = tk.Frame(root, bg="#F5F5F5")
settings.pack(pady=10)

tk.Label(
    settings,
    text="Board Size:",
    bg="#F5F5F5"
).grid(row=0, column=0, padx=10)

board_size = tk.StringVar(value="8")

size_input = ttk.Spinbox(
    settings,
    from_=1,
    to=16,
    textvariable=board_size,
    width=8
)
size_input.grid(row=0, column=1, padx=10)

tk.Label(
    settings,
    text="Algorithm:",
    bg="#F5F5F5"
).grid(row=1, column=0, padx=10, pady=15)

algorithm = tk.StringVar(value="Backtracking")

algorithm_box = ttk.Combobox(
    settings,
    textvariable=algorithm,
    values=[
        "Backtracking",
        "Genetic Algorithm",
        "Memetic Algorithm"
    ],
    state="readonly",
    width=22
)
algorithm_box.grid(row=1, column=1, padx=10)

# Chessboard
canvas = tk.Canvas(
    root,
    width=BOARD_PIXELS,
    height=BOARD_PIXELS,
    highlightthickness=0
)
canvas.pack(pady=10)

status = tk.Label(
    root,
    text="Ready",
    bg="#F5F5F5",
    font=("Arial", 11)
)
status.pack(pady=10)


# Find Legal Knight Moves
def get_legal_moves(row, col, n):
    """Return all legal knight destinations on the board."""

    knight_moves = [
        (-2, -1), (-2, 1),
        (-1, -2), (-1, 2),
        (1, -2), (1, 2),
        (2, -1), (2, 1)
    ]

    legal_moves = []

    for dr, dc in knight_moves:
        new_row = row + dr
        new_col = col + dc

        if 0 <= new_row < n and 0 <= new_col < n:
            legal_moves.append((new_row, new_col))

    return legal_moves


# Draw Chessboard
def draw_board():
    """Draw the board, knight and legal move highlights."""
    global current_board_size

    try:
        n = int(board_size.get())

        if n < 1 or n > 16:
            raise ValueError

    except ValueError:
        messagebox.showerror(
            "Invalid Board Size",
            "Please enter a number from 1 to 16."
        )
        return

    current_board_size = n

    # Keep the starting position inside the board
    if start_position[0] >= n or start_position[1] >= n:
        start_position[0] = 0
        start_position[1] = 0

    canvas.delete("all")
    cell = BOARD_PIXELS / n

    # Draw normal chessboard squares
    for row in range(n):
        for col in range(n):

            color = (
                "#F0D9B5"
                if (row + col) % 2 == 0
                else "#B58863"
            )

            x1 = col * cell
            y1 = row * cell

            canvas.create_rectangle(
                x1, y1,
                x1 + cell, y1 + cell,
                fill=color,
                outline=""
            )

    # Calculate the legal moves
    legal_moves = get_legal_moves(
        start_position[0],
        start_position[1],
        n
    )

    # Highlight legal moves in green
    for row, col in legal_moves:
        x1 = col * cell
        y1 = row * cell

        canvas.create_rectangle(
            x1, y1,
            x1 + cell, y1 + cell,
            fill="#A8D8A2",
            outline="#4C956C",
            width=2
        )

    # Draw the knight
    draw_knight(
        canvas,
        row=start_position[0],
        col=start_position[1],
        cell=cell
    )

    # Update status
    status.config(
        text=(
            f"Board: {n}x{n} | "
            f"Algorithm: {algorithm.get()}\n"
            f"Starting Position: "
            f"Row {start_position[0]}, "
            f"Column {start_position[1]}\n"
            f"Available Legal Moves: {len(legal_moves)}"
        )
    )


# Select Starting Square
def select_start(event):
    """Change the knight's starting position by clicking."""
    n = current_board_size
    cell = BOARD_PIXELS / n

    row = int(event.y // cell)
    col = int(event.x // cell)

    if 0 <= row < n and 0 <= col < n:
        start_position[0] = row
        start_position[1] = col
        draw_board()


# Buttons
draw_button = ttk.Button(
    root,
    text="Draw Board",
    command=draw_board
)
draw_button.pack(pady=10)

# Events
canvas.bind("<Button-1>", select_start)
algorithm_box.bind(
    "<<ComboboxSelected>>",
    lambda event: draw_board()
)

# Start
draw_board()
root.mainloop()
