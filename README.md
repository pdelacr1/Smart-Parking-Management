# Smart Parking Management — CPE 551

## Project overview

This program manages a parking lot using a terminal menu. It monitors parking
availability, assigns spaces to vehicles, calculates checkout fees, saves
parking sessions, and predicts peak usage periods from historical occupancy.

## Functionality and assumptions

- Assumes 20 parking spaces and a $3 hourly rate by default.
- Parking vehicles are identified by license plate, and assigned first available space.
- Vehicles are charged for each started hour, with a minimum of one hour.
- The standard library time() function records arrival and departure in
  seconds
- JSON stores active tickets and completed receipts across program restarts.
- The sample CSV contains seven simulated days of hourly observations
  (168 rows), not actual parking data.
- A historical-average forecast estimates future occupancy for every hour
  with data and reports the three busiest hours.
- The user can record actual occupancy by entering the date and current hour.
  One sample is stored per date/hour; recording the same date/hour replaces it.
- The plot is displayed and saved in the data folder. Close the plot window
  to return to the terminal menu.

The date input is checked for YYYY-MM-DD format and basic month/day ranges,
not every calendar rule. The program asks for the date and hour when recording occupancy.

## Prediction method

This is a historical-average baseline and works best when historical samples are recorded
consistently.

For each hour, Pandas selects rows whose hour column matches that hour.
NumPy calculates the average of the occupied column from those rows:

Predicted occupancy = sum of historical occupied counts / number of observations.

Predicted available spaces = capacity - predicted occupancy.

The three hours with the highest mean occupancy are selected. Missing hours
are skipped, and hours with equal forecasts are ranked by earlier hour.

## File/module structure

```text

parking.py                 ParkingTicket, ParkingLot, fee and JSON functions
analytics.py               CSV loading, averaging, peak ranking and plotting
main.py                    Menu and entry point
test_parking.py            Functional Pytest tests
data/
  occupancy_history.csv    Synthetic historical data
requirements.txt           Python libraries
.gitignore
README.md
```

Generated during use: data/parking_state.json and data/peak_usage.png.
These are excluded from Git. Run from the folder containing main.py so the
relative paths to the data folder work.

## Dependencies

Use Python 3.10 or newer. The program is a standard Python script, not a
Jupyter notebook, so no notebook kernel is necessary.

- NumPy: arithmetic mean of historical occupancy
- Pandas: read, validate, select and write CSV data
- Matplotlib: display and save parking occupancy graph
- Pytest: automated tests
- Standard library: time, math and json

### Windows PowerShell

1. Extract the project ZIP from the GitHub repository.
2. Open PowerShell in the directory containing main.py.
3. Create a virtual environment and install requirements:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

4. Run the program:

```powershell
.\.venv\Scripts\python.exe main.py
```

5. Run tests:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

## Step-by-step program demonstration

1. Select 1 to view current availability (20 spaces if no saved state).
2. Select 2 and enter a plate such as ABC123. Space 1 is assigned if free.
3. Select 4 to see the active ticket.
4. Select 1 again to see the updated number of available spaces.
5. Select 3 and enter ABC123 to check out the vehicle and display the fee.
6. Select 5 to generate the forecast and save the occupancy chart to data/.
   With the supplied data, the busiest hour is 12:00–12:59, at approximately
   17.7 occupied spaces (88.6%).
7. Select 6 to record current occupancy for the current hour. This modifies
   the CSV, so keep a copy of the original demo data if necessary.
8. Select 7 to exit.

## Assignment requirements — Part 1

| Requirement                            | Implementation                                                                                                                               |
| -------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| 1. Two meaningful related classes      | ParkingTicket and ParkingLot; composition through the tickets dictionary.                                                                    |
| 2. Two meaningful functions            | calculate_fee(), predict_usage(), peak_hours(), load_history() and others.                                                                   |
| 3. Two advanced libraries              | Pandas is essential to CSV loading, cleaning and selection; NumPy performs the statistical forecast; Matplotlib visualizes it.               |
| 4. Exceptions and Pytest               | Invalid/duplicate inputs raise ValueError; missing data files cause FileNotFoundError; the menu handles them. Seven functional Pytest tests. |
| 5. Meaningful data I/O                 | JSON state persistence and CSV historical input/output.                                                                                      |
| 6. Two loops and two if statements     | while menu loop, multiple for loops, multiple if statements.                                                                                 |
| 7. Two mutable and two immutable types | Dictionary, list and set; string, number and tuple.                                                                                          |
| 8. Operator overloads                  | __str__ in both classes; __len__ in ParkingLot.                                                                                  |
| 9. Documentation                       | Module/class/function docstrings, headers and comments. Fill in actual author names before submission.                                       |
| 10. __name__                     | main.py uses if __name__ == "__main__": main().                                                                                  |

## Assignment requirements — Part 2

Five of the optional components are included; the minimum is four.

1. List comprehension: ParkingLot.available_spaces() creates a list
   of occupied spaces.
2. Standard-library modules: time, math and json.
3. Generator function: ParkingLot.active_tickets() yields each parking ticket.
4. Special function: zip() pairs date, hour and occupancy CSV columns for validation.
5. Set operations: set difference calculates available spaces.

## Group members

Paul DelaCruz, pdelacr1@stevens.edu, 20002342

GitHub repository: https://github.com/pdelacr1/Smart-Parking-Management
