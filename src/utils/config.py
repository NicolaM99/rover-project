"""YAML configuration loading and schema/bounds validation."""

from __future__ import annotations

import logging
import math
import os
from pathlib import Path
from typing import Any, Dict

import yaml

VALID_LOG_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}

DEFAULT_SAFETY_CONFIG: Dict[str, float] = {
    "max_speed": 1.0,
    "max_angular_speed": 1.0,
    "obstacle_stop_distance_cm": 25.0,
    "sensor_timeout_s": 0.5,
    "min_sensor_distance_cm": 2.0,
    "max_sensor_distance_cm": 400.0,
}


class ConfigValidationError(ValueError):
    """Raised when rover configuration fails schema or bounds validation."""


def _require_positive_finite(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ConfigValidationError(f"'{name}' must be a number, got {type(value).__name__}")
    val = float(value)
    if not math.isfinite(val) or val <= 0.0:
        raise ConfigValidationError(f"'{name}' must be finite and > 0, got {value}")
    return val


def validate_config(raw: Any) -> Dict[str, Any]:
    """Validate rover configuration dictionary and apply safe defaults for safety limits."""
    if not isinstance(raw, dict):
        raise ConfigValidationError("Configuration must be a YAML mapping (dict).")

    validated: Dict[str, Any] = dict(raw)

    # Logging section (optional)
    if "logging" in validated:
        log_cfg = validated["logging"]
        if not isinstance(log_cfg, dict):
            raise ConfigValidationError("'logging' must be a mapping.")
        level = str(log_cfg.get("level", "INFO")).upper()
        if level not in VALID_LOG_LEVELS:
            raise ConfigValidationError(
                f"Invalid logging.level '{level}'. Expected one of {sorted(VALID_LOG_LEVELS)}."
            )

    # Hardware section (optional)
    if "hardware" in validated:
        hw_cfg = validated["hardware"]
        if not isinstance(hw_cfg, dict):
            raise ConfigValidationError("'hardware' must be a mapping.")
        for count_key in ("motors", "ultrasonic_sensors"):
            if count_key in hw_cfg:
                val = hw_cfg[count_key]
                if isinstance(val, bool) or not isinstance(val, int) or val < 0:
                    raise ConfigValidationError(
                        f"'hardware.{count_key}' must be a non-negative integer, got {val!r}"
                    )
        if "camera" in hw_cfg and not isinstance(hw_cfg["camera"], bool):
            raise ConfigValidationError("'hardware.camera' must be a boolean.")

    # WiFi section (optional; allow environment variable override for secrets)
    if "wifi" in validated:
        wifi_cfg = validated["wifi"]
        if not isinstance(wifi_cfg, dict):
            raise ConfigValidationError("'wifi' must be a mapping.")
        wifi_copy = dict(wifi_cfg)
        insecure_defaults = {"password123", "securepass", "admin", "changeme", "password"}
        env_pw = os.environ.get("ROVER_WIFI_PASSWORD")
        if env_pw is not None:
            wifi_copy["password"] = env_pw
        pw_val = wifi_copy.get("password")
        if isinstance(pw_val, str) and pw_val.strip().lower() in insecure_defaults:
            raise ConfigValidationError(
                "Insecure default Wi-Fi password is not permitted; set ROVER_WIFI_PASSWORD."
            )
        validated["wifi"] = wifi_copy

    # Safety limits (merged with safe defaults and strictly bounds-checked)
    raw_safety = validated.get("safety", {})
    if not isinstance(raw_safety, dict):
        raise ConfigValidationError("'safety' must be a mapping.")
    safety = dict(DEFAULT_SAFETY_CONFIG)
    safety.update(raw_safety)

    max_speed = _require_positive_finite(safety["max_speed"], "safety.max_speed")
    if max_speed > 1.0:
        raise ConfigValidationError(
            f"'safety.max_speed' must be in (0, 1.0], got {max_speed}"
        )
    max_angular = _require_positive_finite(
        safety["max_angular_speed"], "safety.max_angular_speed"
    )
    if max_angular > 1.0:
        raise ConfigValidationError(
            f"'safety.max_angular_speed' must be in (0, 1.0], got {max_angular}"
        )

    stop_dist = _require_positive_finite(
        safety["obstacle_stop_distance_cm"], "safety.obstacle_stop_distance_cm"
    )
    timeout_s = _require_positive_finite(
        safety["sensor_timeout_s"], "safety.sensor_timeout_s"
    )
    min_dist = _require_positive_finite(
        safety["min_sensor_distance_cm"], "safety.min_sensor_distance_cm"
    )
    max_dist = _require_positive_finite(
        safety["max_sensor_distance_cm"], "safety.max_sensor_distance_cm"
    )
    if min_dist >= max_dist:
        raise ConfigValidationError(
            "'safety.min_sensor_distance_cm' must be < 'safety.max_sensor_distance_cm'."
        )

    validated["safety"] = {
        "max_speed": max_speed,
        "max_angular_speed": max_angular,
        "obstacle_stop_distance_cm": stop_dist,
        "sensor_timeout_s": timeout_s,
        "min_sensor_distance_cm": min_dist,
        "max_sensor_distance_cm": max_dist,
    }
    return validated


def load_config(path: str | Path) -> Dict[str, Any]:
    """Load and validate a YAML configuration file."""
    cfg_path = Path(path)
    if not cfg_path.is_file():
        raise FileNotFoundError(f"Configuration file not found: {cfg_path}")
    with cfg_path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    return validate_config(data)


class Config:
    """Gestione configurazione YAML con validazione."""

    def __init__(self, path: str) -> None:
        self.logger = logging.getLogger("Config")
        self.path = path
        self.data = self.load()

    def load(self) -> Dict[str, Any]:
        self.logger.info("Caricamento configurazione da %s", self.path)
        return load_config(self.path)
