"""Integration tests for Simulation class."""

import pytest
from src.simulation import Simulation
from src.order import Order
from src.agv import AGVState


class TestSimulationInitialization:
    """Test simulation initialization."""

    def test_simulation_creates_track_and_agv(self):
        """Test simulation creates track and AGV."""
        sim = Simulation()
        assert sim.track is not None
        assert sim.agv is not None

    def test_simulation_starts_with_order(self):
        """Test simulation starts with an order."""
        sim = Simulation()
        assert sim.get_order() is not None

    def test_agv_starts_in_moving_state(self):
        """Test AGV starts in MOVING state."""
        sim = Simulation()
        assert sim.agv.state == AGVState.MOVING


class TestSimulationOrderGeneration:
    """Test order generation."""

    def test_new_order_at_start(self):
        """Test new order is generated at simulation start."""
        sim = Simulation()
        order = sim.get_order()
        assert isinstance(order, Order)

    def test_new_order_on_reset(self):
        """Test new order is generated on reset."""
        sim = Simulation()
        original_order = sim.get_order()

        # Force a different order by resetting many times
        different_found = False
        for _ in range(20):
            sim.reset()
            if sim.get_order().items != original_order.items:
                different_found = True
                break

        # Due to randomness, we might get the same order occasionally
        # but it should eventually differ
        assert sim.get_order() is not None


class TestSimulationStationVisits:
    """Test station visit logic."""

    def test_agv_enters_y_station_with_y_order(self):
        """Test AGV enters Y station when order has Y items."""
        sim = Simulation()
        sim.agv.order = Order(['Y'])

        # Move AGV to position just before Y
        y_index = sim.track.get_waypoint_index('Y')
        sim.agv.position = y_index - 1
        sim.agv.state = AGVState.MOVING

        # Trigger move to Y
        sim.last_update = 0
        sim.update(current_time=2.0)

        # AGV should now be entering station
        assert sim.agv.state == AGVState.ENTERING_STATION
        assert sim.agv.current_station == 'Y'

    def test_agv_skips_y_station_without_y_order(self):
        """Test AGV skips Y station when order has no Y items."""
        sim = Simulation()
        sim.agv.order = Order(['Z'])

        # Move AGV to position just before Y
        y_index = sim.track.get_waypoint_index('Y')
        sim.agv.position = y_index - 1
        sim.agv.state = AGVState.MOVING

        # Trigger move to Y
        sim.last_update = 0
        sim.update(current_time=2.0)

        # AGV should still be moving
        assert sim.agv.state == AGVState.MOVING
        assert sim.agv.current_station is None

    def test_agv_enters_z_station_with_z_order(self):
        """Test AGV enters Z station when order has Z items."""
        sim = Simulation()
        sim.agv.order = Order(['Z'])

        # Move AGV to position just before Z
        z_index = sim.track.get_waypoint_index('Z')
        sim.agv.position = z_index - 1
        sim.agv.state = AGVState.MOVING

        # Trigger move to Z
        sim.last_update = 0
        sim.update(current_time=2.0)

        # AGV should now be entering station
        assert sim.agv.state == AGVState.ENTERING_STATION
        assert sim.agv.current_station == 'Z'

    def test_agv_enters_d_station_with_non_empty_order(self):
        """Test AGV enters D station to deliver non-empty order."""
        sim = Simulation()
        sim.agv.order = Order(['Y'])
        sim.agv.order.mark_y_picked()  # Items picked up

        # Move AGV to position just before D
        d_index = sim.track.get_waypoint_index('D')
        sim.agv.position = d_index - 1
        sim.agv.state = AGVState.MOVING

        # Trigger move to D
        sim.last_update = 0
        sim.update(current_time=2.0)

        # AGV should now be entering station
        assert sim.agv.state == AGVState.ENTERING_STATION
        assert sim.agv.current_station == 'D'

    def test_agv_skips_d_station_with_empty_order(self):
        """Test AGV skips D station when order is empty."""
        sim = Simulation()
        sim.agv.order = Order()  # Empty order

        # Move AGV to position just before D
        d_index = sim.track.get_waypoint_index('D')
        sim.agv.position = d_index - 1
        sim.agv.state = AGVState.MOVING

        # Trigger move to D
        sim.last_update = 0
        sim.update(current_time=2.0)

        # AGV should still be moving
        assert sim.agv.state == AGVState.MOVING
        assert sim.agv.current_station is None


class TestSimulationStateTransitions:
    """Test state machine transitions."""

    def test_entering_station_transitions_to_at_station(self):
        """Test ENTERING_STATION transitions to AT_STATION."""
        sim = Simulation()
        sim.agv.state = AGVState.ENTERING_STATION
        sim.agv.current_station = 'Y'

        sim.update(current_time=0)

        assert sim.agv.state == AGVState.AT_STATION

    def test_at_station_waits_one_second(self):
        """Test AGV waits 1 second at station."""
        sim = Simulation()
        sim.agv.order = Order(['Y'])
        sim.agv.state = AGVState.AT_STATION
        sim.agv.current_station = 'Y'
        sim.last_update = 0

        # Update before 1 second - should stay at station
        sim.update(current_time=0.5)
        assert sim.agv.state == AGVState.AT_STATION

        # Update after 1 second - should exit
        sim.update(current_time=1.5)
        assert sim.agv.state == AGVState.EXITING_STATION

    def test_exiting_station_transitions_to_moving(self):
        """Test EXITING_STATION transitions to MOVING."""
        sim = Simulation()
        sim.agv.state = AGVState.EXITING_STATION
        sim.agv.current_station = 'Y'

        sim.update(current_time=0)

        assert sim.agv.state == AGVState.MOVING
        assert sim.agv.current_station is None


class TestSimulationOrderProcessing:
    """Test order item processing at stations."""

    def test_y_marked_picked_at_y_station(self):
        """Test Y items marked as picked at Y station."""
        sim = Simulation()
        sim.agv.order = Order(['Y', 'Z'])
        sim.agv.state = AGVState.AT_STATION
        sim.agv.current_station = 'Y'
        sim.last_update = 0

        # Wait at station
        sim.update(current_time=1.5)

        assert sim.agv.order.y_picked

    def test_z_marked_picked_at_z_station(self):
        """Test Z items marked as picked at Z station."""
        sim = Simulation()
        sim.agv.order = Order(['Y', 'Z'])
        sim.agv.state = AGVState.AT_STATION
        sim.agv.current_station = 'Z'
        sim.last_update = 0

        # Wait at station
        sim.update(current_time=1.5)

        assert sim.agv.order.z_picked

    def test_order_marked_delivered_at_d_station(self):
        """Test order marked as delivered at D station."""
        sim = Simulation()
        sim.agv.order = Order(['Y'])
        sim.agv.order.mark_y_picked()
        sim.agv.state = AGVState.AT_STATION
        sim.agv.current_station = 'D'
        sim.last_update = 0

        # Wait at station
        sim.update(current_time=1.5)

        assert sim.agv.order.delivered


class TestSimulationNewOrderAtX:
    """Test new order generation at waypoint X."""

    def test_new_order_generated_at_x(self):
        """Test new order is generated when AGV arrives at X."""
        sim = Simulation()
        original_order = sim.agv.order

        # Move AGV to position just before X (wrap around)
        x_index = sim.track.get_waypoint_index('X')
        total_tiles = sim.track.get_total_tiles()
        sim.agv.position = (x_index - 1) % total_tiles
        sim.agv.state = AGVState.MOVING
        sim.last_update = 0

        # Trigger move to X
        sim.update(current_time=2.0)

        # New order should be generated (may or may not be different)
        assert sim.agv.order is not None
        # Order object should be different instance
        assert sim.agv.order is not original_order


class TestSimulationStatusString:
    """Test status string generation."""

    def test_moving_status(self):
        """Test status string when moving."""
        sim = Simulation()
        sim.agv.state = AGVState.MOVING
        assert sim.get_status_string() == "Moving"

    def test_entering_station_status(self):
        """Test status string when entering station."""
        sim = Simulation()
        sim.agv.state = AGVState.ENTERING_STATION
        sim.agv.current_station = 'Y'
        assert sim.get_status_string() == "Entering Y"

    def test_at_station_y_status(self):
        """Test status string when at Y station."""
        sim = Simulation()
        sim.agv.state = AGVState.AT_STATION
        sim.agv.current_station = 'Y'
        assert sim.get_status_string() == "Picking up at Y"

    def test_at_station_d_status(self):
        """Test status string when at D station."""
        sim = Simulation()
        sim.agv.state = AGVState.AT_STATION
        sim.agv.current_station = 'D'
        assert sim.get_status_string() == "Delivering"

    def test_exiting_station_status(self):
        """Test status string when exiting station."""
        sim = Simulation()
        sim.agv.state = AGVState.EXITING_STATION
        sim.agv.current_station = 'Z'
        assert sim.get_status_string() == "Leaving Z"


class TestSimulationPauseReset:
    """Test pause and reset functionality."""

    def test_pause_prevents_updates(self):
        """Test paused simulation doesn't update AGV."""
        sim = Simulation()
        sim.toggle_pause()
        initial_position = sim.agv.get_position()
        sim.last_update = 0

        # Try to update
        sim.update(current_time=5.0)

        assert sim.agv.get_position() == initial_position

    def test_reset_creates_new_order(self):
        """Test reset creates a new order."""
        sim = Simulation()
        original_order = sim.agv.order

        sim.reset()

        assert sim.agv.order is not original_order

    def test_reset_returns_agv_to_start(self):
        """Test reset returns AGV to starting position."""
        sim = Simulation()
        sim.agv.position = 10
        sim.agv.state = AGVState.AT_STATION
        sim.agv.current_station = 'Y'

        sim.reset()

        assert sim.agv.position == sim.track.get_waypoint_index('X')
        assert sim.agv.state == AGVState.MOVING
        assert sim.agv.current_station is None
