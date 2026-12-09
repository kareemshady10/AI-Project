
def draw_knight(canvas, row, col, cell):
    """Draw the knight on the selected square."""

    x = col * cell + cell / 2
    y = row * cell + cell / 2

    canvas.create_oval(
        x - cell * 0.38,
        y - cell * 0.38,
        x + cell * 0.38,
        y + cell * 0.38,
        fill="#FFD54F",
        outline="#333333"
    )

    canvas.create_text(
        x,
        y,
        text="♞",
        font=("Segoe UI Symbol", max(12, int(cell * 0.65))),
        fill="#222222"
    )
