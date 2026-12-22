"""
Smart Parking Management - CPE 551 Final Project
Module: main.py
Description: Provides an interactive menu for the parking management program.
"""

from parking import load_lot
from analytics import load_history, predict_usage, peak_hours, record_occupancy, plot_usage

STATE_FILE = "data/parking_state.json"
HISTORY_FILE = "data/occupancy_history.csv"


def show_prediction(lot):
    """
    Read historical data and display the three busiest hours and a graph.
    """
    data = load_history(HISTORY_FILE, lot.capacity)
    predictions = predict_usage(data)
    print("\nPredicted peak usage:")
    for hour, average in peak_hours(predictions):
        available = lot.capacity - average
        percent = average / lot.capacity * 100
        print(f"{hour:02d}:00 | Occupied: {average:.1f} | "
              f"Available: {available:.1f} | {percent:.1f}%")
    plot_usage(predictions, lot.capacity)


def main():
    """
    Run the menu until the user exits.
    """
    try:
        lot = load_lot(STATE_FILE)
    except Exception as error:
        print(f"Could not load saved parking information: {error}")
        return

    # Display menu until user exits
    while True:
        print("\nSMART PARKING MANAGEMENT")
        print("1. Check parking availability")
        print("2. Park a vehicle")
        print("3. Check out a vehicle")
        print("4. Show active tickets")
        print("5. Predict peak usage")
        print("6. Record current occupancy")
        print("7. Exit")
        choice = input("Select an option: ").strip()

        try:
            if choice == "1":
                # Display available spaces
                print(lot)
                print("Available spaces:", lot.available_spaces())
            elif choice == "2":
                # Registers a vehicle and saves the state
                ticket = lot.park(input("License plate: "))
                lot.save(STATE_FILE)
                print("Assigned:", ticket)
            elif choice == "3":
                # Checks out a vehicle and saves the state
                receipt = lot.leave(input("License plate: "))
                lot.save(STATE_FILE)
                print(f"Space {receipt['space']} released.")
                print(f"Parking fee: ${receipt['fee']:.2f}")
            elif choice == "4":
                # Display active tickets
                if len(lot) == 0:
                    print("No vehicles are parked.")
                for ticket in lot.active_tickets():
                    print(ticket)
            elif choice == "5":
                # Display predictions
                show_prediction(lot)
            elif choice == "6":
                # Record occupancy
                date = input("Today's date (YYYY-MM-DD): ").strip()
                hour = int(input("Current hour (0-23): "))
                record_occupancy(HISTORY_FILE, date, hour, len(lot), lot.capacity)
                print("Occupancy recorded.")
            elif choice == "7":
                # Closes menu
                print("Goodbye!")
                break
            else:
                print("Please select a menu option from 1 to 7.")
        except ValueError as error:
            print(f"Invalid input or data: {error}")
        except FileNotFoundError as error:
            print(f"File not found: {error}")
            if choice == "2" or choice == "3":
                break
        except Exception as error:
            print(f"An error occurred: {error}")
            # Do not continue if a changed parking state could not be saved.
            if choice == "2" or choice == "3":
                break


if __name__ == "__main__":
    main()
