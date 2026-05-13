import os
import pickle
from pathlib import Path

import numpy as np
import pandas as pd
from flask import Flask, render_template, request, send_file

_BASE = Path(__file__).resolve().parent
_MODEL_PATH = _BASE / "model.pkl"
_PREDICTIONS_PATH = _BASE / "predictions.csv"

app = Flask(__name__)

with open(_MODEL_PATH, "rb") as f:
    _model = pickle.load(f)


@app.route("/")
def index():
    return render_template("home.html")


@app.route("/predict", methods=["POST", "GET"])
def predict():
    if request.method != "POST":
        return render_template("home.html")

    uploaded_file = request.files.get("file")
    if not uploaded_file or not uploaded_file.filename:
        return render_template(
            "home.html", error_message="Please choose a CSV file to upload."
        )

    try:
        data = pd.read_csv(uploaded_file, encoding="ISO-8859-1")
    except Exception:
        return render_template(
            "home.html",
            error_message="Invalid file format. Please upload a valid CSV file.",
        )

    if data.shape[1] < 3:
        return render_template(
            "home.html",
            error_message="CSV needs at least three feature columns after the first column (e.g. Area, Oxygen, Temperature, Humidity, label).",
        )

    X = data.iloc[:, 1:-1].apply(pd.to_numeric, errors="coerce").fillna(0)
    X = np.asarray(X, dtype=float)
    X = np.rint(X).astype(int)

    predictions = _model.predict_proba(X)
    data = data.copy()
    data["Prediction"] = predictions[:, 1]
    data.to_csv(_PREDICTIONS_PATH, index=False)

    return send_file(_PREDICTIONS_PATH, as_attachment=True, download_name="predictions.csv")


if __name__ == "__main__":
    host = os.environ.get("FLASK_HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", os.environ.get("FLASK_PORT", "5051")))
    app.run(debug=True, host=host, port=port, use_reloader=False)
