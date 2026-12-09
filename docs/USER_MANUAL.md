
# Knight's Tour Solver
# User Manual

## 1. Introduction

Knight's Tour Solver is a Python application
designed to solve and visualize the Knight's
Tour problem.

The goal is to move a knight across a chessboard
so that every square is visited exactly once.

The application supports three algorithms:

- Backtracking
- Genetic Algorithm (GA)
- Memetic Algorithm (MA)

Users can select the board size, choose an
algorithm, run the solver, visualize a complete
solution, compare results, and export data.

## 2. System Requirements

- Windows operating system
- Python 3.13
- Tkinter
- Project source files
- Required Python dependencies

## 3. How to Run the Application

1. Open the AI-Project folder in Visual Studio Code.
2. Open the Terminal.
3. Run the following command:

    python src/gui.py

4. The Knight's Tour Solver window will appear.

## 4. Main Interface

The interface contains:

- Board Size selection
- Algorithm dropdown
- Interactive chessboard
- Draw Board button
- Run Algorithm button
- Previous button
- Next button
- Play button
- Pause button
- Reset button
- View Results button
- Compare Algorithms button
- Export Results button

## 5. Selecting Board Size

1. Enter the desired board size.
2. The accepted range is 1 to 16.
3. Click Draw Board.
4. The chessboard updates to the selected size.

Note:
Not every board size has a complete knight's tour,
and larger boards may require more processing time.

Invalid inputs display an error message.

## 6. Selecting the Starting Position

1. Click on any square of the chessboard.
2. The knight is placed on the selected square.
3. The starting row and column are updated.
4. Legal knight moves are highlighted in green.

Row and column indices start from zero.

## 7. Selecting an Algorithm

Open the Algorithm dropdown.

Choose one of the following:

### Backtracking

Backtracking systematically explores legal
knight movements to search for a complete tour.

### Genetic Algorithm

The Genetic Algorithm uses an evolutionary
search process to improve candidate solutions.

It may return a partial-quality result if no
complete tour is found.

### Memetic Algorithm

The Memetic Algorithm combines evolutionary
search with local improvement techniques.

It may also return a result without finding
a complete tour.

## 8. Running an Algorithm

1. Select the board size.
2. Click Draw Board.
3. Select the starting square.
4. Choose the desired algorithm.
5. Click Run Algorithm.

The application executes the selected algorithm.

If a complete valid tour is found, its path
can be displayed on the chessboard.

If no complete solution is found, the application
displays an informative message and available
performance information.

## 9. Understanding the Chessboard

The chessboard uses alternating light and
dark squares.

The knight is represented by a chess knight icon.

Green squares indicate legal destinations
from the knight's current position.

Numbers on the board indicate the order in
which previously displayed squares were visited.

## 10. Animation Controls

### Previous

Moves backward by one displayed step.

### Next

Moves forward by one displayed step.

### Play

Starts or resumes the animation of an
available complete solution.

### Pause

Temporarily stops automatic animation.

### Reset

Returns the animation to its starting step.

When a complete solution is found,
Run Algorithm may start the animation
automatically.

## 11. Viewing Algorithm Results

Click View Results after running an algorithm.

The results window displays available information,
including:

- Algorithm name
- Found status
- Execution time in seconds
- Peak traced memory in MB
- Solution quality percentage
- Solution length
- Generations completed, where applicable

Found = True means that a complete solution
was found.

Found = False means that the algorithm did
not find a complete solution during that run.

A failed search does not necessarily indicate
a software error.

## 12. Comparing Algorithms

1. Run the algorithms to record results.
2. Click Compare Algorithms.
3. Review the comparison information.

The comparison allows users to examine the
performance of the executed algorithms.

For fair comparisons, use the same board size,
starting position, and appropriate test settings.

## 13. Exporting Results

1. Execute one or more algorithms.
2. Click Export Results.
3. Follow the application's export process.
4. Locate the generated CSV file.
5. Open the file using Excel or a text editor.

The CSV contains recorded execution information
for further analysis and reporting.

## 14. Error Handling

### Invalid Board Size

If the input is outside the supported range,
the application displays an error message.

### No Complete Tour

If an algorithm fails to find a complete solution,
the application displays a notification.

The user can try:

- A different board size
- A different starting position
- Another algorithm
- Different parameters, when supported

### No Available Solution Animation

A complete solution must be available before
its full tour can be animated.

## 15. Current Limitations

- Genetic and Memetic Algorithms do not guarantee
  a complete solution on every run.
- Execution time depends on board size,
  parameters, and the computer being used.
- Larger instances may require additional time.
- Recorded runs alone do not replace controlled
  repeated benchmarking experiments.

## 16. Screenshots

Add screenshots of the final application:

Figure 1: Main GUI and chessboard

Figure 2: Backtracking complete tour animation

Figure 3: Genetic Algorithm result

Figure 4: Memetic Algorithm result

Figure 5: View Results window

Figure 6: Compare Algorithms window

Figure 7: Exported CSV results

## 17. Conclusion

Knight's Tour Solver provides an interactive
environment for exploring the Knight's Tour
problem using three different algorithms.

The application allows users to configure the
board, execute algorithms, visualize complete
solutions, inspect performance results,
compare algorithms, and export recorded data.
