"""Headless integration tests for the Flask REST control interface."""

from __future__ import annotations

from communication.web_interface import create_app
from core.rover_controller import RoverController
from core.sensor_manager import SensorManager
from hardware.interfaces import MockMotorDriver, MockUltrasonicSensor
from hardware.motor_control import MotorControl
from hardware.sensor_drivers import SensorDrivers


def _make_client(max_speed: float = 0.75, distance_cm: float = 120.0):
    cfg = {"safety": {"max_speed": max_speed, "max_angular_speed": 0.6}}
    driver = MockMotorDriver()
    sensor = MockUltrasonicSensor(default_distance_cm=distance_cm)
    sensor_mgr = SensorManager(
        config=cfg,
        driver=SensorDrivers(config=cfg, ultrasonic=sensor),
    )
    rover = RoverController(
        config=cfg,
        motor_control=MotorControl(config=cfg, driver=driver),
        sensor_manager=sensor_mgr,
    )
    app = create_app(controller=rover)
    app.config["TESTING"] = True
    return app.test_client(), rover, driver


def test_health_index_and_status_endpoints() -> None:
    client, _, _ = _make_client(distance_cm=88.5)

    res_root = client.get("/")
    assert res_root.status_code == 200
    assert b"Rover Web Interface" in res_root.data

    res_health = client.get("/api/health")
    assert res_health.status_code == 200
    assert res_health.get_json() == {
        "status": "ok",
        "emergency_stopped": False,
        "is_moving": False,
    }

    res_status = client.get("/api/status")
    assert res_status.status_code == 200
    body = res_status.get_json()
    assert body["telemetry"]["ok"] is True
    assert body["telemetry"]["ultrasonic_cm"] == 88.5


def test_control_validation_clamping_stop_and_estop() -> None:
    client, _, driver = _make_client(max_speed=0.75)

    # Valid move with speed above max_speed is clamped safely
    res_move = client.post("/api/control", json={"direction": "forward", "speed": 2.0})
    assert res_move.status_code == 200
    assert res_move.get_json()["velocity"] == [0.75, 0.0]
    assert driver.is_moving is True

    # Invalid direction returns 400
    res_bad_dir = client.post("/api/control", json={"direction": "fly", "speed": 0.5})
    assert res_bad_dir.status_code == 400

    # Non-JSON payload returns 400
    res_bad_json = client.post("/api/control", data="not-json")
    assert res_bad_json.status_code == 400

    # Stop endpoint stops motors
    res_stop = client.post("/api/stop")
    assert res_stop.status_code == 200
    assert driver.is_moving is False

    # Emergency stop engages lockout (409 on subsequent control)
    res_estop = client.post("/api/emergency-stop")
    assert res_estop.status_code == 200
    assert res_estop.get_json()["emergency_stopped"] is True

    res_blocked = client.post("/api/control", json={"direction": "forward", "speed": 0.4})
    assert res_blocked.status_code == 409
