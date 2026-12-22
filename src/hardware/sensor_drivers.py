"""Sensor drivers with hardware abstraction, timeout handling, and bounds checks."""

from __future__ import annotations

import logging
import math
from typing import Any, Dict, Optional

from hardware.interfaces import MockUltrasonicSensor, UltrasonicSensorProtocol


class SensorTimeoutError(TimeoutError):
    """Raised when a sensor read exceeds its configured timeout."""


class SensorReadingError(RuntimeError):
    """Raised when a sensor returns an invalid or out-of-range reading."""


class SensorDrivers:
    """Driver per sensori (ultrasonici, ecc.) con gestione timeout e isolamento hardware."""

    def __init__(
        self,
        config: Optional[Dict[str, Any]] = None,
        ultrasonic: Optional[UltrasonicSensorProtocol] = None,
    ) -> None:
        self.config = config or {}
        safety = self.config.get("safety", {})
        self.timeout_s = float(safety.get("sensor_timeout_s", 0.5))
        self.min_distance_cm = float(safety.get("min_sensor_distance_cm", 2.0))
        self.max_distance_cm = float(safety.get("max_sensor_distance_cm", 400.0))
        self.ultrasonic: UltrasonicSensorProtocol = (
            ultrasonic if ultrasonic is not None else MockUltrasonicSensor()
        )
        self.logger = logging.getLogger("SensorDrivers")
        self.logger.info("SensorDrivers inizializzato.")

    def read_ultrasonic(self, timeout_s: Optional[float] = None) -> float:
        """Legge la distanza dal sensore ultrasonico con validazione e timeout."""
        effective_timeout = self.timeout_s if timeout_s is None else float(timeout_s)
        if not math.isfinite(effective_timeout) or effective_timeout <= 0:
            raise ValueError(f"timeout_s must be finite and > 0, got {effective_timeout!r}")

        self.logger.debug("Lettura sensore ultrasonico (timeout=%.3fs)...", effective_timeout)
        try:
            distance = float(self.ultrasonic.read_distance_cm(timeout_s=effective_timeout))
        except TimeoutError as exc:
            self.logger.error("Timeout sensore ultrasonico: %s", exc)
            raise SensorTimeoutError(str(exc)) from exc

        if not math.isfinite(distance):
            raise SensorReadingError(f"Non-finite ultrasonic reading: {distance!r}")
        if distance < self.min_distance_cm or distance > self.max_distance_cm:
            raise SensorReadingError(
                f"Ultrasonic reading {distance:.2f} cm out of valid range "
                f"[{self.min_distance_cm}, {self.max_distance_cm}] cm"
            )
        return distance
