"""Track module for AGV simulation."""


class Track:
    """Represents the rectangular track with waypoints."""

    def __init__(self, width_cm=3, height_cm=6, dpi=96):
        """Initialize track dimensions and calculate tile positions.

        Args:
            width_cm: Track width in centimeters
            height_cm: Track height in centimeters
            dpi: Dots per inch for pixel conversion
        """
        self.width_pixels = int(width_cm * dpi / 2.54)
        self.height_pixels = int(height_cm * dpi / 2.54)
        self.tile_size = 20

        self.tiles = []
        self._calculate_tiles()

        self.waypoints = {}
        self._calculate_waypoints()

        self.side_tiles = {}
        self._calculate_side_tiles()

    def _calculate_tiles(self):
        """Calculate all tile positions in clockwise order starting from X."""
        tiles_horizontal = self.width_pixels // self.tile_size
        tiles_vertical = self.height_pixels // self.tile_size

        left_x = 0
        right_x = (tiles_horizontal - 1) * self.tile_size
        top_y = 0
        bottom_y = (tiles_vertical - 1) * self.tile_size

        mid_y = (tiles_vertical // 2) * self.tile_size
        start_index = tiles_vertical // 2

        for i in range(start_index, tiles_vertical):
            self.tiles.append((left_x, i * self.tile_size))

        for i in range(1, tiles_horizontal):
            self.tiles.append((i * self.tile_size, bottom_y))

        for i in range(tiles_vertical - 2, -1, -1):
            self.tiles.append((right_x, i * self.tile_size))

        for i in range(tiles_horizontal - 2, -1, -1):
            self.tiles.append((i * self.tile_size, top_y))

        for i in range(1, start_index):
            self.tiles.append((left_x, i * self.tile_size))

    def _calculate_waypoints(self):
        """Calculate waypoint indices based on positions."""
        tiles_horizontal = self.width_pixels // self.tile_size
        tiles_vertical = self.height_pixels // self.tile_size

        self.waypoints['X'] = 0

        left_edge_tiles = tiles_vertical - (tiles_vertical // 2)
        self.waypoints['Y'] = left_edge_tiles + tiles_horizontal - 2

        y_index = self.waypoints['Y']
        right_edge_tiles = tiles_vertical - 1
        self.waypoints['Z'] = y_index + right_edge_tiles

        z_index = self.waypoints['Z']
        top_middle_offset = (tiles_horizontal - 1) // 2
        self.waypoints['D'] = z_index + top_middle_offset

    def get_tile_position(self, index):
        """Return pixel (x, y) for a tile index.

        Args:
            index: Tile index (0-based)

        Returns:
            Tuple of (x, y) pixel coordinates
        """
        if 0 <= index < len(self.tiles):
            return self.tiles[index]
        raise IndexError(f"Tile index {index} out of range")

    def get_total_tiles(self):
        """Return number of tiles in the track."""
        return len(self.tiles)

    def get_waypoint_index(self, label):
        """Return tile index for a waypoint.

        Args:
            label: Waypoint label ('X', 'Y', 'Z', or 'D')

        Returns:
            Tile index for the waypoint
        """
        if label in self.waypoints:
            return self.waypoints[label]
        raise KeyError(f"Unknown waypoint: {label}")

    def get_track_bounds(self):
        """Return the bounding box of the track.

        Returns:
            Tuple of (min_x, min_y, max_x, max_y) in pixels
        """
        tiles_horizontal = self.width_pixels // self.tile_size
        tiles_vertical = self.height_pixels // self.tile_size
        return (
            0,
            0,
            (tiles_horizontal - 1) * self.tile_size,
            (tiles_vertical - 1) * self.tile_size
        )

    def _calculate_side_tiles(self):
        """Calculate side tile positions for each waypoint."""
        for label in ['X', 'Y', 'Z', 'D']:
            x, y = self.get_tile_position(self.waypoints[label])

            if label == 'X':
                # Left of X
                self.side_tiles[label] = (x - self.tile_size, y)
            elif label == 'Y':
                # Right of Y (bottom-right corner)
                self.side_tiles[label] = (x + self.tile_size, y)
            elif label == 'Z':
                # Right of Z (top-right corner)
                self.side_tiles[label] = (x + self.tile_size, y)
            elif label == 'D':
                # Above D
                self.side_tiles[label] = (x, y - self.tile_size)

    def get_side_tile_position(self, waypoint_label):
        """Return pixel (x, y) for a waypoint's side tile.

        Args:
            waypoint_label: Waypoint label ('X', 'Y', 'Z', or 'D')

        Returns:
            Tuple of (x, y) pixel coordinates for the side tile
        """
        if waypoint_label in self.side_tiles:
            return self.side_tiles[waypoint_label]
        raise KeyError(f"Unknown waypoint: {waypoint_label}")
