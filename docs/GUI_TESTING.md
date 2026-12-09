
# Knight's Tour Solver
# GUI Testing Report

## 1. Objective

The purpose of GUI testing is to verify that the
Knight's Tour Solver interface functions correctly.

Testing covers user input, board visualization,
algorithm execution, animation controls, performance
results, algorithm comparison, and CSV export.

## 2. Test Environment

- Programming Language: Python 3.13
- GUI Framework: Tkinter
- Operating System: Windows
- Development Environment: Visual Studio Code
- Version Control: Git and GitHub

## 3. Functional GUI Test Cases

| ID | Test Case | Expected Result | Status |
|---|---|---|---|
| TC01 | Launch the application | The main window opens successfully | Pass |
| TC02 | Enter board size 5 | A 5x5 chessboard is displayed | Pass |
| TC03 | Enter invalid board size 20 | An error message is displayed | Pass |
| TC04 | Click on a board square | The starting position changes | Pass |
| TC05 | Select a center square on an 8x8 board | Eight legal moves are highlighted | Pass |
| TC06 | Click Next | The knight moves one step forward | Pass |
| TC07 | Click Previous | The knight moves one step backward | Pass |
| TC08 | Click Play | The animation starts | Pass |
| TC09 | Click Pause | The animation stops | Pass |
| TC10 | Click Reset | The animation returns to the beginning | Pass |
| TC11 | Open View Results | The results window opens | Pass |
| TC12 | Open Compare Algorithms | The comparison window opens | Pass |
| TC13 | Select an algorithm | The selected algorithm is displayed | Pass |

## 4. Algorithm Integration Tests

| ID | Test Case | Expected Result | Status |
|---|---|---|---|
| TC14 | Run Backtracking on 5x5 | A complete knight's tour is found | Pass |
| TC15 | Run Backtracking on 8x8 | A complete tour is displayed through animation | Pass |
| TC16 | Run Genetic Algorithm on 5x5 | The actual result and quality are displayed | Pass |
| TC17 | Run Memetic Algorithm on 5x5 | The actual result and quality are displayed | Pass |
| TC18 | Run an algorithm without a complete solution | A No Complete Tour message is displayed | Pass |
| TC19 | Open View Results after execution | Actual execution metrics are displayed | Pass |
| TC20 | Open Compare Algorithms | Recorded results are displayed for comparison | Pass |
| TC21 | Click Export Results | Results are exported to CSV successfully | Pass |

## 5. Observed Algorithm Behavior

### Backtracking

Backtracking successfully produced complete tours
for the tested 5x5 and 8x8 boards.

The generated tour was displayed on the chessboard
using the animation controls.

### Genetic Algorithm

The Genetic Algorithm executed successfully.

In the observed 5x5 test, it did not find a
complete tour.

The application correctly displayed the failure
status and solution quality.

### Memetic Algorithm

The Memetic Algorithm executed successfully.

In the observed 5x5 test, it did not find a
complete tour.

The application displayed the quality, execution
time, memory usage, and generation count.

## 6. Results Display Testing

The View Results window displays:

- Algorithm name
- Success status
- Execution time
- Peak traced memory
- Solution quality
- Solution length
- Number of generations, when applicable

The displayed metrics are obtained from actual
algorithm execution.

## 7. Comparison Testing

The Compare Algorithms window opens successfully.

It provides a comparison interface for the
recorded algorithm execution results.

The results must be interpreted according to
the board size and parameters used in each run.

## 8. Export Testing

The Export Results feature was tested successfully.

The application generated a CSV file containing
recorded algorithm results.

The exported file can be opened using spreadsheet
software or a text editor.

## 9. Test Limitations

- Genetic and Memetic Algorithms may not produce
  complete tours in every execution.
- Randomized algorithms require repeated runs
  for reliable performance evaluation.
- The testing reported here focuses on GUI
  functionality and observed integration behavior.
- Final performance benchmarking is documented
  separately.
- Final regression testing should be repeated
  after any additional code changes.

## 10. Conclusion

The tested GUI functionality and algorithm
integration features operated as expected.

The application supports board visualization,
algorithm selection and execution, knight
movement animation, performance result display,
algorithm comparison, and CSV export.

Further regression and performance testing should
be performed before final submission.
