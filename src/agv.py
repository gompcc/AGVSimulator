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
        self.order = None

    def move(self):
        """Advance to next tile with wraparound."""
        self.position = (self.position + 1) % self.track.get_total_tiles()

    def get_position(self):
        """Return current tile index."""
        return self.position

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
        self.order = None

    def should_stop_at_station(self, waypoint_label):
        """Check if AGV should stop at a waypoint's side tile.

        Args:
            waypoint_label: The waypoint to check ('X', 'Y', 'Z', or 'D')

        Returns:
            True if AGV should enter the side tile
        """
        if self.order is None:
            return False

        if waypoint_label == 'Y':
            return self.order.has_y() and not self.order.y_picked
        elif waypoint_label == 'Z':
            return self.order.has_z() and not self.order.z_picked
        elif waypoint_label == 'D':
            # Always stop at D to deliver if order has items
            return not self.order.is_empty() and not self.order.delivered
        elif waypoint_label == 'X':
            # X is handled separately for order generation
            return False

        return False

    def get_current_waypoint(self):
        """Get the waypoint label at current position, if any.

        Returns:
            Waypoint label ('X', 'Y', 'Z', 'D') or None
        """
        for label, index in self.track.waypoints.items():
            if self.position == index:
                return label
        return None
