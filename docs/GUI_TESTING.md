
# Knight's Tour Solver - GUI Testing Report

## 1. Objective

The objective of GUI testing is to verify that the
Knight's Tour Solver interface works correctly
and responds to user interactions.

## 2. Test Environment

- Programming Language: Python 3.13
- GUI Framework: Tkinter
- Operating System: Windows
- Development Environment: Visual Studio Code

## 3. GUI Test Cases

| ID | Test Case | Expected Result | Status |
|---|---|---|---|
| TC01 | Launch the application | Main window opens successfully | Pass |
| TC02 | Change board size to 5 | A 5x5 chessboard is displayed | Pass |
| TC03 | Enter invalid board size 20 | An error message appears | Pass |
| TC04 | Click on a chessboard square | Knight moves to the selected square | Pass |
| TC05 | Select the center square on an 8x8 board | 8 legal knight moves are highlighted | Pass |
| TC06 | Click Next | Knight moves one step forward | Pass |
| TC07 | Click Previous | Knight moves one step backward | Pass |
| TC08 | Click Play | Knight moves automatically | Pass |
| TC09 | Click Pause | Animation stops | Pass |
| TC10 | Click Reset | Knight returns to the starting position | Pass |
| TC11 | Open View Results | Results window opens successfully | Pass |
| TC12 | Open Compare Algorithms | Comparison window opens successfully | Pass |
| TC13 | Check Export Results | Button is disabled before integration | Pass |

## 4. Test Results Summary

- Total Test Cases: 13
- Passed Test Cases: 13
- Failed Test Cases: 0
- Not Tested: 0
- Pass Rate: 100%

## 5. Features Tested

The following GUI features were tested:

1. Chessboard visualization
2. Board size selection
3. Algorithm selection interface
4. Starting position selection
5. Legal knight moves highlighting
6. Step-by-step animation
7. Automatic animation playback
8. Animation pause and reset
9. Results window
10. Algorithm comparison window
11. Export button availability

## 6. Current Limitations

- The animation currently uses a demonstration path.
- Backtracking, Genetic Algorithm, and Memetic
  Algorithm are not yet integrated.
- Actual execution time and memory usage are
  not yet displayed.
- The comparison table currently contains
  placeholder values.
- Export Results remains disabled until
  performance integration is completed.

## 7. Conclusion

All 13 GUI test cases passed successfully.

The implemented interface correctly displays the
chessboard, highlights legal knight moves, handles
board size validation, and provides working
animation controls.

The results and comparison windows also open
successfully.

Further integration testing will be required
after connecting the actual Knight's Tour algorithms
and performance measurement components.
