#!/usr/bin/env python3
"""
parking_fsm.py

A finite state machine modeling the lifecycle of a single parking spot,
plus a small ParkingLot manager that coordinates many spots.

Spot states:
    FREE        -> spot is empty and available
    RESERVED    -> spot is held for an incoming vehicle
    OCCUPIED    -> a vehicle is parked
    OUT_OF_SERVICE -> spot is closed (maintenance, blocked, etc.)

Allowed transitions:
    FREE        -> RESERVED, OCCUPIED, OUT_OF_SERVICE
    RESERVED    -> OCCUPIED, FREE (reservation cancelled/expired)
    OCCUPIED    -> FREE (vehicle leaves)
    OUT_OF_SERVICE -> FREE (reopened)

Any transition not listed above raises InvalidTransition.
"""

from __future__ import annotations

from enum import Enum
from typing import Dict, List, Optional, Set, Tuple


class SpotState(Enum):
    FREE = "free"
    RESERVED = "reserved"
    OCCUPIED = "occupied"
    OUT_OF_SERVICE = "out_of_service"


# Adjacency map of permitted transitions.
_TRANSITIONS: Dict[SpotState, Set[SpotState]] = {
    SpotState.FREE: {SpotState.RESERVED, SpotState.OCCUPIED, SpotState.OUT_OF_SERVICE},
    SpotState.RESERVED: {SpotState.OCCUPIED, SpotState.FREE},
    SpotState.OCCUPIED: {SpotState.FREE},
    SpotState.OUT_OF_SERVICE: {SpotState.FREE},
}


class InvalidTransition(Exception):
    """Raised when an attempted state change is not allowed."""


class ParkingSpot:
    """A single parking spot driven by a finite state machine."""

    def __init__(self, spot_id: str, state: SpotState = SpotState.FREE):
        self.spot_id = spot_id
        self.state = state
        self.vehicle: Optional[str] = None
        self.history: List[Tuple[SpotState, SpotState]] = []

    def _transition(self, target: SpotState) -> None:
        allowed = _TRANSITIONS[self.state]
        if target not in allowed:
            raise InvalidTransition(
                f"Spot {self.spot_id}: cannot go from "
                f"{self.state.value} to {target.value}."
            )
        self.history.append((self.state, target))
        self.state = target

    # --- High-level operations -------------------------------------------

    def reserve(self) -> None:
        self._transition(SpotState.RESERVED)

    def park(self, vehicle: str) -> None:
        if not vehicle:
            raise ValueError("A vehicle identifier is required to park.")
        self._transition(SpotState.OCCUPIED)
        self.vehicle = vehicle

    def vacate(self) -> None:
        self._transition(SpotState.FREE)
        self.vehicle = None

    def cancel_reservation(self) -> None:
        if self.state is not SpotState.RESERVED:
            raise InvalidTransition(
                f"Spot {self.spot_id}: no reservation to cancel."
            )
        self._transition(SpotState.FREE)

    def close(self) -> None:
        self._transition(SpotState.OUT_OF_SERVICE)

    def reopen(self) -> None:
        self._transition(SpotState.FREE)

    def is_available(self) -> bool:
        return self.state is SpotState.FREE

    def __repr__(self) -> str:
        veh = f", vehicle={self.vehicle}" if self.vehicle else ""
        return f"ParkingSpot({self.spot_id}, {self.state.value}{veh})"


class ParkingLot:
    """Manages a collection of parking spots."""

    def __init__(self, spot_ids: List[str]):
        if not spot_ids:
            raise ValueError("A parking lot needs at least one spot.")
        if len(set(spot_ids)) != len(spot_ids):
            raise ValueError("Spot IDs must be unique.")
        self.spots: Dict[str, ParkingSpot] = {
            sid: ParkingSpot(sid) for sid in spot_ids
        }

    def available_spots(self) -> List[str]:
        return [sid for sid, s in self.spots.items() if s.is_available()]

    def is_full(self) -> bool:
        return len(self.available_spots()) == 0

    def park_vehicle(self, vehicle: str) -> Optional[str]:
        """Park a vehicle in the first available spot.

        Returns the spot id used, or None if the lot is full.
        """
        free = self.available_spots()
        if not free:
            return None
        spot = self.spots[free[0]]
        spot.park(vehicle)
        return spot.spot_id

    def remove_vehicle(self, vehicle: str) -> Optional[str]:
        """Free whichever spot holds `vehicle`. Returns the spot id, or None."""
        for sid, spot in self.spots.items():
            if spot.vehicle == vehicle:
                spot.vacate()
                return sid
        return None

    def summary(self) -> Dict[str, int]:
        counts: Dict[str, int] = {s.value: 0 for s in SpotState}
        for spot in self.spots.values():
            counts[spot.state.value] += 1
        return counts


def _demo() -> None:
    lot = ParkingLot(["A1", "A2", "A3"])
    print("Initial availability:", lot.available_spots())

    spot = lot.park_vehicle("CAR-123")
    print(f"Parked CAR-123 at {spot}")

    lot.spots["A2"].reserve()
    print("After reserving A2:", lot.summary())

    lot.spots["A3"].close()
    print("A3 closed for maintenance:", lot.summary())
    print("Lot full?", lot.is_full())

    freed = lot.remove_vehicle("CAR-123")
    print(f"CAR-123 left from {freed}")
    print("Final summary:", lot.summary())

    # Demonstrate transition validation.
    try:
        lot.spots["A1"].vacate()  # already FREE -> FREE not allowed
    except InvalidTransition as exc:
        print("Blocked invalid move:", exc)


if __name__ == "__main__":
    _demo()
