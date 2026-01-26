"""Simulation module for AGV warehouse simulation."""

import time

from .track import Track
from .agv import AGV, AGVState
from .order import Order


class Simulation:
    """Controls the simulation timing and state."""

    def __init__(self):
        """Create track and AGV."""
        self.track = Track()
        self.agv = AGV(self.track)
        self.paused = False
        self.last_update = time.time()
        self.move_interval = 1.0
        self.station_wait_time = 1.0
        self.speed = 1

        # Generate initial order
        self._generate_new_order()

    def _generate_new_order(self):
        """Generate a new random order for the AGV."""
        self.agv.order = Order.generate_random()

    def update(self, current_time=None):
        """Move AGV if interval has passed and not paused.

        Args:
            current_time: Current timestamp, defaults to time.time()

        Returns:
            True if AGV state changed, False otherwise
        """
        if current_time is None:
            current_time = time.time()

        if self.paused:
            self.last_update = current_time
            return False

        elapsed = current_time - self.last_update

        if self.agv.state == AGVState.MOVING:
            return self._update_moving(elapsed, current_time)
        elif self.agv.state == AGVState.ENTERING_STATION:
            return self._update_entering_station(current_time)
        elif self.agv.state == AGVState.AT_STATION:
            return self._update_at_station(elapsed, current_time)
        elif self.agv.state == AGVState.EXITING_STATION:
            return self._update_exiting_station(current_time)

        return False

    def _update_moving(self, elapsed, current_time):
        """Handle MOVING state updates."""
        if elapsed >= self.move_interval / self.speed:
            self.agv.move()
            self.last_update = current_time

            # Check if AGV arrived at X - generate new order
            waypoint = self.agv.get_current_waypoint()
            if waypoint == 'X':
                self._generate_new_order()

            # Check if AGV should stop at a station
            if waypoint and self.agv.should_stop_at_station(waypoint):
                self.agv.current_station = waypoint
                self.agv.state = AGVState.ENTERING_STATION

            return True

        return False

    def _update_entering_station(self, current_time):
        """Handle ENTERING_STATION state - instant transition to AT_STATION."""
        self.agv.state = AGVState.AT_STATION
        self.last_update = current_time
        return True

    def _update_at_station(self, elapsed, current_time):
        """Handle AT_STATION state - wait for station_wait_time."""
        if elapsed >= self.station_wait_time / self.speed:
            # Process the station action
            station = self.agv.current_station
            if station == 'Y' and self.agv.order:
                self.agv.order.mark_y_picked()
            elif station == 'Z' and self.agv.order:
                self.agv.order.mark_z_picked()
            elif station == 'D' and self.agv.order:
                self.agv.order.mark_delivered()

            self.agv.state = AGVState.EXITING_STATION
            self.last_update = current_time
            return True

        return False

    def _update_exiting_station(self, current_time):
        """Handle EXITING_STATION state - instant transition back to MOVING."""
        self.agv.current_station = None
        self.agv.state = AGVState.MOVING
        self.last_update = current_time
        return True

    def toggle_pause(self):
        """Toggle paused state."""
        self.paused = not self.paused
        self.last_update = time.time()

    def reset(self):
        """Reset AGV to start position and generate new order."""
        self.agv.reset()
        self._generate_new_order()
        self.last_update = time.time()

    def is_paused(self):
        """Return current pause state."""
        return self.paused

    def set_speed(self, speed):
        """Set simulation speed multiplier (minimum 1)."""
        self.speed = max(1, speed)

    def increase_speed(self):
        """Increase speed by 1."""
        self.speed += 1

    def decrease_speed(self):
        """Decrease speed by 1 (minimum 1)."""
        self.speed = max(1, self.speed - 1)

    def get_order(self):
        """Return current order."""
        return self.agv.order

    def get_status_string(self):
        """Get status string for UI display."""
        state = self.agv.state
        station = self.agv.current_station

        if state == AGVState.MOVING:
            return "Moving"
        elif state == AGVState.ENTERING_STATION:
            return f"Entering {station}"
        elif state == AGVState.AT_STATION:
            if station == 'D':
                return "Delivering"
            else:
                return f"Picking up at {station}"
        elif state == AGVState.EXITING_STATION:
            return f"Leaving {station}"

        return "Unknown"
