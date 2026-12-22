"""Motor control layer with hardware abstraction, clamping, and fail-safe stop."""

from __future__ import annotations

import logging
import math
from typing import Any, Dict, Optional, Tuple

from hardware.interfaces import MockMotorDriver, MotorDriverProtocol

VALID_DIRECTIONS = {"forward", "backward", "left", "right", "stop"}


def clamp(value: float, low: float, high: float) -> float:
    """Clamp a finite numeric value to [low, high]."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"Expected numeric value, got {type(value).__name__}")
    val = float(value)
    if not math.isfinite(val):
        raise ValueError(f"Value must be finite, got {value!r}")
    return max(low, min(high, val))


class MotorControl:
    """Controllo dei motori stepper con isolamento hardware e limiti di sicurezza."""

    def __init__(
        self,
        config: Optional[Dict[str, Any]] = None,
        driver: Optional[MotorDriverProtocol] = None,
    ) -> None:
        self.config = config or {}
        safety = self.config.get("safety", {})
        self.max_speed = float(safety.get("max_speed", 1.0))
        self.max_angular_speed = float(safety.get("max_angular_speed", 1.0))
        self.driver: MotorDriverProtocol = driver if driver is not None else MockMotorDriver()
        self.logger = logging.getLogger("MotorControl")
        self.last_velocity: Tuple[float, float] = (0.0, 0.0)
        self.logger.info("MotorControl inizializzato.")

    @property
    def is_moving(self) -> bool:
        return self.driver.is_moving

    def set_velocity(self, linear: float, angular: float = 0.0) -> Tuple[float, float]:
        """Set clamped linear and angular velocities with fail-safe stop on driver error."""
        clamped_linear = clamp(linear, -self.max_speed, self.max_speed)
        clamped_angular = clamp(angular, -self.max_angular_speed, self.max_angular_speed)
        try:
            self.driver.set_velocity(clamped_linear, clamped_angular)
            self.last_velocity = (clamped_linear, clamped_angular)
            return self.last_velocity
        except Exception:
            self.logger.exception(
                "Errore driver motori durante set_velocity; avvio fail-safe stop."
            )
            self.stop()
            raise

    def move(self, direction: str, steps: int) -> None:
        """Muove i motori nella direzione specificata per un certo numero di passi."""
        norm_dir = direction.strip().lower()
        if norm_dir not in VALID_DIRECTIONS:
            raise ValueError(
                f"Invalid direction '{direction}'. Expected one of {sorted(VALID_DIRECTIONS)}."
            )
        if isinstance(steps, bool) or not isinstance(steps, int) or steps < 0:
            raise ValueError(f"'steps' must be a non-negative integer, got {steps!r}")

        if norm_dir == "stop" or steps == 0:
            self.stop()
            return

        self.logger.info("Movimento motori: %s, passi: %d", norm_dir, steps)
        try:
            self.driver.move(norm_dir, steps)
        except Exception:
            self.logger.exception("Errore driver motori durante move; avvio fail-safe stop.")
            self.stop()
            raise

    def stop(self) -> None:
        """Arresta immediatamente i motori (fail-safe)."""
        self.last_velocity = (0.0, 0.0)
        self.driver.stop()
        self.logger.info("Motori fermati.")

    def close(self) -> None:
        """Gracefully stop and release motor control."""
        self.stop()
