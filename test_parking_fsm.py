#!/usr/bin/env python3
"""Tests for parking_fsm.py. Run with: python3 test_parking_fsm.py"""

import unittest

from parking_fsm import (
    InvalidTransition,
    ParkingLot,
    ParkingSpot,
    SpotState,
)


class TestParkingSpot(unittest.TestCase):
    def test_starts_free(self):
        self.assertTrue(ParkingSpot("X").is_available())

    def test_park_and_vacate(self):
        s = ParkingSpot("X")
        s.park("CAR-1")
        self.assertEqual(s.state, SpotState.OCCUPIED)
        self.assertEqual(s.vehicle, "CAR-1")
        s.vacate()
        self.assertEqual(s.state, SpotState.FREE)
        self.assertIsNone(s.vehicle)

    def test_reserve_then_park(self):
        s = ParkingSpot("X")
        s.reserve()
        self.assertEqual(s.state, SpotState.RESERVED)
        s.park("CAR-2")
        self.assertEqual(s.state, SpotState.OCCUPIED)

    def test_cancel_reservation(self):
        s = ParkingSpot("X")
        s.reserve()
        s.cancel_reservation()
        self.assertEqual(s.state, SpotState.FREE)

    def test_cancel_without_reservation_raises(self):
        s = ParkingSpot("X")
        with self.assertRaises(InvalidTransition):
            s.cancel_reservation()

    def test_invalid_transition_free_to_free(self):
        s = ParkingSpot("X")
        with self.assertRaises(InvalidTransition):
            s.vacate()

    def test_cannot_park_empty_vehicle(self):
        s = ParkingSpot("X")
        with self.assertRaises(ValueError):
            s.park("")

    def test_close_and_reopen(self):
        s = ParkingSpot("X")
        s.close()
        self.assertEqual(s.state, SpotState.OUT_OF_SERVICE)
        s.reopen()
        self.assertEqual(s.state, SpotState.FREE)

    def test_cannot_occupy_closed_spot(self):
        s = ParkingSpot("X")
        s.close()
        with self.assertRaises(InvalidTransition):
            s.park("CAR-3")

    def test_history_records_moves(self):
        s = ParkingSpot("X")
        s.park("CAR-4")
        s.vacate()
        self.assertEqual(
            s.history,
            [(SpotState.FREE, SpotState.OCCUPIED),
             (SpotState.OCCUPIED, SpotState.FREE)],
        )


class TestParkingLot(unittest.TestCase):
    def test_requires_spots(self):
        with self.assertRaises(ValueError):
            ParkingLot([])

    def test_rejects_duplicate_ids(self):
        with self.assertRaises(ValueError):
            ParkingLot(["A", "A"])

    def test_park_until_full(self):
        lot = ParkingLot(["A", "B"])
        self.assertEqual(lot.park_vehicle("V1"), "A")
        self.assertEqual(lot.park_vehicle("V2"), "B")
        self.assertTrue(lot.is_full())
        self.assertIsNone(lot.park_vehicle("V3"))

    def test_remove_vehicle(self):
        lot = ParkingLot(["A", "B"])
        lot.park_vehicle("V1")
        self.assertEqual(lot.remove_vehicle("V1"), "A")
        self.assertIsNone(lot.remove_vehicle("ghost"))

    def test_summary_counts(self):
        lot = ParkingLot(["A", "B", "C"])
        lot.park_vehicle("V1")
        lot.spots["B"].close()
        summary = lot.summary()
        self.assertEqual(summary["occupied"], 1)
        self.assertEqual(summary["out_of_service"], 1)
        self.assertEqual(summary["free"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
