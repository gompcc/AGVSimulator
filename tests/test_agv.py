"""Tests for AGV class."""

import pytest
from src.track import Track
from src.agv import AGV


class TestAGVInitialization:
    """Test AGV initialization."""

    def test_agv_starts_at_waypoint_x_by_default(self):
        """Test AGV starts at waypoint X by default."""
        track = Track()
        agv = AGV(track)
        expected_position = track.get_waypoint_index('X')
        assert agv.get_position() == expected_position

    def test_agv_starts_at_custom_position(self):
        """Test AGV can start at a custom position."""
        track = Track()
        agv = AGV(track, start_position=5)
        assert agv.get_position() == 5

    def test_agv_starts_without_cart(self):
        """Test AGV starts with no cart."""
        track = Track()
        agv = AGV(track)
        assert agv.cart is None
        assert not agv.has_cart()


class TestAGVMovement:
    """Test AGV movement functionality."""

    def test_move_advances_tile_index_by_one(self):
        """Test move() advances tile index by 1."""
        track = Track()
        agv = AGV(track, start_position=0)
        agv.move()
        assert agv.get_position() == 1

    def test_move_follows_track_sequence(self):
        """Test move() follows the track tile sequence."""
        track = Track()
        agv = AGV(track, start_position=0)

        positions = [agv.get_position()]
        for _ in range(5):
            agv.move()
            positions.append(agv.get_position())

        for i in range(len(positions) - 1):
            assert positions[i + 1] == positions[i] + 1

    def test_wraparound_from_last_tile(self):
        """Test moving from last tile returns to tile 0."""
        track = Track()
        last_tile = track.get_total_tiles() - 1
        agv = AGV(track, start_position=last_tile)
        agv.move()
        assert agv.get_position() == 0

    def test_wraparound_position_equals_start(self):
        """Test position after full loop equals starting position."""
        track = Track()
        agv = AGV(track, start_position=0)
        total_tiles = track.get_total_tiles()

        for _ in range(total_tiles):
            agv.move()

        assert agv.get_position() == 0

    def test_multiple_consecutive_moves(self):
        """Test multiple consecutive moves follow track correctly."""
        track = Track()
        agv = AGV(track, start_position=0)

        for expected in range(1, 11):
            agv.move()
            assert agv.get_position() == expected % track.get_total_tiles()

    def test_full_loop_returns_to_start(self):
        """Test AGV can complete a full loop and return to start."""
        track = Track()
        start_pos = track.get_waypoint_index('X')
        agv = AGV(track)

        for _ in range(track.get_total_tiles()):
            agv.move()

        assert agv.get_position() == start_pos


class TestAGVPosition:
    """Test AGV position methods."""

    def test_get_pixel_position_returns_tuple_of_integers(self):
        """Test get_pixel_position returns tuple of two integers."""
        track = Track()
        agv = AGV(track)
        pos = agv.get_pixel_position()

        assert isinstance(pos, tuple)
        assert len(pos) == 2
        assert isinstance(pos[0], int)
        assert isinstance(pos[1], int)

    def test_get_pixel_position_changes_after_move(self):
        """Test get_pixel_position changes after move() is called."""
        track = Track()
        agv = AGV(track, start_position=0)
        pos_before = agv.get_pixel_position()
        agv.move()
        pos_after = agv.get_pixel_position()

        assert pos_before != pos_after

    def test_position_always_valid(self):
        """Test position is always valid (0 <= position < total_tiles)."""
        track = Track()
        agv = AGV(track)
        total = track.get_total_tiles()

        for _ in range(total * 2):
            pos = agv.get_position()
            assert 0 <= pos < total
            agv.move()


class TestAGVReset:
    """Test AGV reset functionality."""

    def test_reset_returns_to_waypoint_x(self):
        """Test reset() returns AGV to waypoint X."""
        track = Track()
        agv = AGV(track)

        for _ in range(10):
            agv.move()

        agv.reset()
        assert agv.get_position() == track.get_waypoint_index('X')

    def test_reset_clears_cart(self):
        """Test reset() clears the carried cart."""
        from src.cart import Cart
        from src.order import Order

        track = Track()
        agv = AGV(track)
        agv.cart = Cart(Order(['Y']))

        agv.reset()
        assert agv.cart is None
        assert not agv.has_cart()


class TestAGVHasCart:
    """Test has_cart method."""

    def test_has_cart_false_when_none(self):
        track = Track()
        agv = AGV(track)
        assert not agv.has_cart()

    def test_has_cart_true_when_carrying(self):
        from src.cart import Cart
        from src.order import Order

        track = Track()
        agv = AGV(track)
        agv.cart = Cart(Order(['Y']))
        assert agv.has_cart()
