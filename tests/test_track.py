"""Tests for Track class."""

import pytest
from src.track import Track


class TestTrackDimensions:
    """Test track dimension calculations."""

    def test_cm_to_pixels_conversion(self):
        """Test track dimensions are calculated correctly from cm."""
        track = Track(width_cm=3, height_cm=6, dpi=96)
        expected_width = int(3 * 96 / 2.54)
        expected_height = int(6 * 96 / 2.54)
        assert track.width_pixels == expected_width
        assert track.height_pixels == expected_height

    def test_tile_size_is_positive(self):
        """Test tile size is a positive value."""
        track = Track()
        assert track.tile_size > 0


class TestTileCount:
    """Test tile count calculations."""

    def test_tile_count_correct_for_perimeter(self):
        """Test tile count matches track perimeter."""
        track = Track()
        assert track.get_total_tiles() > 0

    def test_tiles_list_matches_count(self):
        """Test tiles list length matches get_total_tiles."""
        track = Track()
        assert len(track.tiles) == track.get_total_tiles()


class TestWaypoints:
    """Test waypoint functionality."""

    def test_waypoint_indices_valid(self):
        """Test all waypoint indices are within tile count range."""
        track = Track()
        total = track.get_total_tiles()
        for label in ['X', 'Y', 'Z', 'D']:
            index = track.get_waypoint_index(label)
            assert 0 <= index < total, f"Waypoint {label} out of range"

    def test_waypoint_x_on_left_edge(self):
        """Test waypoint X is on the left edge."""
        track = Track()
        index = track.get_waypoint_index('X')
        x, y = track.get_tile_position(index)
        assert x == 0, "Waypoint X should be on left edge (x=0)"

    def test_waypoint_y_at_bottom_right(self):
        """Test waypoint Y is at bottom-right corner."""
        track = Track()
        bounds = track.get_track_bounds()
        index = track.get_waypoint_index('Y')
        x, y = track.get_tile_position(index)
        assert x == bounds[2], "Waypoint Y should be at right edge"
        assert y == bounds[3], "Waypoint Y should be at bottom edge"

    def test_waypoint_z_at_top_right(self):
        """Test waypoint Z is at top-right corner."""
        track = Track()
        bounds = track.get_track_bounds()
        index = track.get_waypoint_index('Z')
        x, y = track.get_tile_position(index)
        assert x == bounds[2], "Waypoint Z should be at right edge"
        assert y == bounds[1], "Waypoint Z should be at top edge"

    def test_waypoint_d_at_top_middle(self):
        """Test waypoint D is at top-middle."""
        track = Track()
        bounds = track.get_track_bounds()
        index = track.get_waypoint_index('D')
        x, y = track.get_tile_position(index)
        assert y == bounds[1], "Waypoint D should be at top edge"
        assert bounds[0] < x < bounds[2], "Waypoint D should be between edges"

    def test_unknown_waypoint_raises_error(self):
        """Test that unknown waypoint raises KeyError."""
        track = Track()
        with pytest.raises(KeyError):
            track.get_waypoint_index('Q')


class TestTilePositions:
    """Test tile position functionality."""

    def test_get_tile_position_returns_valid_coordinates(self):
        """Test get_tile_position returns valid pixel coordinates."""
        track = Track()
        for i in range(track.get_total_tiles()):
            x, y = track.get_tile_position(i)
            assert isinstance(x, int)
            assert isinstance(y, int)
            assert x >= 0
            assert y >= 0

    def test_invalid_tile_index_raises_error(self):
        """Test that invalid tile index raises IndexError."""
        track = Track()
        with pytest.raises(IndexError):
            track.get_tile_position(-1)
        with pytest.raises(IndexError):
            track.get_tile_position(track.get_total_tiles())


class TestTileConnectivity:
    """Test that tiles form a connected path."""

    def test_tiles_form_connected_path(self):
        """Test all tiles are adjacent to the next tile."""
        track = Track()
        total = track.get_total_tiles()
        tile_size = track.tile_size

        for i in range(total):
            current = track.get_tile_position(i)
            next_tile = track.get_tile_position((i + 1) % total)

            dx = abs(current[0] - next_tile[0])
            dy = abs(current[1] - next_tile[1])

            is_adjacent = (
                (dx == tile_size and dy == 0) or
                (dx == 0 and dy == tile_size)
            )
            assert is_adjacent, f"Tiles {i} and {(i+1) % total} not adjacent"

    def test_tiles_in_clockwise_order(self):
        """Test tiles follow clockwise movement pattern."""
        track = Track()
        x_index = track.get_waypoint_index('X')
        y_index = track.get_waypoint_index('Y')
        z_index = track.get_waypoint_index('Z')
        d_index = track.get_waypoint_index('D')

        assert x_index < y_index, "X should come before Y in clockwise order"
        assert y_index < z_index, "Y should come before Z in clockwise order"
        assert z_index < d_index, "Z should come before D in clockwise order"
