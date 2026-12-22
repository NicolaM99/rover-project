"""Standalone entry point for the Rover web interface."""

from __future__ import annotations

import logging
import os

from communication.web_interface import create_app

logger = logging.getLogger("WebApp")
app = create_app()

if __name__ == "__main__":
    host = os.environ.get("ROVER_HOST", "127.0.0.1")
    port = int(os.environ.get("ROVER_PORT", "5000"))
    debug = os.environ.get("ROVER_DEBUG", "0") == "1"
    app.run(host=host, port=port, debug=debug)
