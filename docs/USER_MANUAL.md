
# Knight's Tour Solver
## User Manual

### 1. Introduction

Knight's Tour Solver is a Python application
that provides a graphical interface for
visualizing the Knight's Tour problem.

The user can select a board size, choose an
algorithm, select the knight's starting position,
and visualize the knight's movements.

### 2. System Requirements

- Windows operating system
- Python 3.13
- Tkinter GUI library
- Visual Studio Code or another Python editor

### 3. How to Run the Application

1. Open the AI-Project folder in Visual Studio Code.
2. Open the terminal.
3. Run the following command:

    python src/gui.py

4. The Knight's Tour Solver window will appear.

### 4. Main Interface

The main interface includes:

- Board Size selection
- Algorithm selection
- Interactive chessboard
- Draw Board button
- Animation controls
- View Results button
- Compare Algorithms button
- Export Results button

### 5. Selecting the Board Size

1. Enter a number in the Board Size field.
2. The supported range is 1 to 16.
3. Click Draw Board.
4. The chessboard will update to the selected size.

An error message appears if the entered size is invalid.

### 6. Selecting an Algorithm

The Algorithm dropdown contains:

- Backtracking
- Genetic Algorithm
- Memetic Algorithm

The user can select the desired algorithm.

Note: Actual algorithm execution will be
available after integration.

### 7. Selecting the Starting Position

1. Click on any square of the chessboard.
2. The knight moves to the selected square.
3. The starting row and column are updated.
4. Available legal moves are highlighted in green.

### 8. Legal Knight Moves

A knight moves in an L-shaped pattern:

- Two squares vertically and one horizontally.
- Two squares horizontally and one vertically.

The application highlights valid destinations
that are inside the chessboard.

### 9. Animation Controls

The application provides five animation buttons.

Previous:
Moves the animation one step backward.

Next:
Moves the animation one step forward.

Play:
Automatically displays the knight's movements.

Pause:
Stops automatic playback at the current step.

Reset:
Returns the animation to the starting position.

The currently displayed animation uses a
temporary demonstration path.

### 10. Viewing Results

Click View Results to open the results window.

The window contains fields for:

- Selected algorithm
- Execution time
- Memory usage
- Success status
- Solution length

Actual values will be displayed after
the algorithms and performance metrics
are connected to the GUI.

### 11. Comparing Algorithms

Click Compare Algorithms to open
the comparison window.

The table contains:

- Backtracking
- Genetic Algorithm
- Memetic Algorithm

The comparison interface will display
real performance results after integration.

### 12. Exporting Results

The Export Results button is currently disabled.

It will become available after integrating
the results export functionality.

### 13. Error Handling

Invalid Board Size:
An error message appears when the user
enters a size outside the allowed range
or provides an invalid value.

Animation:
The playback stops when it reaches
the end of the available demonstration path.

### 14. Current Limitations

- The animation currently uses a demonstration path.
- Real Knight's Tour algorithms are not yet integrated.
- Results and comparison values are placeholders.
- The export functionality is not yet connected.

### 15. Conclusion

The Knight's Tour Solver GUI provides an
interactive chessboard, legal move
visualization, and animation controls.

After integration, the application will
support displaying real algorithm solutions,
performance results, and comparisons.
