"""Tests for Order class."""

import pytest
from src.order import Order


class TestOrderInitialization:
    """Test order initialization."""

    def test_empty_order_initialization(self):
        """Test creating an empty order."""
        order = Order()
        assert order.items == []
        assert not order.y_picked
        assert not order.z_picked
        assert not order.delivered

    def test_order_with_items(self):
        """Test creating an order with items."""
        order = Order(['Y', 'Z', 'Y'])
        assert order.items == ['Y', 'Z', 'Y']
        assert not order.y_picked
        assert not order.z_picked
        assert not order.delivered


class TestOrderGeneration:
    """Test random order generation."""

    def test_generate_random_returns_order(self):
        """Test generate_random returns an Order instance."""
        order = Order.generate_random()
        assert isinstance(order, Order)

    def test_generate_random_never_exceeds_four_items(self):
        """Test random orders never have more than 4 items."""
        for _ in range(100):
            order = Order.generate_random()
            assert len(order.items) <= 4

    def test_generate_random_only_contains_y_and_z(self):
        """Test random orders only contain Y and Z items."""
        for _ in range(100):
            order = Order.generate_random()
            for item in order.items:
                assert item in ['Y', 'Z']


class TestOrderHasItems:
    """Test has_y and has_z methods."""

    def test_has_y_with_y_items(self):
        """Test has_y returns True when order has Y items."""
        order = Order(['Y', 'Y'])
        assert order.has_y()

    def test_has_y_without_y_items(self):
        """Test has_y returns False when order has no Y items."""
        order = Order(['Z', 'Z'])
        assert not order.has_y()

    def test_has_z_with_z_items(self):
        """Test has_z returns True when order has Z items."""
        order = Order(['Z', 'Z'])
        assert order.has_z()

    def test_has_z_without_z_items(self):
        """Test has_z returns False when order has no Z items."""
        order = Order(['Y', 'Y'])
        assert not order.has_z()

    def test_has_both_with_mixed_order(self):
        """Test has_y and has_z both return True for mixed order."""
        order = Order(['Y', 'Z'])
        assert order.has_y()
        assert order.has_z()

    def test_empty_order_has_neither(self):
        """Test empty order has neither Y nor Z."""
        order = Order()
        assert not order.has_y()
        assert not order.has_z()


class TestOrderStateTracking:
    """Test pick up and delivery state tracking."""

    def test_mark_y_picked(self):
        """Test marking Y items as picked."""
        order = Order(['Y', 'Z'])
        order.mark_y_picked()
        assert order.y_picked
        assert not order.z_picked

    def test_mark_z_picked(self):
        """Test marking Z items as picked."""
        order = Order(['Y', 'Z'])
        order.mark_z_picked()
        assert not order.y_picked
        assert order.z_picked

    def test_mark_delivered(self):
        """Test marking order as delivered."""
        order = Order(['Y', 'Z'])
        order.mark_delivered()
        assert order.delivered


class TestOrderIsEmpty:
    """Test is_empty method."""

    def test_is_empty_with_no_items(self):
        """Test is_empty returns True for empty order."""
        order = Order()
        assert order.is_empty()

    def test_is_empty_with_items(self):
        """Test is_empty returns False for non-empty order."""
        order = Order(['Y'])
        assert not order.is_empty()


class TestOrderIsComplete:
    """Test is_complete method."""

    def test_empty_order_is_complete(self):
        """Test empty order is always complete."""
        order = Order()
        assert order.is_complete()

    def test_y_only_order_complete_after_y_picked_and_delivered(self):
        """Test Y-only order is complete after Y picked and delivered."""
        order = Order(['Y', 'Y'])
        assert not order.is_complete()

        order.mark_y_picked()
        assert not order.is_complete()

        order.mark_delivered()
        assert order.is_complete()

    def test_z_only_order_complete_after_z_picked_and_delivered(self):
        """Test Z-only order is complete after Z picked and delivered."""
        order = Order(['Z', 'Z'])
        assert not order.is_complete()

        order.mark_z_picked()
        assert not order.is_complete()

        order.mark_delivered()
        assert order.is_complete()

    def test_mixed_order_requires_both_picked_and_delivered(self):
        """Test mixed order requires Y, Z picked and delivered."""
        order = Order(['Y', 'Z'])
        assert not order.is_complete()

        order.mark_y_picked()
        assert not order.is_complete()

        order.mark_z_picked()
        assert not order.is_complete()

        order.mark_delivered()
        assert order.is_complete()


class TestOrderDisplayString:
    """Test get_display_string method."""

    def test_empty_order_display(self):
        """Test empty order displays 'Empty'."""
        order = Order()
        assert order.get_display_string() == "Empty"

    def test_single_item_display(self):
        """Test single item order display."""
        order = Order(['Y'])
        assert order.get_display_string() == "Y"

    def test_multiple_items_display(self):
        """Test multiple items display with commas."""
        order = Order(['Y', 'Z', 'Y'])
        assert order.get_display_string() == "Y, Z, Y"


class TestOrderRepr:
    """Test __repr__ method."""

    def test_repr_shows_items(self):
        """Test repr shows items list."""
        order = Order(['Y', 'Z'])
        assert repr(order) == "Order(['Y', 'Z'])"

    def test_repr_empty_order(self):
        """Test repr for empty order."""
        order = Order()
        assert repr(order) == "Order([])"
