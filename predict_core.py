"""Shared ML prediction logic for the API and combined app."""
from __future__ import annotations

import pickle
from pathlib import Path
from typing import Any, Dict, Tuple

import numpy as np

_BASE = Path(__file__).resolve().parent
_MODEL_PATH = _BASE / "model.pkl"

with open(_MODEL_PATH, "rb") as f:
    _model = pickle.load(f)


def recommendations(proba: float, oxygen: int, temp: int, humidity: int) -> list:
    tips = []
    if proba > 0.5:
        tips.append(
            "Contact your regional forest department or emergency line if smoke or fire is visible."
        )
        if temp >= 40:
            tips.append(
                "High heat raises ignition risk—limit open flames and machinery sparks in wooded areas."
            )
        if humidity < 30:
            tips.append(
                "Low humidity dries fuels quickly; postpone controlled burns until conditions improve."
            )
        if oxygen > 22:
            tips.append(
                "Elevated oxygen supports combustion—enforce strict ignition controls nearby."
            )
        if not tips:
            tips.append("Increase patrols and monitoring until the risk window passes.")
    else:
        tips.append(
            "Conditions look favorable—still avoid unattended campfires and discarded cigarettes."
        )
        if humidity > 60:
            tips.append("Moist air helps suppress fire spread; continue periodic sensor checks.")
        if temp < 20:
            tips.append(
                "Cooler temperatures reduce fire likelihood; maintain normal safety routines."
            )
        if not tips or len(tips) < 2:
            tips.append("Log this reading if you maintain a seasonal fire-watch diary.")
    return tips[:5]


def predict_from_body(body: Any) -> Tuple[Dict[str, Any], int]:
    """
    Run the model from a parsed JSON dict.
    Returns (payload_dict, http_status).
    """
    if not isinstance(body, dict):
        return {"ok": False, "error": "JSON body must be an object."}, 400

    try:
        oxygen = int(body["oxygen"])
        temperature = int(body["temperature"])
        humidity = int(body["humidity"])
    except (KeyError, TypeError, ValueError):
        return {
            "ok": False,
            "error": "Provide integer fields: oxygen, temperature, humidity.",
        }, 400

    for name, val, lo, hi in (
        ("oxygen", oxygen, 0, 150),
        ("temperature", temperature, -30, 70),
        ("humidity", humidity, 0, 100),
    ):
        if val < lo or val > hi:
            return {
                "ok": False,
                "error": f"{name} must be between {lo} and {hi}.",
            }, 400

    final = [np.array([oxygen, temperature, humidity])]
    prediction = _model.predict_proba(final)
    proba = float(prediction[0][1])
    high = proba > 0.5

    if high:
        headline = "Elevated fire risk"
        sub = "Model indicates a meaningful probability of fire under these conditions."
        risk_level = "high"
        accent = "danger"
    else:
        headline = "Conditions look safer"
        sub = "Estimated probability of fire remains below the alert threshold."
        risk_level = "low"
        accent = "safe"

    return (
        {
            "ok": True,
            "probability": round(proba, 4),
            "probability_display": f"{proba * 100:.1f}%",
            "risk_level": risk_level,
            "accent": accent,
            "headline": headline,
            "subhead": sub,
            "inputs": {
                "oxygen": oxygen,
                "temperature": temperature,
                "humidity": humidity,
            },
            "recommendations": recommendations(proba, oxygen, temperature, humidity),
        },
        200,
    )
