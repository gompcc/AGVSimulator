"""Integration tests for Simulation class."""

import pytest
from src.simulation import Simulation
from src.order import Order
from src.agv import AGVState
from src.cart import Cart, Station


class TestSimulationInitialization:
    """Test simulation initialization."""

    def test_simulation_creates_track_and_agv(self):
        sim = Simulation()
        assert sim.track is not None
        assert sim.agv is not None

    def test_simulation_has_stations(self):
        sim = Simulation()
        assert 'X' in sim.stations
        assert 'Y' in sim.stations
        assert 'Z' in sim.stations
        assert 'D' in sim.stations

    def test_x_station_prefilled_with_50_carts(self):
        sim = Simulation()
        assert sim.stations['X'].cart_count() == 50

    def test_y_z_d_stations_start_empty(self):
        sim = Simulation()
        assert sim.stations['Y'].cart_count() == 0
        assert sim.stations['Z'].cart_count() == 0
        assert sim.stations['D'].cart_count() == 0

    def test_station_capacities(self):
        sim = Simulation()
        assert sim.stations['X'].capacity == 50
        assert sim.stations['Y'].capacity == 3
        assert sim.stations['Z'].capacity == 4
        assert sim.stations['D'].capacity == 1

    def test_agv_starts_in_moving_state(self):
        sim = Simulation()
        assert sim.agv.state == AGVState.MOVING

    def test_agv_starts_without_cart(self):
        sim = Simulation()
        assert not sim.agv.has_cart()


class TestSimulationCartPickupAtX:
    """Test cart pickup at X station."""

    def test_agv_stops_at_x_when_no_cart(self):
        """AGV without a cart stops at X when X has carts."""
        sim = Simulation()
        sim.agv.cart = None

        x_index = sim.track.get_waypoint_index('X')
        sim.agv.position = x_index - 1
        sim.agv.state = AGVState.MOVING
        sim.last_update = 0

        sim.update(current_time=2.0)

        assert sim.agv.state == AGVState.ENTERING_STATION
        assert sim.agv.current_station == 'X'

    def test_agv_picks_up_cart_at_x(self):
        """After waiting at X, AGV picks up a cart."""
        sim = Simulation()
        sim.agv.cart = None
        sim.agv.state = AGVState.AT_STATION
        sim.agv.current_station = 'X'
        sim.last_update = 0

        initial_x_count = sim.stations['X'].cart_count()

        sim.update(current_time=1.5)

        assert sim.agv.has_cart()
        assert sim.stations['X'].cart_count() == initial_x_count - 1
        assert sim.agv.state == AGVState.EXITING_STATION

    def test_agv_skips_x_when_carrying_cart(self):
        """AGV already carrying a cart skips X."""
        sim = Simulation()
        sim.agv.cart = Cart(Order(['Y']))

        x_index = sim.track.get_waypoint_index('X')
        total_tiles = sim.track.get_total_tiles()
        sim.agv.position = (x_index - 1) % total_tiles
        sim.agv.state = AGVState.MOVING
        sim.last_update = 0

        sim.update(current_time=2.0)

        assert sim.agv.state == AGVState.MOVING or sim.agv.current_station != 'X'


class TestSimulationCartDropOffAtYZ:
    """Test cart drop-off at Y/Z stations."""

    def test_agv_stops_at_y_with_cart_needing_y(self):
        sim = Simulation()
        sim.agv.cart = Cart(Order(['Y']))

        y_index = sim.track.get_waypoint_index('Y')
        sim.agv.position = y_index - 1
        sim.agv.state = AGVState.MOVING
        sim.last_update = 0

        sim.update(current_time=2.0)

        assert sim.agv.state == AGVState.ENTERING_STATION
        assert sim.agv.current_station == 'Y'

    def test_agv_drops_off_cart_at_y(self):
        sim = Simulation()
        cart = Cart(Order(['Y', 'Y']))
        sim.agv.cart = cart
        sim.agv.state = AGVState.AT_STATION
        sim.agv.current_station = 'Y'
        sim.last_update = 0

        sim.update(current_time=1.5)

        assert not sim.agv.has_cart()
        assert sim.stations['Y'].cart_count() == 1
        # Cart should have started Y processing
        dropped = sim.stations['Y'].carts[0]
        assert dropped.y_processed
        assert dropped.remaining_processing_time == 4.0

    def test_agv_stops_at_z_with_cart_needing_z(self):
        sim = Simulation()
        sim.agv.cart = Cart(Order(['Z']))

        z_index = sim.track.get_waypoint_index('Z')
        sim.agv.position = z_index - 1
        sim.agv.state = AGVState.MOVING
        sim.last_update = 0

        sim.update(current_time=2.0)

        assert sim.agv.state == AGVState.ENTERING_STATION
        assert sim.agv.current_station == 'Z'

    def test_agv_drops_off_cart_at_z(self):
        sim = Simulation()
        cart = Cart(Order(['Z', 'Z']))
        sim.agv.cart = cart
        sim.agv.state = AGVState.AT_STATION
        sim.agv.current_station = 'Z'
        sim.last_update = 0

        sim.update(current_time=1.5)

        assert not sim.agv.has_cart()
        assert sim.stations['Z'].cart_count() == 1
        dropped = sim.stations['Z'].carts[0]
        assert dropped.z_processed
        assert dropped.remaining_processing_time == 4.0

    def test_agv_skips_y_with_cart_not_needing_y(self):
        sim = Simulation()
        sim.agv.cart = Cart(Order(['Z']))

        y_index = sim.track.get_waypoint_index('Y')
        sim.agv.position = y_index - 1
        sim.agv.state = AGVState.MOVING
        sim.last_update = 0

        sim.update(current_time=2.0)

        assert sim.agv.state == AGVState.MOVING
        assert sim.agv.current_station is None


class TestSimulationCartSwap:
    """Test cart swap at Y/Z stations."""

    def test_swap_at_y_station(self):
        """Drop off a cart needing Y, pick up a ready cart."""
        sim = Simulation()

        # Put a ready cart at Y
        ready_cart = Cart(Order(['Y']))
        ready_cart.y_processed = True
        ready_cart.remaining_processing_time = 0
        sim.stations['Y'].carts.append(ready_cart)

        # AGV carries a cart needing Y
        new_cart = Cart(Order(['Y', 'Z']))
        sim.agv.cart = new_cart
        sim.agv.state = AGVState.AT_STATION
        sim.agv.current_station = 'Y'
        sim.last_update = 0

        sim.update(current_time=1.5)

        # AGV should now carry the ready cart
        assert sim.agv.cart is ready_cart
        # The new cart should be at Y station
        assert new_cart in sim.stations['Y'].carts
        assert sim.agv.state == AGVState.EXITING_STATION


class TestSimulationWaitAtFullStation:
    """Test waiting when station is full and no carts ready."""

    def test_wait_at_full_y_station(self):
        """AGV waits when Y is full and no carts are ready."""
        sim = Simulation()

        # Fill Y to capacity with processing carts
        for _ in range(3):
            cart = Cart(Order(['Y']))
            cart.y_processed = True
            cart.remaining_processing_time = 10.0
            sim.stations['Y'].carts.append(cart)

        # AGV carries cart needing Y
        sim.agv.cart = Cart(Order(['Y']))
        sim.agv.state = AGVState.AT_STATION
        sim.agv.current_station = 'Y'
        sim.last_update = 0

        # Update — should keep waiting (station full, no ready carts)
        result = sim.update(current_time=1.5)

        assert sim.agv.state == AGVState.AT_STATION
        assert sim.agv.has_cart()  # Still carrying

    def test_swap_when_cart_finishes_at_full_station(self):
        """AGV swaps when a cart finishes at a full station."""
        sim = Simulation()

        # Fill Y with 2 processing + 1 ready
        for _ in range(2):
            cart = Cart(Order(['Y']))
            cart.y_processed = True
            cart.remaining_processing_time = 10.0
            sim.stations['Y'].carts.append(cart)
        ready = Cart(Order(['Y']))
        ready.y_processed = True
        ready.remaining_processing_time = 0
        sim.stations['Y'].carts.append(ready)

        # AGV carries cart needing Y
        agv_cart = Cart(Order(['Y', 'Z']))
        sim.agv.cart = agv_cart
        sim.agv.state = AGVState.AT_STATION
        sim.agv.current_station = 'Y'
        sim.last_update = 0

        sim.update(current_time=1.5)

        # Should have swapped
        assert sim.agv.cart is ready
        assert agv_cart in sim.stations['Y'].carts
        assert sim.agv.state == AGVState.EXITING_STATION


class TestSimulationCartProcessing:
    """Test cart processing countdown."""

    def test_processing_countdown(self):
        """Cart processing time decrements over time."""
        sim = Simulation()
        cart = Cart(Order(['Y', 'Y']))
        cart.y_processed = True
        cart.remaining_processing_time = 4.0
        sim.stations['Y'].carts.append(cart)

        sim.last_processing_update = 0
        sim.last_update = 0
        # 1 second elapsed at speed 1
        sim.update(current_time=1.0)

        assert cart.remaining_processing_time == pytest.approx(3.0, abs=0.01)

    def test_processing_affected_by_speed(self):
        """Cart processing is affected by speed multiplier."""
        sim = Simulation()
        sim.speed = 2
        cart = Cart(Order(['Y', 'Y']))
        cart.y_processed = True
        cart.remaining_processing_time = 4.0
        sim.stations['Y'].carts.append(cart)

        sim.last_processing_update = 0
        sim.last_update = 0
        sim.update(current_time=1.0)

        # 1 second at speed 2 = 2 seconds of processing
        assert cart.remaining_processing_time == pytest.approx(2.0, abs=0.01)

    def test_processing_does_not_go_below_zero(self):
        """Processing time clamped to zero."""
        sim = Simulation()
        cart = Cart(Order(['Y']))
        cart.y_processed = True
        cart.remaining_processing_time = 0.5
        sim.stations['Y'].carts.append(cart)

        sim.last_processing_update = 0
        sim.last_update = 0
        sim.update(current_time=5.0)

        assert cart.remaining_processing_time == 0


class TestSimulationDeliveryAtD:
    """Test delivery at D station."""

    def test_agv_stops_at_d_with_cart(self):
        sim = Simulation()
        sim.agv.cart = Cart(Order(['Y']))

        d_index = sim.track.get_waypoint_index('D')
        sim.agv.position = d_index - 1
        sim.agv.state = AGVState.MOVING
        sim.last_update = 0

        sim.update(current_time=2.0)

        assert sim.agv.state == AGVState.ENTERING_STATION
        assert sim.agv.current_station == 'D'

    def test_agv_delivers_cart_at_d(self):
        sim = Simulation()
        cart = Cart(Order(['Y']))
        sim.agv.cart = cart
        sim.agv.state = AGVState.AT_STATION
        sim.agv.current_station = 'D'
        sim.last_update = 0

        initial_x_count = sim.stations['X'].cart_count()

        sim.update(current_time=1.5)

        assert not sim.agv.has_cart()
        assert sim.agv.state == AGVState.EXITING_STATION
        # Cart recycled back to X
        assert sim.stations['X'].cart_count() == initial_x_count + 1

    def test_agv_skips_d_without_cart(self):
        sim = Simulation()
        sim.agv.cart = None

        d_index = sim.track.get_waypoint_index('D')
        sim.agv.position = d_index - 1
        sim.agv.state = AGVState.MOVING
        sim.last_update = 0

        sim.update(current_time=2.0)

        assert sim.agv.state == AGVState.MOVING
        assert sim.agv.current_station is None


class TestSimulationCartRecycling:
    """Test cart recycling at D."""

    def test_delivered_cart_gets_new_order(self):
        sim = Simulation()
        original_order = Order(['Y', 'Z'])
        cart = Cart(original_order)
        cart.y_processed = True
        cart.z_processed = True
        sim.agv.cart = cart
        sim.agv.state = AGVState.AT_STATION
        sim.agv.current_station = 'D'
        sim.last_update = 0

        sim.update(current_time=1.5)

        # Cart is now at X with reset state
        recycled = sim.stations['X'].carts[-1]
        assert recycled is cart
        assert not recycled.y_processed
        assert not recycled.z_processed
        assert recycled.remaining_processing_time == 0


class TestSimulationStateTransitions:
    """Test state machine transitions."""

    def test_entering_station_transitions_to_at_station(self):
        sim = Simulation()
        sim.agv.state = AGVState.ENTERING_STATION
        sim.agv.current_station = 'Y'

        sim.update(current_time=0)

        assert sim.agv.state == AGVState.AT_STATION

    def test_exiting_station_transitions_to_moving(self):
        sim = Simulation()
        sim.agv.state = AGVState.EXITING_STATION
        sim.agv.current_station = 'Y'

        sim.update(current_time=0)

        assert sim.agv.state == AGVState.MOVING
        assert sim.agv.current_station is None


class TestSimulationStatusString:
    """Test status string generation."""

    def test_moving_status(self):
        sim = Simulation()
        sim.agv.state = AGVState.MOVING
        assert sim.get_status_string() == "Moving"

    def test_entering_station_status(self):
        sim = Simulation()
        sim.agv.state = AGVState.ENTERING_STATION
        sim.agv.current_station = 'Y'
        assert sim.get_status_string() == "Entering Y"

    def test_at_x_station_status(self):
        sim = Simulation()
        sim.agv.state = AGVState.AT_STATION
        sim.agv.current_station = 'X'
        assert sim.get_status_string() == "Picking up cart"

    def test_at_y_station_with_cart_status(self):
        sim = Simulation()
        sim.agv.state = AGVState.AT_STATION
        sim.agv.current_station = 'Y'
        sim.agv.cart = Cart(Order(['Y']))
        assert sim.get_status_string() == "Dropping off cart at Y"

    def test_at_y_station_without_cart_status(self):
        sim = Simulation()
        sim.agv.state = AGVState.AT_STATION
        sim.agv.current_station = 'Y'
        sim.agv.cart = None
        assert sim.get_status_string() == "Picking up cart at Y"

    def test_at_d_station_status(self):
        sim = Simulation()
        sim.agv.state = AGVState.AT_STATION
        sim.agv.current_station = 'D'
        assert sim.get_status_string() == "Delivering cart"

    def test_exiting_station_status(self):
        sim = Simulation()
        sim.agv.state = AGVState.EXITING_STATION
        sim.agv.current_station = 'Z'
        assert sim.get_status_string() == "Leaving Z"


class TestSimulationPauseReset:
    """Test pause and reset functionality."""

    def test_pause_prevents_updates(self):
        sim = Simulation()
        sim.toggle_pause()
        initial_position = sim.agv.get_position()
        sim.last_update = 0

        sim.update(current_time=5.0)

        assert sim.agv.get_position() == initial_position

    def test_reset_clears_agv_cart(self):
        sim = Simulation()
        sim.agv.cart = Cart(Order(['Y']))
        sim.reset()
        assert not sim.agv.has_cart()

    def test_reset_returns_agv_to_start(self):
        sim = Simulation()
        sim.agv.position = 10
        sim.agv.state = AGVState.AT_STATION
        sim.agv.current_station = 'Y'

        sim.reset()

        assert sim.agv.position == sim.track.get_waypoint_index('X')
        assert sim.agv.state == AGVState.MOVING
        assert sim.agv.current_station is None

    def test_reset_refills_x_clears_others(self):
        sim = Simulation()

        # Move some carts around
        sim.stations['X'].carts.pop()
        sim.stations['Y'].carts.append(Cart(Order(['Y'])))

        sim.reset()

        assert sim.stations['X'].cart_count() == 50
        assert sim.stations['Y'].cart_count() == 0
        assert sim.stations['Z'].cart_count() == 0
        assert sim.stations['D'].cart_count() == 0


class TestSimulationGetOrder:
    """Test get_order returns carried cart's order."""

    def test_get_order_returns_none_when_no_cart(self):
        sim = Simulation()
        assert sim.get_order() is None

    def test_get_order_returns_cart_order(self):
        sim = Simulation()
        order = Order(['Y', 'Z'])
        sim.agv.cart = Cart(order)
        assert sim.get_order() is order


class TestSimulationStationCapacityLimits:
    """Test station capacity limits."""

    def test_y_station_capacity_limit(self):
        sim = Simulation()
        station = sim.stations['Y']
        assert station.capacity == 3

        for i in range(3):
            station.carts.append(Cart(Order(['Y'])))
        assert not station.has_capacity()

    def test_z_station_capacity_limit(self):
        sim = Simulation()
        station = sim.stations['Z']
        assert station.capacity == 4

        for i in range(4):
            station.carts.append(Cart(Order(['Z'])))
        assert not station.has_capacity()
