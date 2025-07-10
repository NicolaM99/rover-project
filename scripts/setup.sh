#!/bin/bash
# Script di setup ambiente rover
set -e
sudo apt-get update
sudo apt-get install -y python3-pip python3-venv git
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
sudo usermod -a -G gpio $USER
python scripts/init_db.py || true
sudo systemctl enable rover-service || true 