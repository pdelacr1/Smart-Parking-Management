"""
Smart Parking Management - CPE 551 Final Project
Module: test_parking.py
Description: Function-based Pytest tests for the main program logic.
"""

import pytest
import pandas as pd
from parking import ParkingLot, calculate_fee
from analytics import load_history, predict_usage, peak_hours


def test_parking():
    """
    Verify that a parked vehicle occupies a space.
    Create a lot with 2 spaces
    The vehicle is assigned Space 1
    One vehicle is in the lot
    Space 2 is available
    """
    lot = ParkingLot(2)
    ticket = lot.park("ABC123", 100)
    assert ticket.space == 1
    assert len(lot) == 1
    assert lot.available_spaces() == [2]


def test_checkout():
    """
    Verify that checking out charges a fee and frees the space.
    Create a lot with 2 spaces
    Simulates parking for 4200sec or 70 min
    Fee is $6: Parked for 1.1 hours, round up to 2, rate of $3/hour
    Vehicle is removed
    Both spaces are free
    """
    lot = ParkingLot(2)
    lot.park("ABC123", 100)
    receipt = lot.leave("ABC123", 4300)
    assert receipt["fee"] == 6
    assert len(lot) == 0
    assert lot.available_spaces() == [1, 2]


def test_fee():
    """
    Check the minimum charge and rounding of partial hours.
    Minimum of 1 hour
    Round up time to nearest hour
    """
    assert calculate_fee(0, 0, 3) == 3
    assert calculate_fee(0, 3600, 3) == 3
    assert calculate_fee(0, 3601, 3) == 6


def test_invalid_input():
    """
    Check that duplicate plates and invalid exit times raise errors.
    """
    lot = ParkingLot(2)
    lot.park("ABC123", 100)
    with pytest.raises(ValueError):
        lot.park("ABC123", 100)
    with pytest.raises(ValueError):
        lot.leave("ABC123", 90)


def test_full_lot():
    """
    Check that a full parking lot rejects a new vehicle.
    """
    lot = ParkingLot(1)
    lot.park("ABC123", 100)
    with pytest.raises(ValueError):
        lot.park("DEF456", 100)


def test_prediction():
    """
    Verify historical averages and the busiest hour.
    """
    data = pd.DataFrame({"hour": [9, 9, 10], "occupied": [6, 8, 3]})
    predictions = predict_usage(data)
    assert predictions[9] == 7
    assert predictions[10] == 3
    assert peak_hours(predictions, 1) == [(9, 7)]


def test_history():
    """
    Check that the included historical dataset can be loaded.
    """
    data = load_history("data/occupancy_history.csv", 20)
    predictions = predict_usage(data)
    assert len(predictions) == 24
    for hour in predictions:
        assert 0 <= predictions[hour] <= 20
