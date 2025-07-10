#!/bin/bash
# Script di deploy rover
set -e
source venv/bin/activate
python src/core/rover_controller.py 