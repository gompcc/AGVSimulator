"""Simulation module for AGV warehouse simulation."""

import time

from .track import Track
from .agv import AGV, AGVState
from .order import Order
from .cart import Cart, Station


class Simulation:
    """Controls the simulation timing and state."""

    def __init__(self):
        """Create track, AGV, and stations with initial carts."""
        self.track = Track()
        self.agv = AGV(self.track)
        self.paused = False
        self.last_update = time.time()
        self.last_processing_update = time.time()
        self.move_interval = 1.0
        self.station_wait_time = 1.0
        self.speed = 1

        # Create stations with capacities
        self.stations = {
            'X': Station('X', 50),
            'Y': Station('Y', 3),
            'Z': Station('Z', 4),
            'D': Station('D', 1),
        }

        # Pre-fill X with 50 carts
        self._fill_x_station()

    def _fill_x_station(self):
        """Fill X station with carts carrying random orders."""
        station_x = self.stations['X']
        station_x.carts.clear()
        for _ in range(station_x.capacity):
            cart = Cart(Order.generate_random())
            station_x.carts.append(cart)

    def _update_cart_processing(self, elapsed):
        """Decrement processing timers for carts at Y and Z stations.

        Args:
            elapsed: Time elapsed since last processing update
        """
        scaled = elapsed * self.speed
        for label in ('Y', 'Z'):
            for cart in self.stations[label].carts:
                if cart.remaining_processing_time > 0:
                    cart.remaining_processing_time -= scaled
                    if cart.remaining_processing_time < 0:
                        cart.remaining_processing_time = 0

    def _should_stop_at_station(self, waypoint):
        """Check if AGV should stop at a waypoint's station.

        Args:
            waypoint: Waypoint label ('X', 'Y', 'Z', 'D')

        Returns:
            True if AGV should enter the station
        """
        if waypoint == 'X':
            return not self.agv.has_cart() and self.stations['X'].cart_count() > 0

        if waypoint in ('Y', 'Z'):
            station = self.stations[waypoint]
            carrying = self.agv.has_cart()
            needs = False
            if carrying:
                if waypoint == 'Y':
                    needs = self.agv.cart.needs_y()
                else:
                    needs = self.agv.cart.needs_z()

            if carrying and needs:
                return True
            if not carrying and station.get_ready_cart() is not None:
                return True
            return False

        if waypoint == 'D':
            return self.agv.has_cart()

        return False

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
            self.last_processing_update = current_time
            return False

        # Update cart processing timers
        processing_elapsed = current_time - self.last_processing_update
        self._update_cart_processing(processing_elapsed)
        self.last_processing_update = current_time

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

            waypoint = self.agv.get_current_waypoint()

            if waypoint and self._should_stop_at_station(waypoint):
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
        """Handle AT_STATION state with cart-based logic."""
        station_label = self.agv.current_station
        station = self.stations[station_label]

        if station_label == 'X':
            # Pick up first cart from X
            if elapsed >= self.station_wait_time / self.speed:
                cart = station.get_first_cart()
                if cart:
                    station.remove_cart(cart)
                    self.agv.cart = cart
                self.agv.state = AGVState.EXITING_STATION
                self.last_update = current_time
                return True

        elif station_label in ('Y', 'Z'):
            carrying = self.agv.has_cart()
            needs = False
            if carrying:
                if station_label == 'Y':
                    needs = self.agv.cart.needs_y()
                else:
                    needs = self.agv.cart.needs_z()

            if carrying and needs:
                # Need to drop off cart
                if station.has_capacity():
                    # Station has room — drop off, optionally pick up ready cart
                    if elapsed >= self.station_wait_time / self.speed:
                        drop_cart = self.agv.cart
                        self.agv.cart = None
                        station.add_cart(drop_cart)

                        ready = station.get_ready_cart()
                        if ready:
                            station.remove_cart(ready)
                            self.agv.cart = ready

                        self.agv.state = AGVState.EXITING_STATION
                        self.last_update = current_time
                        return True
                else:
                    # Station full — check for ready cart to swap
                    ready = station.get_ready_cart()
                    if ready:
                        if elapsed >= self.station_wait_time / self.speed:
                            station.remove_cart(ready)
                            drop_cart = self.agv.cart
                            self.agv.cart = ready
                            station.add_cart(drop_cart)

                            self.agv.state = AGVState.EXITING_STATION
                            self.last_update = current_time
                            return True
                    else:
                        # No ready carts — keep waiting
                        self.last_update = current_time
                        return False

            elif not carrying:
                # Not carrying — pick up ready cart
                ready = station.get_ready_cart()
                if ready:
                    if elapsed >= self.station_wait_time / self.speed:
                        station.remove_cart(ready)
                        self.agv.cart = ready
                        self.agv.state = AGVState.EXITING_STATION
                        self.last_update = current_time
                        return True
                else:
                    # Nothing to pick up — leave
                    self.agv.state = AGVState.EXITING_STATION
                    self.last_update = current_time
                    return True
            else:
                # Carrying but doesn't need this station — leave
                self.agv.state = AGVState.EXITING_STATION
                self.last_update = current_time
                return True

        elif station_label == 'D':
            if elapsed >= self.station_wait_time / self.speed:
                if self.agv.has_cart():
                    cart = self.agv.cart
                    self.agv.cart = None
                    cart.reset_for_reuse()
                    self.stations['X'].carts.append(cart)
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
        self.last_processing_update = time.time()

    def reset(self):
        """Reset AGV and stations."""
        self.agv.reset()

        # Clear Y, Z, D stations
        for label in ('Y', 'Z', 'D'):
            self.stations[label].carts.clear()

        # Refill X
        self._fill_x_station()

        self.last_update = time.time()
        self.last_processing_update = time.time()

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
        """Return current order (from carried cart, if any)."""
        if self.agv.has_cart():
            return self.agv.cart.order
        return None

    def get_status_string(self):
        """Get status string for UI display."""
        state = self.agv.state
        station = self.agv.current_station

        if state == AGVState.MOVING:
            return "Moving"
        elif state == AGVState.ENTERING_STATION:
            return f"Entering {station}"
        elif state == AGVState.AT_STATION:
            if station == 'X':
                return "Picking up cart"
            elif station in ('Y', 'Z'):
                if self.agv.has_cart():
                    return f"Dropping off cart at {station}"
                else:
                    return f"Picking up cart at {station}"
            elif station == 'D':
                return "Delivering cart"
        elif state == AGVState.EXITING_STATION:
            return f"Leaving {station}"

        return "Unknown"
