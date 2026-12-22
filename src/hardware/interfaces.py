"""Hardware abstraction protocols and headless mock drivers.

All hardware-facing components depend on these protocols so unit, integration,
and CI tests can run deterministically without Raspberry Pi GPIO, motors,
ultrasonic sensors, or camera devices.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Any, Iterable, List, Optional, Protocol, Tuple, runtime_checkable


@runtime_checkable
class MotorDriverProtocol(Protocol):
    """Abstract interface for a rover motor driver."""

    @property
    def is_moving(self) -> bool: ...

    def set_velocity(self, linear: float, angular: float) -> None: ...

    def move(self, direction: str, steps: int) -> None: ...

    def stop(self) -> None: ...


@runtime_checkable
class UltrasonicSensorProtocol(Protocol):
    """Abstract interface for an ultrasonic distance sensor."""

    def read_distance_cm(self, timeout_s: float = 0.5) -> float: ...


@runtime_checkable
class CameraProtocol(Protocol):
    """Abstract interface for a camera frame source."""

    def capture(self) -> Any: ...

    def close(self) -> None: ...


@dataclass
class MockMotorDriver:
    """Headless mock motor driver for deterministic testing without GPIO."""

    linear_speed: float = 0.0
    angular_speed: float = 0.0
    _is_moving: bool = False
    stop_count: int = 0
    command_history: List[Tuple[str, Any]] = field(default_factory=list)
    fail_on_move: bool = False

    @property
    def is_moving(self) -> bool:
        return self._is_moving

    def set_velocity(self, linear: float, angular: float) -> None:
        if self.fail_on_move:
            raise RuntimeError("Simulated motor hardware fault")
        self.linear_speed = float(linear)
        self.angular_speed = float(angular)
        self._is_moving = (self.linear_speed != 0.0) or (self.angular_speed != 0.0)
        self.command_history.append(("set_velocity", (self.linear_speed, self.angular_speed)))

    def move(self, direction: str, steps: int) -> None:
        if self.fail_on_move:
            raise RuntimeError("Simulated motor hardware fault")
        self._is_moving = steps > 0 and direction != "stop"
        self.command_history.append(("move", (direction, int(steps))))

    def stop(self) -> None:
        self.linear_speed = 0.0
        self.angular_speed = 0.0
        self._is_moving = False
        self.stop_count += 1
        self.command_history.append(("stop", None))


class MockUltrasonicSensor:
    """Headless mock ultrasonic sensor supporting scripted readings and faults."""

    def __init__(
        self,
        readings: Optional[Iterable[float]] = None,
        default_distance_cm: float = 100.0,
        simulate_timeout: bool = False,
        simulate_error: bool = False,
    ) -> None:
        self._readings: deque[float] = deque(readings or [])
        self.default_distance_cm = float(default_distance_cm)
        self.simulate_timeout = simulate_timeout
        self.simulate_error = simulate_error
        self.read_count = 0

    def read_distance_cm(self, timeout_s: float = 0.5) -> float:
        self.read_count += 1
        if timeout_s <= 0:
            raise ValueError("timeout_s must be positive")
        if self.simulate_timeout:
            raise TimeoutError(f"Simulated ultrasonic read timeout after {timeout_s}s")
        if self.simulate_error:
            raise RuntimeError("Simulated ultrasonic sensor hardware failure")
        if self._readings:
            return float(self._readings.popleft())
        return self.default_distance_cm


class MockCamera:
    """Headless mock camera returning synthetic frames without OpenCV or Pi Camera."""

    def __init__(
        self,
        width: int = 64,
        height: int = 48,
        fail_capture: bool = False,
    ) -> None:
        self.width = width
        self.height = height
        self.fail_capture = fail_capture
        self.capture_count = 0
        self.closed = False

    def capture(self) -> Any:
        if self.closed:
            raise RuntimeError("Cannot capture from closed camera")
        self.capture_count += 1
        if self.fail_capture:
            return None
        return {
            "width": self.width,
            "height": self.height,
            "frame_id": self.capture_count,
        }

    def close(self) -> None:
        self.closed = True
