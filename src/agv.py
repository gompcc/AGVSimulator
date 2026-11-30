"""AGV module for warehouse simulation."""

from enum import Enum


class AGVState(Enum):
    """States for AGV state machine."""

    MOVING = "moving"  # Normal track movement
    ENTERING_STATION = "entering"  # Moving to side tile
    AT_STATION = "at_station"  # Waiting at side tile
    EXITING_STATION = "exiting"  # Returning to track


class AGV:
    """Represents an Automated Guided Vehicle."""

    def __init__(self, track, start_position=None):
        """Initialize AGV on the track.

        Args:
            track: Track object to move on
            start_position: Starting tile index, defaults to waypoint X
        """
        self.track = track
        if start_position is None:
            self.position = track.get_waypoint_index('X')
        else:
            self.position = start_position

        # State machine attributes
        self.state = AGVState.MOVING
        self.current_station = None  # 'X', 'Y', 'Z', or 'D'
        self.cart = None

    def move(self):
        """Advance to next tile with wraparound."""
        self.position = (self.position + 1) % self.track.get_total_tiles()

    def get_position(self):
        """Return current tile index."""
        return self.position

    def has_cart(self):
        """Check if AGV is carrying a cart."""
        return self.cart is not None

    def get_pixel_position(self):
        """Return (x, y) pixels for current position.

        Returns side tile position when at or entering/exiting station.
        """
        if self.current_station is not None and self.state in (
            AGVState.ENTERING_STATION,
            AGVState.AT_STATION,
            AGVState.EXITING_STATION
        ):
            return self.track.get_side_tile_position(self.current_station)
        return self.track.get_tile_position(self.position)

    def reset(self):
        """Reset AGV to starting position (waypoint X)."""
        self.position = self.track.get_waypoint_index('X')
        self.state = AGVState.MOVING
        self.current_station = None
        self.cart = None

    def get_current_waypoint(self):
        """Get the waypoint label at current position, if any.

        Returns:
            Waypoint label ('X', 'Y', 'Z', 'D') or None
        """
        for label, index in self.track.waypoints.items():
            if self.position == index:
                return label
        return None
