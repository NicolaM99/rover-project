from flask import Flask, render_template
import logging

app = Flask(__name__)
logger = logging.getLogger("WebApp")

@app.route("/")
def index():
    logger.info("Accesso alla dashboard web.")
    return render_template("index.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True) 