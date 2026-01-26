"""Order module for AGV simulation."""

import random


class Order:
    """Represents an order with Y and Z items to pick up and deliver."""

    def __init__(self, items=None):
        """Initialize an order.

        Args:
            items: List of 'Y' and 'Z' strings, or None for empty order
        """
        self.items = items if items is not None else []
        self.y_picked = False
        self.z_picked = False
        self.delivered = False

    @classmethod
    def generate_random(cls):
        """Create a random order with 0-4 items.

        Returns:
            New Order instance with random Y/Z combination
        """
        num_items = random.randint(0, 4)
        items = [random.choice(['Y', 'Z']) for _ in range(num_items)]
        return cls(items)

    def has_y(self):
        """Check if order contains Y items.

        Returns:
            True if order has at least one Y item
        """
        return 'Y' in self.items

    def has_z(self):
        """Check if order contains Z items.

        Returns:
            True if order has at least one Z item
        """
        return 'Z' in self.items

    def mark_y_picked(self):
        """Mark all Y items as picked up."""
        self.y_picked = True

    def mark_z_picked(self):
        """Mark all Z items as picked up."""
        self.z_picked = True

    def mark_delivered(self):
        """Mark the order as delivered."""
        self.delivered = True

    def is_empty(self):
        """Check if order has no items.

        Returns:
            True if order has no items
        """
        return len(self.items) == 0

    def is_complete(self):
        """Check if all items are picked and delivered.

        Returns:
            True if order is complete (or empty)
        """
        if self.is_empty():
            return True

        y_done = not self.has_y() or self.y_picked
        z_done = not self.has_z() or self.z_picked

        return y_done and z_done and self.delivered

    def get_display_string(self):
        """Get string representation for UI display.

        Returns:
            Formatted string like "Y, Y, Z" or "Empty"
        """
        if self.is_empty():
            return "Empty"
        return ", ".join(self.items)

    def __repr__(self):
        """Return string representation for debugging."""
        return f"Order({self.items})"
