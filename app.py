"""
Greenhouse AI - Cloud API for Render.com

Uses the decision tree thresholds we trained from greenhouse_data_edited.csv
(100% test accuracy). No tflite, no heavy dependencies - just a few if/else.

Deploy on Render.com - free, permanent URL.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)

def predict_case(temperature, humidity, moisture, smoke):
    """
    Decision tree learned from your CSV (sklearn, 100% accuracy).
    These exact thresholds came from train_tree.py.
    """
    if smoke > 2773:
        return "SMOKE_DANGER"
    if temperature <= 17.5:
        return "COLD"
    if temperature > 30.5:
        return "HOT"
    if moisture <= 1759:
        return "DRY_SOIL"
    return "NORMAL"

@app.route("/")
def home():
    return """
    <h2>Greenhouse AI Cloud API</h2>
    <p>Status: Running ✓</p>
    <p>POST to <code>/predict</code> with JSON:
       {"temperature": 25, "humidity": 60, "moisture": 2000, "smoke": 500}</p>
    """

@app.route("/predict", methods=["POST", "GET"])
def predict():
    # Accept both POST (JSON) and GET (query params) so ESP32 can use either
    if request.method == "POST":
        data = request.json or {}
    else:
        data = request.args

    try:
        temperature = float(data.get("temperature", 0))
        humidity    = float(data.get("humidity", 0))
        moisture    = float(data.get("moisture", 0))
        smoke       = float(data.get("smoke", 0))
    except (TypeError, ValueError):
        return jsonify({"error": "invalid input"}), 400

    prediction = predict_case(temperature, humidity, moisture, smoke)

    return jsonify({
        "prediction": prediction,
        "inputs": {
            "temperature": temperature,
            "humidity": humidity,
            "moisture": moisture,
            "smoke": smoke
        }
    })

if __name__ == "__main__":
    # Render sets PORT env var; locally defaults to 5000
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
