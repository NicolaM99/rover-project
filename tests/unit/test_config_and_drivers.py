"""Unit tests for config validation, hardware mock drivers, clamping, and timeouts."""

from __future__ import annotations

import math
from pathlib import Path

import pytest

from ai.computer_vision import ComputerVision
from core.sensor_manager import SensorManager
from hardware.camera_handler import CameraHandler
from hardware.interfaces import MockCamera, MockMotorDriver, MockUltrasonicSensor
from hardware.motor_control import MotorControl
from hardware.sensor_drivers import SensorDrivers, SensorReadingError, SensorTimeoutError
from utils.config import Config, ConfigValidationError, load_config, validate_config

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_existing_yaml_configs_validate_cleanly() -> None:
    dev_cfg = load_config(REPO_ROOT / "config" / "development.yaml")
    prod_cfg = load_config(REPO_ROOT / "config" / "production.yaml")

    assert dev_cfg["logging"]["level"] == "DEBUG"
    assert prod_cfg["logging"]["level"] == "INFO"
    assert 0 < dev_cfg["safety"]["max_speed"] <= 1.0
    assert prod_cfg["safety"]["sensor_timeout_s"] > 0


def test_config_class_and_env_wifi_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ROVER_WIFI_PASSWORD", "env-secret-override")
    cfg = Config(str(REPO_ROOT / "config" / "development.yaml"))
    assert cfg.data["wifi"]["password"] == "env-secret-override"


def test_config_validation_rejects_invalid_values() -> None:
    with pytest.raises(ConfigValidationError):
        validate_config("not-a-dict")
    with pytest.raises(ConfigValidationError):
        validate_config({"logging": {"level": "VERBOSE"}})
    with pytest.raises(ConfigValidationError):
        validate_config({"safety": {"max_speed": 1.5}})
    with pytest.raises(ConfigValidationError):
        validate_config({"safety": {"max_speed": -0.2}})
    with pytest.raises(ConfigValidationError):
        validate_config({"safety": {"sensor_timeout_s": 0}})
    with pytest.raises(ConfigValidationError):
        validate_config(
            {"safety": {"min_sensor_distance_cm": 50.0, "max_sensor_distance_cm": 10.0}}
        )
    with pytest.raises(ConfigValidationError):
        validate_config({"hardware": {"motors": -1}})


def test_config_missing_file_raises() -> None:
    with pytest.raises(FileNotFoundError):
        load_config(REPO_ROOT / "config" / "does_not_exist.yaml")


def test_motor_control_clamping_and_validation() -> None:
    driver = MockMotorDriver()
    mc = MotorControl(
        config={"safety": {"max_speed": 0.6, "max_angular_speed": 0.4}},
        driver=driver,
    )

    linear, angular = mc.set_velocity(2.5, -1.2)
    assert (linear, angular) == (0.6, -0.4)
    assert driver.linear_speed == 0.6
    assert driver.angular_speed == -0.4
    assert mc.is_moving is True

    with pytest.raises(ValueError):
        mc.set_velocity(math.nan, 0.0)
    with pytest.raises(ValueError):
        mc.set_velocity(math.inf, 0.0)
    with pytest.raises(ValueError):
        mc.move("sideways", 10)
    with pytest.raises(ValueError):
        mc.move("forward", -5)


def test_motor_control_failsafe_stop_on_driver_exception() -> None:
    driver = MockMotorDriver(fail_on_move=True)
    mc = MotorControl(driver=driver)

    with pytest.raises(RuntimeError, match="Simulated motor hardware fault"):
        mc.set_velocity(0.5, 0.0)

    assert driver.stop_count == 1
    assert driver.is_moving is False
    assert mc.last_velocity == (0.0, 0.0)


def test_sensor_timeout_and_out_of_range_handling() -> None:
    timeout_driver = SensorDrivers(ultrasonic=MockUltrasonicSensor(simulate_timeout=True))
    with pytest.raises(SensorTimeoutError):
        timeout_driver.read_ultrasonic(timeout_s=0.1)

    bad_range_driver = SensorDrivers(ultrasonic=MockUltrasonicSensor(readings=[999.0]))
    with pytest.raises(SensorReadingError):
        bad_range_driver.read_ultrasonic()

    nan_driver = SensorDrivers(ultrasonic=MockUltrasonicSensor(readings=[math.nan]))
    with pytest.raises(SensorReadingError):
        nan_driver.read_ultrasonic()

    # SensorManager captures faults cleanly without crashing callers
    manager = SensorManager(driver=timeout_driver)
    telemetry = manager.read_all()
    assert telemetry["ok"] is False
    assert telemetry["ultrasonic_cm"] is None
    assert "timeout" in str(telemetry["error"]).lower()


def test_headless_camera_and_computer_vision_without_hardware() -> None:
    mock_cam = MockCamera(width=32, height=24)
    handler = CameraHandler(camera=mock_cam)
    frame = handler.capture()
    assert frame == {"width": 32, "height": 24, "frame_id": 1}

    cv_mod = ComputerVision(camera=mock_cam)
    frame2 = cv_mod.get_frame()
    assert frame2["frame_id"] == 2
    cv_mod.close()
    assert mock_cam.closed is True


def test_insecure_default_wifi_password_rejected(tmp_path):
    bad_cfg = tmp_path / "bad_prod.yaml"
    bad_cfg.write_text(
        'wifi:\n  ssid: "rover-prod"\n  password: "securepass"\n'
        'logging:\n  level: "INFO"\n'
        'hardware:\n  motors: 2\n  ultrasonic_sensors: 2\n  camera: true\n',
        encoding="utf-8",
    )
    with pytest.raises(ConfigValidationError, match="Insecure default Wi-Fi password"):
        load_config(str(bad_cfg))
