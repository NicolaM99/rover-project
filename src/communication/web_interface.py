"""Flask REST control interface with input validation and fail-safe endpoints."""

from __future__ import annotations

import logging
from typing import Optional

from flask import Flask, jsonify, request

from core.rover_controller import EmergencyStopActiveError, RoverController

logger = logging.getLogger("WebInterface")


def create_app(controller: Optional[RoverController] = None) -> Flask:
    """Create a Flask app bound to a RoverController (injectable for headless testing)."""
    flask_app = Flask(__name__)
    rover = controller if controller is not None else RoverController()
    flask_app.config["ROVER_CONTROLLER"] = rover

    @flask_app.route("/", methods=["GET"])
    def index():
        logger.info("Accesso alla home page.")
        return "Rover Web Interface"

    @flask_app.route("/api/health", methods=["GET"])
    def health():
        return jsonify(
            {
                "status": "ok",
                "emergency_stopped": rover.emergency_stopped,
                "is_moving": rover.is_moving,
            }
        )

    @flask_app.route("/api/status", methods=["GET"])
    def status():
        telemetry = rover.sensor_manager.read_all()
        state = rover.get_status()
        state["telemetry"] = telemetry
        return jsonify(state)

    @flask_app.route("/api/control", methods=["POST"])
    def control():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "JSON object payload required"}), 400

        direction = payload.get("direction")
        speed = payload.get("speed", 0.5)
        if not isinstance(direction, str) or not direction.strip():
            return jsonify({"error": "Valid string 'direction' is required"}), 400

        try:
            velocity = rover.move(direction, speed)
        except EmergencyStopActiveError as exc:
            return jsonify({"error": str(exc)}), 409
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        except Exception as exc:
            rover.stop()
            logger.exception("Unexpected error during /api/control; fail-safe stop executed.")
            return jsonify({"error": f"Control failed (fail-safe stop engaged): {exc}"}), 500

        return jsonify(
            {
                "status": "ok",
                "direction": direction.strip().lower(),
                "velocity": list(velocity),
                "is_moving": rover.is_moving,
            }
        )

    @flask_app.route("/api/stop", methods=["POST"])
    def stop():
        rover.stop()
        return jsonify({"status": "stopped", "is_moving": rover.is_moving})

    @flask_app.route("/api/emergency-stop", methods=["POST"])
    def emergency_stop():
        rover.emergency_stop()
        return jsonify(
            {
                "status": "emergency_stopped",
                "emergency_stopped": rover.emergency_stopped,
                "is_moving": rover.is_moving,
            }
        )

    return flask_app


app = create_app()
