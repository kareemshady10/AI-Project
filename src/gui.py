
import tkinter as tk
from tkinter import ttk, messagebox
from visualization import draw_knight

root = tk.Tk()
root.title("Knight's Tour Solver")
root.geometry("780x850")
root.configure(bg="#F5F5F5")

BOARD_PIXELS = 300
current_board_size = 8
start_position = [0, 0]

demo_path = []
current_step = 0
playing = False
after_id = None

title = tk.Label(
    root,
    text="Knight's Tour Solver",
    font=("Arial", 22, "bold"),
    bg="#F5F5F5"
)
title.pack(pady=15)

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
).grid(row=1, column=0, padx=10, pady=10)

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
    font=("Arial", 11),
    justify="center"
)
status.pack(pady=8)


def get_legal_moves(row, col, n):
    moves = [
        (-2, -1), (-2, 1),
        (-1, -2), (-1, 2),
        (1, -2), (1, 2),
        (2, -1), (2, 1)
    ]

    legal_moves = []

    for dr, dc in moves:
        new_row = row + dr
        new_col = col + dc

        if 0 <= new_row < n and 0 <= new_col < n:
            legal_moves.append((new_row, new_col))

    return legal_moves


def make_demo_path(row, col, n):
    path = [(row, col)]
    visited = {(row, col)}

    for _ in range(11):
        current_row, current_col = path[-1]

        possible_moves = get_legal_moves(
            current_row,
            current_col,
            n
        )

        available_moves = [
            move for move in possible_moves
            if move not in visited
        ]

        if not available_moves:
            break

        next_move = available_moves[0]

        path.append(next_move)
        visited.add(next_move)

    return path


def draw_board():
    n = current_board_size
    cell = BOARD_PIXELS / n

    canvas.delete("all")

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
                x1,
                y1,
                x1 + cell,
                y1 + cell,
                fill=color,
                outline=""
            )

    row, col = demo_path[current_step]

    legal_moves = get_legal_moves(row, col, n)

    for move_row, move_col in legal_moves:
        x1 = move_col * cell
        y1 = move_row * cell

        canvas.create_rectangle(
            x1,
            y1,
            x1 + cell,
            y1 + cell,
            fill="#A8D8A2",
            outline="#4C956C",
            width=2
        )

    for index, (old_row, old_col) in enumerate(
        demo_path[:current_step]
    ):
        x = old_col * cell + cell / 2
        y = old_row * cell + cell / 2

        canvas.create_text(
            x,
            y,
            text=str(index + 1),
            font=("Arial", max(9, int(cell * 0.3)), "bold"),
            fill="#444444"
        )

    draw_knight(
        canvas,
        row=row,
        col=col,
        cell=cell
    )

    status.config(
        text=(
            f"Board: {n}x{n} | "
            f"Algorithm: {algorithm.get()}\n"
            f"Starting Position: "
            f"Row {start_position[0]}, "
            f"Column {start_position[1]}\n"
            f"Animation Step: {current_step} / "
            f"{len(demo_path) - 1} | "
            f"Legal Moves: {len(legal_moves)}"
        )
    )


def pause_animation():
    global playing, after_id

    playing = False

    if after_id is not None:
        root.after_cancel(after_id)
        after_id = None


def next_step():
    global current_step

    pause_animation()

    if current_step < len(demo_path) - 1:
        current_step += 1
        draw_board()


def previous_step():
    global current_step

    pause_animation()

    if current_step > 0:
        current_step -= 1
        draw_board()


def animate_step():
    global current_step, after_id

    after_id = None

    if not playing:
        return

    if current_step < len(demo_path) - 1:
        current_step += 1
        draw_board()
        after_id = root.after(650, animate_step)
    else:
        pause_animation()


def play_animation():
    global playing, current_step, after_id

    if playing or len(demo_path) <= 1:
        return

    if current_step == len(demo_path) - 1:
        current_step = 0
        draw_board()

    playing = True
    after_id = root.after(650, animate_step)


def reset_animation():
    global current_step

    pause_animation()
    current_step = 0
    draw_board()


def apply_board():
    global current_board_size
    global demo_path, current_step

    try:
        n = int(board_size.get())

        if not 1 <= n <= 16:
            raise ValueError

    except ValueError:
        messagebox.showerror(
            "Invalid Board Size",
            "Please enter a number from 1 to 16."
        )
        return

    pause_animation()

    current_board_size = n

    if start_position[0] >= n or start_position[1] >= n:
        start_position[0] = 0
        start_position[1] = 0

    demo_path = make_demo_path(
        start_position[0],
        start_position[1],
        n
    )

    current_step = 0
    draw_board()


def select_start(event):
    global demo_path, current_step

    n = current_board_size
    cell = BOARD_PIXELS / n

    row = int(event.y // cell)
    col = int(event.x // cell)

    if 0 <= row < n and 0 <= col < n:
        pause_animation()

        start_position[0] = row
        start_position[1] = col

        demo_path = make_demo_path(row, col, n)
        current_step = 0

        draw_board()


def show_results():
    window = tk.Toplevel(root)
    window.title("Algorithm Results")
    window.geometry("420x350")

    tk.Label(
        window,
        text="Algorithm Results",
        font=("Arial", 18, "bold")
    ).pack(pady=20)

    results = [
        ("Algorithm", algorithm.get()),
        ("Execution Time", "Not available yet"),
        ("Memory Usage", "Not available yet"),
        ("Success", "Not run yet"),
        ("Solution Length", "Not available yet")
    ]

    for name, value in results:
        tk.Label(
            window,
            text=f"{name}: {value}",
            font=("Arial", 12)
        ).pack(pady=8)

    tk.Label(
        window,
        text="Waiting for real algorithm results",
        fg="gray"
    ).pack(pady=15)


def show_comparison():
    window = tk.Toplevel(root)
    window.title("Algorithm Comparison")
    window.geometry("680x350")

    tk.Label(
        window,
        text="Algorithm Comparison",
        font=("Arial", 18, "bold")
    ).pack(pady=20)

    columns = (
        "Algorithm",
        "Time",
        "Memory",
        "Success"
    )

    table = ttk.Treeview(
        window,
        columns=columns,
        show="headings",
        height=3
    )

    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=150, anchor="center")

    algorithms = [
        "Backtracking",
        "Genetic Algorithm",
        "Memetic Algorithm"
    ]

    for name in algorithms:
        table.insert(
            "",
            "end",
            values=(name, "—", "—", "Not run")
        )

    table.pack(pady=10)

    tk.Label(
        window,
        text="Real comparison data will be added after integration.",
        fg="gray"
    ).pack(pady=15)


draw_button = ttk.Button(
    root,
    text="Draw Board",
    command=apply_board
)
draw_button.pack(pady=8)

controls = tk.Frame(root, bg="#F5F5F5")
controls.pack(pady=10)

ttk.Button(
    controls,
    text="Previous",
    command=previous_step
).grid(row=0, column=0, padx=5)

ttk.Button(
    controls,
    text="Next",
    command=next_step
).grid(row=0, column=1, padx=5)

ttk.Button(
    controls,
    text="Play",
    command=play_animation
).grid(row=0, column=2, padx=5)

ttk.Button(
    controls,
    text="Pause",
    command=pause_animation
).grid(row=0, column=3, padx=5)

ttk.Button(
    controls,
    text="Reset",
    command=reset_animation
).grid(row=0, column=4, padx=5)

note = tk.Label(
    root,
    text="Demo animation only — algorithms not connected yet.",
    bg="#F5F5F5",
    fg="#777777",
    font=("Arial", 10)
)
note.pack(pady=5)

results_controls = tk.Frame(root, bg="#F5F5F5")
results_controls.pack(pady=8)

ttk.Button(
    results_controls,
    text="View Results",
    command=show_results
).grid(row=0, column=0, padx=5)

ttk.Button(
    results_controls,
    text="Compare Algorithms",
    command=show_comparison
).grid(row=0, column=1, padx=5)

ttk.Button(
    results_controls,
    text="Export Results",
    state="disabled"
).grid(row=0, column=2, padx=5)

canvas.bind("<Button-1>", select_start)

algorithm_box.bind(
    "<<ComboboxSelected>>",
    lambda event: draw_board()
)

apply_board()
root.mainloop()
