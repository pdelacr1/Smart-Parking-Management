"""
Smart Parking Management - CPE 551 Final Project
Module: parking.py
Description: Defines parking tickets, parking lot operations, fees, and JSON storage.
"""

from time import time
from math import floor
import json


def calculate_fee(entry_time, exit_time, hourly_rate):
    """
    Calculate a fee using whole hours, rounded up to the next hour.
    """
    if exit_time < entry_time:
        raise ValueError("Exit time cannot be before entry time.")
    if hourly_rate <= 0:
        raise ValueError("The hourly rate must be positive.")

    # time() returns seconds, so divide the elapsed time by 3600.
    duration = (exit_time - entry_time) / 3600
    hours = floor(duration)
    if duration > hours:
        hours += 1
    if hours == 0:
        hours = 1
    return round(hours * hourly_rate, 2)


class ParkingTicket:
    """
    Store one vehicle's parking information.
    """

    def __init__(self, plate, space, entry_time):
        """
        Initialize the license plate, space and entry time.
        """
        self.plate = plate
        self.space = space
        self.entry_time = entry_time

    def fee(self, exit_time, hourly_rate):
        """
        Calculate this vehicle's parking fee.
        """
        return calculate_fee(self.entry_time, exit_time, hourly_rate)

    def __str__(self):
        """
        Return the ticket as a readable string.
        """
        minutes = (time() - self.entry_time) / 60
        if minutes < 0:
            minutes = 0
        return f"Plate: {self.plate}, Space: {self.space}, Parked: {minutes:.1f} minutes"


class ParkingLot:
    """
    Manage parking tickets, availability and completed transactions.
    """

    def __init__(self, capacity=20, hourly_rate=3):
        """
        Initialize an empty lot with a capacity and hourly rate.
        """
        if not isinstance(capacity, int) or capacity <= 0:
            raise ValueError("Capacity must be a positive integer.")
        if hourly_rate <= 0:
            raise ValueError("The hourly rate must be positive.")
        self.capacity = capacity
        self.hourly_rate = hourly_rate
        self.tickets = {}
        self.receipts = []

    def __len__(self):
        """
        Return the number of occupied spaces.
        """
        return len(self.tickets)

    def __str__(self):
        """
        Return a summary of the parking lot.
        """
        return (f"Capacity: {self.capacity}, Occupied: {len(self)}, "
                f"Available: {self.capacity - len(self)}, "
                f"Rate: ${self.hourly_rate:.2f}/hour")

    def available_spaces(self):
        """
        Return a sorted list of free space numbers.
        """
        all_spaces = set(range(1, self.capacity + 1))
        occupied = [ticket.space for ticket in self.tickets.values()]

        # Set difference removes occupied spaces from all spaces.
        return sorted(all_spaces - set(occupied))

    def park(self, plate, entry_time=None):
        """
        Assign an available space to an arriving vehicle.
        """
        # Input validation of the license plate
        plate = plate.strip().upper()
        if plate == "":
            raise ValueError("Please enter a license plate.")
        for character in plate:
            if character not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-":
                raise ValueError("Use only letters, numbers and hyphens in the plate.")
        if plate in self.tickets:
            raise ValueError("This vehicle is already parked.")

        # Check for available parking spaces
        spaces = self.available_spaces()
        if len(spaces) == 0:
            raise ValueError("The parking lot is full.")

        # Determine entry time, if time is not specified use current timestamp
        if entry_time is None:
            entry_time = time()

        # Store a parking ticket in the first available space
        ticket = ParkingTicket(plate, spaces[0], entry_time)
        self.tickets[plate] = ticket
        return ticket

    def leave(self, plate, exit_time=None):
        """
        Calculate a fee, remove the ticket, and release the space.
        """
        # Locate the vehicle
        plate = plate.strip().upper()
        if plate not in self.tickets:
            raise ValueError("This vehicle is not parked.")

        # Calculate the fee
        if exit_time is None:
            exit_time = time()
        ticket = self.tickets[plate]
        fee = ticket.fee(exit_time, self.hourly_rate)

        # Create a receipt
        receipt = {"plate": plate, "space": ticket.space,
                   "entry_time": ticket.entry_time, "exit_time": exit_time,
                   "fee": fee}

        # Store transaction and empty parking space
        self.receipts.append(receipt)
        del self.tickets[plate]
        return receipt

    def active_tickets(self):
        """
        Yield the active parking tickets one at a time.
        """
        # Generator function to print current tickets one-by-one
        for ticket in self.tickets.values():
            yield ticket

    def save(self, filename):
        """
        Write the lot's information to a JSON file.
        Allows parking information to be saved after closing the program
        """
        tickets = []
        for ticket in self.active_tickets():
            tickets.append({"plate": ticket.plate,
                            "space": ticket.space,
                            "entry_time": ticket.entry_time})

        data = {"capacity": self.capacity, "hourly_rate": self.hourly_rate,
                "tickets": tickets, "receipts": self.receipts}
        with open(filename, "w", encoding="utf-8") as file:
            json.dump(data, file)


def load_lot(filename, capacity=20, hourly_rate=3):
    """
    Read a saved parking lot, or create a new lot if no file exists.
    """
    # Check for file, if none, create a new lot
    try:
        with open(filename, "r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        return ParkingLot(capacity, hourly_rate)

    lot = ParkingLot(data["capacity"], data["hourly_rate"])
    # Reconstruct ticket objects while keeping their original spaces.
    for record in data["tickets"]:
        plate = record["plate"]
        space = record["space"]
        if plate in lot.tickets or space not in lot.available_spaces():
            raise ValueError("The saved file contains an invalid parking ticket.")
        ticket = ParkingTicket(plate, space, record["entry_time"])
        lot.tickets[plate] = ticket
    lot.receipts = data["receipts"]
    return lot
