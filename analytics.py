"""
Smart Parking Management - CPE 551 Final Project
Module: analytics.py
Description: Reads historical occupancy, calculates average usage, and plots predictions.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


def load_history(filename, capacity):
    """
    Read an occupancy CSV and check for invalid or missing data.
    """
    # Check data from CSV
    data = pd.read_csv(filename)
    for column in ["date", "hour", "occupied"]:
        if column not in data.columns:
            raise ValueError("The CSV requires date, hour and occupied columns.")
    if data.empty:
        raise ValueError("The historical file contains no observations.")

    # Convert CSV values to numbers
    data["hour"] = pd.to_numeric(data["hour"], errors="coerce")
    data["occupied"] = pd.to_numeric(data["occupied"], errors="coerce")

    # Validate data
    observations = set()
    for date, hour, occupied in zip(data["date"], data["hour"], data["occupied"]):
        if not isinstance(date, str):
            raise ValueError("Each observation must have a date.")
        if not 0 <= hour <= 23 or hour != int(hour):
            raise ValueError("The hour must be an integer from 0 to 23.")
        if not 0 <= occupied <= capacity or occupied != int(occupied):
            raise ValueError("Occupancy must be a whole number from 0 to capacity.")
        if (date, hour) in observations:
            raise ValueError("The CSV contains duplicate date/hour observations.")
        observations.add((date, hour))
    return data


def predict_usage(data):
    """
    Return the average historical occupancy for each observed hour.
    """
    # Dictionary to store predicted occupancy for each hour
    predictions = {}

    # Calculate historical averages
    for hour in range(24):
        condition = data["hour"] == hour
        hourly_data = data[condition]
        if len(hourly_data) > 0:
            occupied = np.array(hourly_data["occupied"])
            predictions[hour] = np.mean(occupied)
    return predictions


def peak_hours(predictions, number=3):
    """
    Return the busiest hours as (hour, estimated occupancy) tuples.
    """
    # Make predictions negative to sort highest to lowest
    # If two averages match, the earlier hour appears first
    ordered = sorted([(-predictions[hour], hour) for hour in predictions])
    return [(hour, -average) for average, hour in ordered[:number]]


def record_occupancy(filename, date, hour, occupied, capacity):
    """
    Save one observation per date and hour, replacing an existing sample.
    """
    # Date is entered manually in the following format YYYY-MM-DD.
    parts = date.split("-")
    if len(parts) != 3:
        raise ValueError("Enter a date in YYYY-MM-DD format.")
    for part in parts:
        if not part.isdigit():
            raise ValueError("Enter a date in YYYY-MM-DD format.")
    if len(parts[0]) != 4 or len(parts[1]) != 2 or len(parts[2]) != 2:
        raise ValueError("Enter a date in YYYY-MM-DD format.")
    if not 1 <= int(parts[1]) <= 12 or not 1 <= int(parts[2]) <= 31:
        raise ValueError("Enter a valid month and day.")
    if not isinstance(hour, int) or not 0 <= hour <= 23:
        raise ValueError("The hour must be an integer from 0 to 23.")
    if not isinstance(occupied, int) or not 0 <= occupied <= capacity:
        raise ValueError("Invalid occupancy.")

    # Load the existing data
    try:
        data = load_history(filename, capacity)
    except FileNotFoundError:
        data = pd.DataFrame({"date": [], "hour": [], "occupied": []})

    # Replace the count if the same date and hour was already recorded.
    dates = list(data["date"])
    hours = list(data["hour"])
    counts = list(data["occupied"])
    found = False
    for i in range(len(dates)):
        if dates[i] == date and hours[i] == hour:
            counts[i] = occupied
            found = True
            break
    if not found:
        dates.append(date)
        hours.append(hour)
        counts.append(occupied)

    data = pd.DataFrame({"date": dates, "hour": hours, "occupied": counts})
    data.to_csv(filename, index=False)


def plot_usage(predictions, capacity):
    """
    Display and save a bar chart of the predicted hourly occupancy.
    """
    hours = sorted(predictions)
    averages = [predictions[hour] for hour in hours]

    plt.figure(figsize=(9, 4))
    plt.bar(hours, averages, color="skyblue", width=0.7)
    plt.ylim(0, capacity)
    plt.title("Predicted Parking Occupancy")
    plt.xlabel("Hour of Day (0-23)")
    plt.ylabel("Occupied Spaces")
    plt.savefig("data/peak_usage.png")
    plt.show()
