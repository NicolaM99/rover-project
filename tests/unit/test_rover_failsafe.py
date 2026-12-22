"""Unit tests for RoverController fail-safe, shutdown, and obstacle avoidance."""

from __future__ import annotations

import pytest

from core.navigation import Navigation
from core.rover_controller import EmergencyStopActiveError, RoverController
from core.sensor_manager import SensorManager
from hardware.interfaces import MockMotorDriver, MockUltrasonicSensor
from hardware.motor_control import MotorControl
from hardware.sensor_drivers import SensorDrivers


def _make_rover(
    readings: list[float] | None = None,
    simulate_timeout: bool = False,
    max_speed: float = 0.8,
    stop_dist: float = 25.0,
) -> tuple[RoverController, MockMotorDriver]:
    cfg = {
        "safety": {
            "max_speed": max_speed,
            "max_angular_speed": 0.5,
            "obstacle_stop_distance_cm": stop_dist,
            "sensor_timeout_s": 0.2,
        }
    }
    motor_driver = MockMotorDriver()
    mc = MotorControl(config=cfg, driver=motor_driver)
    sensor = MockUltrasonicSensor(readings=readings, simulate_timeout=simulate_timeout)
    sm = SensorManager(config=cfg, driver=SensorDrivers(config=cfg, ultrasonic=sensor))
    return RoverController(config=cfg, motor_control=mc, sensor_manager=sm), motor_driver


def test_speed_clamping_and_directions() -> None:
    rover, driver = _make_rover(max_speed=0.7)

    vel = rover.move("forward", 1.5)
    assert vel == (0.7, 0.0)
    assert driver.is_moving is True

    vel_left = rover.move("left", 1.0)
    assert vel_left == (0.0, 0.5)

    vel_stop = rover.move("stop", 0.5)
    assert vel_stop == (0.0, 0.0)
    assert driver.is_moving is False


def test_failsafe_stop_on_context_manager_exception() -> None:
    rover, driver = _make_rover()

    with pytest.raises(RuntimeError, match="boom"):
        with rover:
            rover.move("forward", 0.5)
            assert driver.is_moving is True
            raise RuntimeError("boom")

    assert driver.is_moving is False
    assert driver.stop_count >= 1


def test_failsafe_stop_on_disconnect() -> None:
    rover, driver = _make_rover()
    rover.move("forward", 0.5)
    assert driver.is_moving is True

    rover.on_disconnect()
    assert rover.connected is False
    assert driver.is_moving is False
    assert driver.stop_count >= 1


def test_emergency_stop_blocks_movement_until_reset() -> None:
    rover, driver = _make_rover()
    rover.move("forward", 0.5)
    rover.emergency_stop()

    assert rover.emergency_stopped is True
    assert driver.is_moving is False

    with pytest.raises(EmergencyStopActiveError):
        rover.move("forward", 0.3)

    rover.reset_emergency_stop()
    assert rover.emergency_stopped is False
    rover.move("forward", 0.3)
    assert driver.is_moving is True


def test_synthetic_obstacle_avoidance_and_sensor_timeout_failsafe() -> None:
    # Clear path (80 cm) -> moves forward; obstacle (15 cm <= 25 cm) -> stops
    rover, driver = _make_rover(readings=[80.0, 15.0], stop_dist=25.0)
    nav = Navigation(controller=rover)
    assert nav.goto((2.0, 3.0)) == (2.0, 3.0)

    tick1 = nav.step(cruise_speed=0.5)
    assert tick1["action"] == "move_forward"
    assert driver.is_moving is True

    tick2 = nav.step(cruise_speed=0.5)
    assert tick2["action"] == "avoid_obstacle"
    assert driver.is_moving is False

    # Sensor timeout must trigger fail-safe motor stop
    fault_rover, fault_driver = _make_rover(simulate_timeout=True)
    fault_rover.move("forward", 0.4)
    assert fault_driver.is_moving is True

    tick_fault = fault_rover.step_autonomous()
    assert tick_fault["action"] == "stop_sensor_fault"
    assert fault_driver.is_moving is False
