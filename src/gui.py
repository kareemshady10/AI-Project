
import queue
import sys
import threading
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.visualization import draw_knight
from src.backtracking import BacktrackingConfig, solve_backtracking
from src.genetic_algorithm import GAConfig, solve_genetic
from src.memetic_algorithm import MAConfig, solve_memetic
from src.solution_validation import validate_tour
from Performance.comparison import compare_algorithms
from Performance.export_results import export_results


root = tk.Tk()
root.title("Knight's Tour Solver")
root.geometry("780x850")
root.configure(bg="#F5F5F5")

BOARD_PIXELS = 300
current_board_size = 8
start_position = [0, 0]
path = [(0, 0)]
current_step = 0
playing = False
after_id = None
running = False
last_result = None
last_run_name = ""
run_history = []
worker_messages = queue.Queue()


tk.Label(
    root,
    text="Knight's Tour Solver",
    font=("Arial", 22, "bold"),
    bg="#F5F5F5"
).pack(pady=15)

settings = tk.Frame(root, bg="#F5F5F5")
settings.pack(pady=8)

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
canvas.pack(pady=8)

status = tk.Label(
    root,
    text="Ready",
    bg="#F5F5F5",
    font=("Arial", 10),
    justify="center"
)
status.pack(pady=6)


def get_legal_moves(row, col, n):
    """Return valid knight destinations inside an n by n board."""

    offsets = [
        (-2, -1), (-2, 1),
        (-1, -2), (-1, 2),
        (1, -2), (1, 2),
        (2, -1), (2, 1)
    ]

    return [
        (row + dr, col + dc)
        for dr, dc in offsets
        if 0 <= row + dr < n and 0 <= col + dc < n
    ]


def draw_board():
    """Show the current tour step, past steps, and possible knight moves."""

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

            x1, y1 = col * cell, row * cell

            canvas.create_rectangle(
                x1, y1,
                x1 + cell, y1 + cell,
                fill=color,
                outline=""
            )

    row, col = path[current_step]
    legal_moves = get_legal_moves(row, col, n)

    for move_row, move_col in legal_moves:

        x1, y1 = move_col * cell, move_row * cell

        canvas.create_rectangle(
            x1, y1,
            x1 + cell, y1 + cell,
            fill="#A8D8A2",
            outline="#4C956C",
            width=2
        )

    for index, (old_row, old_col) in enumerate(path[:current_step]):

        x = old_col * cell + cell / 2
        y = old_row * cell + cell / 2

        canvas.create_text(
            x, y,
            text=str(index + 1),
            font=("Arial", max(8, int(cell * 0.27)), "bold"),
            fill="#444444"
        )

    draw_knight(canvas, row=row, col=col, cell=cell)

    text = (
        f"Board: {n}x{n} | Selected: {algorithm.get()}\n"
        f"Starting Position: Row {start_position[0]}, "
        f"Column {start_position[1]}\n"
        f"Step: {current_step} / {len(path) - 1} | "
        f"Legal Moves: {len(legal_moves)}"
    )

    if last_result is not None:

        text += (
            f"\n{last_run_name}: Found = {last_result.found} | "
            f"Quality = {last_result.quality_percent:.2f}%"
        )

    status.config(text=text)


def pause_animation():
    """Stop automatic playback without resetting the current step."""

    global playing, after_id

    playing = False

    if after_id is not None:
        root.after_cancel(after_id)
        after_id = None


def next_step():
    """Display the next step of a valid solution path."""

    global current_step

    pause_animation()

    if current_step < len(path) - 1:
        current_step += 1
        draw_board()


def previous_step():
    """Display the previous solution step."""

    global current_step

    pause_animation()

    if current_step > 0:
        current_step -= 1
        draw_board()


def animate_step():
    """Advance the animation using a Tkinter callback."""

    global current_step, after_id

    after_id = None

    if not playing:
        return

    if current_step < len(path) - 1:

        current_step += 1
        draw_board()
        after_id = root.after(550, animate_step)

    else:
        pause_animation()


def play_animation():
    """Start or restart automatic solution playback."""

    global playing, current_step, after_id

    if running or playing or len(path) <= 1:
        return

    if current_step == len(path) - 1:
        current_step = 0
        draw_board()

    playing = True
    after_id = root.after(550, animate_step)


def reset_animation():
    """Return playback to the start of the current solution."""

    global current_step

    pause_animation()
    current_step = 0
    draw_board()


def apply_board():
    """Validate the chosen board size and reset the displayed solution."""

    global current_board_size, current_step, path, last_result

    if running:
        messagebox.showinfo(
            "Running",
            "Wait until the current algorithm finishes."
        )
        return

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
        start_position[:] = [0, 0]

    path = [tuple(start_position)]
    current_step = 0
    last_result = None

    draw_board()


def select_start(event):
    """Select a new starting square by clicking the chessboard."""

    global current_step, path, last_result

    if running:
        return

    cell = BOARD_PIXELS / current_board_size

    row = int(event.y // cell)
    col = int(event.x // cell)

    if 0 <= row < current_board_size and 0 <= col < current_board_size:

        pause_animation()

        start_position[:] = [row, col]
        path = [(row, col)]
        current_step = 0
        last_result = None

        draw_board()



def calculate_in_worker(name, size, start):
    """Run the selected algorithm without freezing the Tkinter window."""

    try:
        if name == "Backtracking":

            result = solve_backtracking(
                size,
                start=start,
                config=BacktrackingConfig(timeout_seconds=15)
            )

        elif name == "Genetic Algorithm":

            result = solve_genetic(
                size,
                start=start,
                config=GAConfig(
                    population_size=500,
                    generations=400,
                    elitism=2
                ),
                seed=None
            )

        else:

            result = solve_memetic(
    size,
    start=start,
    config=MAConfig(
        ga=GAConfig(
            population_size=50,
            generations=100,
            elitism=2,
            crossover_rate=0.85,
            mutation_rate=0.25,
            restart_after_stagnation=50,
        ),
        local_search_steps=30,
        heuristic_attempts=100,
    ),
    seed=None,
)

        worker_messages.put(
            ("success", name, size, start, result)
        )

    except Exception as error:
        worker_messages.put(("error", str(error)))



def check_worker():
    """Handle the finished calculation and update the interface safely."""

    global running, path, current_step, last_result, last_run_name

    try:
        message = worker_messages.get_nowait()

    except queue.Empty:

        if running:
            root.after(100, check_worker)

        return

    running = False

    run_button.config(state="normal")
    size_input.config(state="normal")
    algorithm_box.config(state="readonly")

    if message[0] == "error":

        draw_board()

        messagebox.showerror(
            "Algorithm Error",
            message[1]
        )

        return

    _, name, n, start, result = message

    last_result = result
    last_run_name = name

    valid_solution = bool(
        result.found
        and result.tour
        and validate_tour(result.tour, n, start)
    )

    if valid_solution:
        path = list(result.tour)

    else:
        path = [start]

    current_step = 0

    generations = getattr(result, "generations_completed", None)

    steps = (
        generations
        if generations is not None
        else getattr(result, "nodes_expanded", 0)
    )

    memory_mb = result.peak_traced_memory_bytes / (1024 * 1024)

    run_history.append({
        "algorithm": name,
        "board_size": n,
        "start_row": start[0],
        "start_col": start[1],
        "execution_time": round(result.elapsed_seconds, 6),
        "memory_usage": round(memory_mb, 6),
        "success": valid_solution,
        "quality_percent": round(result.quality_percent, 2),
        "solution_length": len(result.tour) if valid_solution else 0,
        "iterations": steps,
    })

    draw_board()

    if valid_solution:
        play_animation()

    else:

        messagebox.showinfo(
            "No Complete Tour",
            f"{name} did not find a complete tour.\n"
            f"Quality: {result.quality_percent:.2f}%\n"
            "Try a different board size or parameters."
        )


def run_algorithm():
    """Start a solver using the current board and starting position."""

    global running, path, current_step, last_result

    if running:
        return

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

    if n != current_board_size:
        apply_board()

    pause_animation()

    path = [tuple(start_position)]
    current_step = 0
    last_result = None

    draw_board()

    running = True

    run_button.config(state="disabled")
    size_input.config(state="disabled")
    algorithm_box.config(state="disabled")

    name = algorithm.get()

    status.config(text=f"Running {name} on {n}x{n} ...")

    threading.Thread(
        target=calculate_in_worker,
        args=(name, n, tuple(start_position)),
        daemon=True,
    ).start()

    root.after(100, check_worker)


def show_results():
    """Show the latest actual solver outcome and its measurements."""

    window = tk.Toplevel(root)

    window.title("Algorithm Results")
    window.geometry("480x370")

    tk.Label(
        window,
        text="Algorithm Results",
        font=("Arial", 18, "bold")
    ).pack(pady=15)

    if last_result is None:

        tk.Label(
            window,
            text="Run an algorithm to display real results."
        ).pack(pady=20)

        return

    result = last_result

    steps = getattr(result, "generations_completed", None)

    iterations_label = (
        "Generations"
        if steps is not None
        else "Nodes Expanded"
    )

    if steps is None:
        steps = getattr(result, "nodes_expanded", 0)

    info = [
        ("Algorithm", last_run_name),
        ("Found", str(bool(result.found and result.tour))),
        ("Execution Time", f"{result.elapsed_seconds:.4f} s"),
        (
            "Peak Traced Memory",
            f"{result.peak_traced_memory_bytes / (1024 * 1024):.4f} MB"
        ),
        ("Quality", f"{result.quality_percent:.2f}%"),
        ("Solution Length", str(len(result.tour) if result.tour else 0)),
        (iterations_label, str(steps)),
    ]

    for key, value in info:

        tk.Label(
            window,
            text=f"{key}: {value}",
            font=("Arial", 11)
        ).pack(pady=5)


def show_comparison():
    """Display comparable runs for the currently selected board and start."""

    window = tk.Toplevel(root)

    window.title("Algorithm Comparison")
    window.geometry("720x370")

    tk.Label(
        window,
        text="Algorithm Comparison",
        font=("Arial", 18, "bold")
    ).pack(pady=14)

    runs = [
        item for item in run_history
        if item["board_size"] == current_board_size
        and (item["start_row"], item["start_col"]) == tuple(start_position)
    ]

    summary = compare_algorithms(runs) if runs else {}

    columns = (
        "Algorithm",
        "Runs",
        "Success %",
        "Time (s)",
        "Traced MB"
    )

    table = ttk.Treeview(
        window,
        columns=columns,
        show="headings",
        height=3
    )

    widths = (180, 65, 115, 115, 115)

    for name, width in zip(columns, widths):

        table.heading(name, text=name)
        table.column(name, width=width, anchor="center")

    for name in (
        "Backtracking",
        "Genetic Algorithm",
        "Memetic Algorithm"
    ):

        if name in summary:

            metrics = summary[name]

            count = sum(
                item["algorithm"] == name
                for item in runs
            )

            values = (
                name,
                count,
                f"{metrics['success_rate']:.1f}",
                f"{metrics['average_time']:.3f}",
                f"{metrics['average_memory']:.4f}"
            )

        else:

            values = (name, "0", "—", "—", "—")

        table.insert("", "end", values=values)

    table.pack(pady=10)

    tk.Label(
        window,
        text=f"Board: {current_board_size}x{current_board_size} | "
             f"Start: {tuple(start_position)}"
    ).pack(pady=6)

    tk.Label(
        window,
        text="Single runs are not a full benchmark; repeat trials for final statistics.",
        fg="#666666"
    ).pack(pady=8)


def save_results():
    """Export the real collected runs using the team's CSV export function."""

    if not run_history:

        messagebox.showinfo(
            "No Results",
            "Run at least one algorithm before exporting."
        )
        return

    filename = filedialog.asksaveasfilename(
        title="Export Algorithm Results",
        defaultextension=".csv",
        filetypes=[("CSV files", "*.csv")],
        initialfile="knight_tour_results.csv"
    )

    if filename:

        try:

            export_results(run_history, filename)

            messagebox.showinfo(
                "Export Complete",
                f"Saved results to:\n{filename}"
            )

        except (OSError, ValueError) as error:

            messagebox.showerror(
                "Export Error",
                str(error)
            )


draw_button = ttk.Button(
    root,
    text="Draw Board",
    command=apply_board
)
draw_button.pack(pady=5)

run_button = ttk.Button(
    root,
    text="Run Algorithm",
    command=run_algorithm
)
run_button.pack(pady=5)

controls = tk.Frame(root, bg="#F5F5F5")
controls.pack(pady=9)

for i, (label, callback) in enumerate([
    ("Previous", previous_step),
    ("Next", next_step),
    ("Play", play_animation),
    ("Pause", pause_animation),
    ("Reset", reset_animation),
]):

    ttk.Button(
        controls,
        text=label,
        command=callback
    ).grid(row=0, column=i, padx=5)


results_controls = tk.Frame(root, bg="#F5F5F5")
results_controls.pack(pady=10)

for i, (label, callback) in enumerate([
    ("View Results", show_results),
    ("Compare Algorithms", show_comparison),
    ("Export Results", save_results),
]):

    ttk.Button(
        results_controls,
        text=label,
        command=callback
    ).grid(row=0, column=i, padx=5)


tk.Label(
    root,
    text="Animation shows only a validated complete tour.",
    bg="#F5F5F5",
    fg="#666666",
    font=("Arial", 9)
).pack(pady=4)


canvas.bind("<Button-1>", select_start)

algorithm_box.bind(
    "<<ComboboxSelected>>",
    lambda event: draw_board()
)

apply_board()

if __name__ == "__main__":
    root.mainloop()
