from flask import Flask
import logging

app = Flask(__name__)
logger = logging.getLogger("WebInterface")

@app.route("/")
def index():
    logger.info("Accesso alla home page.")
    return "Rover Web Interface"

# TODO: aggiungere altre route e websocket 