"""Core rover controller with fail-safe motor stop, clamping, and obstacle avoidance."""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional, Tuple

from core.sensor_manager import SensorManager
from hardware.motor_control import VALID_DIRECTIONS, MotorControl, clamp
from utils.config import validate_config


class EmergencyStopActiveError(RuntimeError):
    """Raised when a motion command is issued while emergency stop is engaged."""


class RoverController:
    """Controller principale del rover con fail-safe e isolamento hardware."""

    def __init__(
        self,
        config: Optional[Dict[str, Any]] = None,
        motor_control: Optional[MotorControl] = None,
        sensor_manager: Optional[SensorManager] = None,
    ) -> None:
        self.config = validate_config(config if config is not None else {})
        safety = self.config["safety"]
        self.max_speed: float = float(safety["max_speed"])
        self.max_angular_speed: float = float(safety["max_angular_speed"])
        self.obstacle_stop_distance_cm: float = float(safety["obstacle_stop_distance_cm"])

        self.motor_control = (
            motor_control if motor_control is not None else MotorControl(self.config)
        )
        self.sensor_manager = (
            sensor_manager if sensor_manager is not None else SensorManager(self.config)
        )
        self.logger = logging.getLogger("RoverController")
        self.emergency_stopped: bool = False
        self.connected: bool = True
        self.logger.info("RoverController inizializzato.")

    @property
    def is_moving(self) -> bool:
        return self.motor_control.is_moving

    def move(self, direction: str, speed: float) -> Tuple[float, float]:
        """Muove il rover nella direzione specificata con clamping di velocità."""
        if self.emergency_stopped:
            raise EmergencyStopActiveError(
                "Emergency stop is active; reset before issuing move commands."
            )

        norm_dir = direction.strip().lower()
        if norm_dir not in VALID_DIRECTIONS:
            raise ValueError(
                f"Invalid direction '{direction}'. Expected one of {sorted(VALID_DIRECTIONS)}."
            )

        if norm_dir == "stop":
            self.stop()
            return (0.0, 0.0)

        clamped_speed = clamp(speed, 0.0, self.max_speed)
        if clamped_speed == 0.0:
            self.stop()
            return (0.0, 0.0)

        linear = 0.0
        angular = 0.0
        if norm_dir == "forward":
            linear = clamped_speed
        elif norm_dir == "backward":
            linear = -clamped_speed
        elif norm_dir == "left":
            angular = clamp(clamped_speed, 0.0, self.max_angular_speed)
        elif norm_dir == "right":
            angular = -clamp(clamped_speed, 0.0, self.max_angular_speed)

        self.logger.info("Movimento: %s, velocità clamped: %.3f", norm_dir, clamped_speed)
        return self.motor_control.set_velocity(linear, angular)

    def set_velocity(self, linear: float, angular: float = 0.0) -> Tuple[float, float]:
        """Set clamped linear and angular velocities directly."""
        if self.emergency_stopped:
            raise EmergencyStopActiveError(
                "Emergency stop is active; reset before issuing velocity commands."
            )
        return self.motor_control.set_velocity(linear, angular)

    def stop(self) -> None:
        """Ferma immediatamente il rover."""
        self.motor_control.stop()
        self.logger.info("Rover fermato.")

    def emergency_stop(self) -> None:
        """Attiva l'arresto di emergenza e blocca ulteriori comandi finché non resettato."""
        self.emergency_stopped = True
        self.motor_control.stop()
        self.logger.warning("EMERGENCY STOP attivato.")

    def reset_emergency_stop(self) -> None:
        """Resetta lo stato di arresto di emergenza (i motori restano fermi)."""
        self.emergency_stopped = False
        self.logger.info("Emergency stop resettato.")

    def on_disconnect(self) -> None:
        """Fail-safe handler invoked when client/WiFi connection drops."""
        self.connected = False
        self.stop()
        self.logger.warning("Connessione persa: arresto fail-safe eseguito.")

    def step_autonomous(self, cruise_speed: float = 0.5) -> Dict[str, Any]:
        """Execute one autonomous obstacle-avoidance control tick.

        If sensors fail/time out or detect an obstacle within
        ``obstacle_stop_distance_cm``, immediately stops the motors (fail-safe).
        """
        if self.emergency_stopped:
            self.stop()
            return {"action": "emergency_stopped", "telemetry": self.sensor_manager.last_reading}

        telemetry = self.sensor_manager.read_all()
        if not telemetry["ok"] or telemetry["ultrasonic_cm"] is None:
            self.stop()
            return {"action": "stop_sensor_fault", "telemetry": telemetry}

        distance_cm = float(telemetry["ultrasonic_cm"])
        if distance_cm <= self.obstacle_stop_distance_cm:
            self.stop()
            return {"action": "avoid_obstacle", "telemetry": telemetry}

        velocity = self.move("forward", cruise_speed)
        return {"action": "move_forward", "velocity": velocity, "telemetry": telemetry}

    def get_status(self) -> Dict[str, Any]:
        """Return current rover operational status and latest sensor telemetry."""
        return {
            "connected": self.connected,
            "emergency_stopped": self.emergency_stopped,
            "is_moving": self.is_moving,
            "last_velocity": list(self.motor_control.last_velocity),
            "telemetry": dict(self.sensor_manager.last_reading),
        }

    def shutdown(self) -> None:
        """Graceful shutdown: always stop motors."""
        self.stop()
        self.motor_control.close()
        self.logger.info("RoverController arrestato in modo sicuro.")

    def __enter__(self) -> "RoverController":
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.shutdown()
