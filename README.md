
# Knight's Tour Solver

## Project Overview

Knight's Tour Solver is a Python application developed for the Logic and Artificial Intelligence course.

The goal is to find a sequence of legal knight moves that visits every square of a chessboard exactly once.

The application provides an interactive graphical interface for running and comparing three algorithms.

## Implemented Algorithms

1. Backtracking Algorithm
2. Genetic Algorithm (GA)
3. Memetic Algorithm (MA)

## Features

- User-selected chessboard size
- Interactive starting position selection
- Algorithm selection
- Legal knight move highlighting
- Run Algorithm functionality
- Step-by-step solution visualization
- Play, Pause, Next, Previous and Reset controls
- Execution time measurement
- Memory usage measurement
- Solution quality display
- Algorithm comparison
- Export results to CSV

## System Requirements

- Python 3.13
- Windows operating system
- Tkinter
- Git (optional)

## Installation

1. Download or clone the project repository.
2. Open the project folder in Visual Studio Code.
3. Open the terminal inside the project folder.
4. Install any declared dependencies:

   python -m pip install -r requirements.txt

Tkinter is included with most standard Python installations.

## Running the Application

From the AI-Project root folder, run:

    python src/main.py

The Knight's Tour Solver GUI will open.

## How to Use

1. Enter the desired board size.
2. Click Draw Board.
3. Select the knight's starting square.
4. Choose Backtracking, Genetic Algorithm or Memetic Algorithm.
5. Click Run Algorithm.
6. View the solution animation when a complete tour is found.
7. Use Previous, Next, Play, Pause and Reset to control the animation.
8. Click View Results to inspect performance metrics.
9. Click Compare Algorithms to compare recorded runs.
10. Click Export Results to save results in CSV format.

## Algorithm Results

The application displays:

- Success status
- Execution time
- Peak traced memory
- Solution quality
- Solution length
- Algorithm-specific iteration information

Genetic and Memetic Algorithms may not find complete solutions in every run.

## Project Structure

- src/ : GUI, visualization and algorithm implementations
- Performance/ : performance metrics, comparison, validation and export
- docs/ : GUI testing and documentation
- README.md : project instructions
- requirements.txt : Python dependencies
- UserManual.pdf : user documentation for final submission

## Testing

The application was tested for:

- Board visualization and user interaction
- Invalid input handling
- Algorithm execution
- Animation controls
- Results display
- Algorithm comparison
- CSV export

GUI test cases are documented in docs/GUI_TESTING.md.

## Limitations

- Evolutionary algorithms are not guaranteed to find complete tours.
- Execution time depends on board size and algorithm parameters.
- Larger boards may require longer processing times.
- Controlled repeated experiments are needed for reliable performance comparisons.

## Documentation

Refer to UserManual.pdf for detailed application instructions and screenshots.
