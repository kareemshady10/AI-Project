# Knight's Tour Solver — GUI Testing Report

## 1. Objective

The purpose of GUI testing is to verify that the Knight's Tour Solver interface functions correctly. Testing covers user input, board visualization, algorithm execution, animation controls, performance results, algorithm comparison, and CSV export.

## 2. Test Environment

- Programming Language: Python 3.13 (as recorded in the original test environment)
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
| TC05 | Select a center square on an 8x8 board | Legal knight moves are highlighted | Pass |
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

Backtracking successfully produced complete tours for the tested 5x5 and 8x8 boards. The generated tour was displayed on the chessboard using the animation controls.

### Genetic Algorithm

The Genetic Algorithm executed successfully. In the previously recorded 5x5 observation, it did not find a complete tour; the application displayed the failure status and solution quality. This is an individual stochastic run, not evidence that the algorithm always fails on this board size.

### Memetic Algorithm

The earlier 5x5 observation in this document reported no complete tour. That observation was superseded by subsequent manual testing: the user confirmed successful complete-tour results on 5x5, 6x6, 7x7, and 8x8 using the updated Memetic Algorithm implementation. These are functional smoke-test observations and should not be confused with the repeated-run experiment results stored in the `ma_*_raw_results.csv` files. Those CSV files contain mixed outcomes and must be analyzed separately for statistical reporting.

## 6. Results Display Testing

The View Results window displays:

- Algorithm name
- Success status
- Execution time
- Peak traced memory
- Solution quality
- Solution length
- Number of generations, when applicable

The displayed metrics are obtained from algorithm execution.

## 7. Comparison Testing

The Compare Algorithms window opens successfully and provides a comparison interface for recorded algorithm execution results. Results must be interpreted according to the board size, starting position, parameters, and stopping conditions used in each run. A single run is not sufficient for a reliable comparison of randomized algorithms.

## 8. Export Testing

The Export Results feature was tested successfully. The application generated a CSV file containing recorded algorithm results. The exported file can be opened using spreadsheet software or a text editor.

## 9. Test Limitations

- Genetic and Memetic Algorithms are stochastic and may not produce complete tours in every execution.
- Randomized algorithms require repeated runs for reliable performance evaluation.
- The successful manual Memetic Algorithm tests establish observed functionality on the tested board sizes; they do not establish a 100% success rate.
- The repeated-run CSV files must be used for statistical performance analysis, with their configurations and limitations stated clearly.
- GUI functional testing and controlled performance benchmarking are separate activities.

## 10. Conclusion

The tested GUI functionality and algorithm integration features operated as expected. The application supports board visualization, algorithm selection and execution, knight movement animation, performance result display, algorithm comparison, and CSV export. Subsequent manual testing also confirmed that the updated Memetic Algorithm could produce complete tours on the tested 5x5, 6x6, 7x7, and 8x8 boards. These functional observations do not replace repeated controlled experiments for the final performance comparison.
