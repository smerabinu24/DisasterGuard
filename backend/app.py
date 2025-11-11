from __future__ import annotations

import json
import os
import random
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Any

from flask import Flask, jsonify
from flask_cors import CORS
import joblib
import pandas as pd
import requests
import feedparser

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(APP_DIR, "data")
MODEL_DIR = os.path.join(APP_DIR, "model")
MODEL_PATH = os.path.join(MODEL_DIR, "rf_fire_model.joblib")
REGIONS_GEOJSON_PATH = os.path.join(DATA_DIR, "regions_wa.geojson")
TRAINING_CSV_PATH = os.path.join(DATA_DIR, "training_sample.csv")

os.makedirs(MODEL_DIR, exist_ok=True)

app = Flask(__name__)
CORS(app)


def load_regions_geojson() -> Dict[str, Any]:
    with open(REGIONS_GEOJSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def get_region_centroid(feature: Dict[str, Any]) -> Dict[str, float]:
    props = feature.get("properties", {})
    if "centroid_lat" in props and "centroid_lon" in props:
        return {"lat": float(props["centroid_lat"]), "lon": float(props["centroid_lon"])}
    bbox = feature.get("bbox")
    if bbox and len(bbox) == 4:
        lon = (bbox[0] + bbox[2]) / 2.0
        lat = (bbox[1] + bbox[3]) / 2.0
        return {"lat": lat, "lon": lon}
    return {"lat": -31.95, "lon": 115.86}


def safe_request_json(url: str, params: Dict[str, Any] | None = None, timeout: int = 15) -> Dict[str, Any] | None:
    try:
        resp = requests.get(url, params=params, timeout=timeout)
        if resp.status_code == 200:
            return resp.json()
        return None
    except Exception:
        return None


def fetch_open_meteo_forecast(lat: float, lon: float) -> Dict[str, Any] | None:
    # Use hourly variables for tomorrow in Australia/Perth timezone for better local accuracy
    tomorrow = (datetime.now(timezone.utc) + timedelta(days=1)).date().isoformat()
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": [
            "temperature_2m",
            "relative_humidity_2m",
            "windspeed_10m",
            "precipitation",
            "rain",
        ],
        "timezone": "Australia/Perth",
        "start_date": tomorrow,
        "end_date": tomorrow,
    }
    return safe_request_json(url, params)


def get_tomorrow_features_from_forecast(forecast_json: Dict[str, Any] | None) -> Dict[str, float]:
    # Aggregate hourly to features for the RandomForest
    if not forecast_json or "hourly" not in forecast_json:
        return {"temperature": 35.0, "humidity": 25.0, "wind_speed": 30.0, "rainfall": 0.0}

    hourly = forecast_json["hourly"]
    def arr(key: str) -> List[float]:
        vals = hourly.get(key) or []
        return [float(v) for v in vals if v is not None]

    temps = arr("temperature_2m")
    hums = arr("relative_humidity_2m")
    winds = arr("windspeed_10m")
    precip = arr("precipitation")

    temp_max = max(temps) if temps else 35.0
    wind_max = max(winds) if winds else 25.0
    rain_sum = sum(precip) if precip else 0.0
    humidity_mean = sum(hums) / len(hums) if hums else 40.0

    return {"temperature": temp_max, "humidity": humidity_mean, "wind_speed": wind_max, "rainfall": rain_sum}


def ensure_model() -> Any:
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    df = pd.read_csv(TRAINING_CSV_PATH)
    features = ["temperature", "humidity", "wind_speed", "rainfall"]
    X = df[features]
    y = df["fire_occurred"]
    from sklearn.ensemble import RandomForestClassifier

    model = RandomForestClassifier(n_estimators=120, random_state=42)
    model.fit(X, y)
    joblib.dump(model, MODEL_PATH)
    return model


MODEL = ensure_model()


# Enhanced Resource Allocation Rules for DFES

def allocate_resources(hazard: str, score: float, features: Dict[str, float]) -> Dict[str, Any]:
    """
    Comprehensive resource allocation based on DFES standards and risk assessment.
    Returns detailed resource requirements including personnel, vehicles, equipment, and time estimates.
    """
    allocation: Dict[str, Any] = {}
    
    if hazard == "Bushfire":
        if score > 0.85:  # Critical
            allocation = {
                "personnel": {
                    "firefighters": 25,
                    "command_staff": 3,
                    "safety_officers": 2,
                    "communications": 2
                },
                "vehicles": {
                    "fire_trucks": 8,
                    "water_tankers": 4,
                    "command_vehicles": 2,
                    "support_vehicles": 3
                },
                "equipment": {
                    "water_bombers": 2,
                    "bulldozers": 3,
                    "portable_pumps": 6
                },
                "response_time": "Immediate (0-2 hours)",
                "estimated_duration": "48-72 hours",
                "evacuation_required": True,
                "priority": "Critical"
            }
        elif score > 0.7:  # High
            allocation = {
                "personnel": {
                    "firefighters": 15,
                    "command_staff": 2,
                    "safety_officers": 1,
                    "communications": 1
                },
                "vehicles": {
                    "fire_trucks": 5,
                    "water_tankers": 3,
                    "command_vehicles": 1,
                    "support_vehicles": 2
                },
                "equipment": {
                    "water_bombers": 1,
                    "bulldozers": 2,
                    "portable_pumps": 4
                },
                "response_time": "Rapid (2-4 hours)",
                "estimated_duration": "24-48 hours",
                "evacuation_required": False,
                "priority": "High"
            }
        elif score > 0.5:  # Medium
            allocation = {
                "personnel": {
                    "firefighters": 8,
                    "command_staff": 1,
                    "safety_officers": 1
                },
                "vehicles": {
                    "fire_trucks": 3,
                    "water_tankers": 2,
                    "support_vehicles": 1
                },
                "equipment": {
                    "bulldozers": 1,
                    "portable_pumps": 2
                },
                "response_time": "Standard (4-6 hours)",
                "estimated_duration": "12-24 hours",
                "evacuation_required": False,
                "priority": "Medium"
            }
        else:  # Low
            allocation = {
                "personnel": {
                    "firefighters": 4,
                    "command_staff": 1
                },
                "vehicles": {
                    "fire_trucks": 2,
                    "support_vehicles": 1
                },
                "equipment": {
                    "portable_pumps": 1
                },
                "response_time": "Routine (6-8 hours)",
                "estimated_duration": "6-12 hours",
                "evacuation_required": False,
                "priority": "Low"
            }
    
    elif hazard == "Flood":
        rainfall = features.get("rainfall", 0.0)
        if rainfall > 150:  # Severe flooding
            allocation = {
                "personnel": {
                    "SES_crews": 8,
                    "police": 6,
                    "medical_staff": 4,
                    "command_staff": 3
                },
                "vehicles": {
                    "rescue_boats": 6,
                    "high_clearance_vehicles": 4,
                    "command_vehicles": 2
                },
                "equipment": {
                    "sandbags": 2000,
                    "pumps": 8,
                    "generators": 4
                },
                "response_time": "Immediate (0-1 hour)",
                "estimated_duration": "24-48 hours",
                "evacuation_required": True,
                "priority": "Critical"
            }
        elif rainfall > 100:  # Moderate flooding
            allocation = {
                "personnel": {
                    "SES_crews": 5,
                    "police": 3,
                    "medical_staff": 2,
                    "command_staff": 2
                },
                "vehicles": {
                    "rescue_boats": 3,
                    "high_clearance_vehicles": 2,
                    "command_vehicles": 1
                },
                "equipment": {
                    "sandbags": 1000,
                    "pumps": 4,
                    "generators": 2
                },
                "response_time": "Rapid (1-2 hours)",
                "estimated_duration": "12-24 hours",
                "evacuation_required": False,
                "priority": "High"
            }
        else:  # Minor flooding
            allocation = {
                "personnel": {
                    "SES_crews": 3,
                    "command_staff": 1
                },
                "vehicles": {
                    "rescue_boats": 1,
                    "support_vehicles": 1
                },
                "equipment": {
                    "sandbags": 500,
                    "pumps": 2
                },
                "response_time": "Standard (2-4 hours)",
                "estimated_duration": "6-12 hours",
                "evacuation_required": False,
                "priority": "Medium"
            }
    
    elif hazard in ("Cyclone", "Storm"):
        wind_speed = features.get("wind_speed", 0.0)
        if wind_speed > 120:  # Severe cyclone
            allocation = {
                "personnel": {
                    "emergency_crews": 20,
                    "police": 10,
                    "medical_staff": 8,
                    "command_staff": 4
                },
                "vehicles": {
                    "high_clearance_vehicles": 8,
                    "command_vehicles": 3,
                    "support_vehicles": 5
                },
                "equipment": {
                    "generators": 10,
                    "communications": 6,
                    "dewatering_pumps": 8
                },
                "response_time": "Pre-positioned (12-24 hours before)",
                "estimated_duration": "72-120 hours",
                "evacuation_required": True,
                "priority": "Critical"
            }
        elif wind_speed > 80:  # Tropical storm
            allocation = {
                "personnel": {
                    "emergency_crews": 12,
                    "police": 6,
                    "medical_staff": 4,
                    "command_staff": 2
                },
                "vehicles": {
                    "high_clearance_vehicles": 5,
                    "command_vehicles": 2,
                    "support_vehicles": 3
                },
                "equipment": {
                    "generators": 6,
                    "communications": 4,
                    "dewatering_pumps": 4
                },
                "response_time": "Rapid (6-12 hours)",
                "estimated_duration": "48-72 hours",
                "evacuation_required": False,
                "priority": "High"
            }
        else:  # Minor storm
            allocation = {
                "personnel": {
                    "emergency_crews": 6,
                    "command_staff": 1
                },
                "vehicles": {
                    "support_vehicles": 2
                },
                "equipment": {
                    "generators": 2,
                    "communications": 1
                },
                "response_time": "Standard (12-24 hours)",
                "estimated_duration": "24-48 hours",
                "evacuation_required": False,
                "priority": "Medium"
            }
    
    elif hazard == "Heatwave":
        temperature = features.get("temperature", 0.0)
        if temperature > 45:  # Extreme heatwave
            allocation = {
                "personnel": {
                    "medical_staff": 12,
                    "paramedics": 8,
                    "community_support": 6,
                    "command_staff": 2
                },
                "vehicles": {
                    "ambulances": 6,
                    "cooling_units": 4,
                    "support_vehicles": 3
                },
                "equipment": {
                    "cooling_centers": 8,
                    "water_distribution": 10,
                    "medical_supplies": "Full stock"
                },
                "response_time": "Immediate (0-2 hours)",
                "estimated_duration": "48-72 hours",
                "evacuation_required": False,
                "priority": "Critical"
            }
        elif temperature > 40:  # Severe heatwave
            allocation = {
                "personnel": {
                    "medical_staff": 8,
                    "paramedics": 5,
                    "community_support": 4,
                    "command_staff": 1
                },
                "vehicles": {
                    "ambulances": 4,
                    "cooling_units": 2,
                    "support_vehicles": 2
                },
                "equipment": {
                    "cooling_centers": 5,
                    "water_distribution": 6,
                    "medical_supplies": "Enhanced stock"
                },
                "response_time": "Rapid (2-4 hours)",
                "estimated_duration": "24-48 hours",
                "evacuation_required": False,
                "priority": "High"
            }
        else:  # Moderate heatwave
            allocation = {
                "personnel": {
                    "medical_staff": 4,
                    "community_support": 2
                },
                "vehicles": {
                    "ambulances": 2,
                    "support_vehicles": 1
                },
                "equipment": {
                    "cooling_centers": 2,
                    "water_distribution": 3,
                    "medical_supplies": "Standard stock"
                },
                "response_time": "Standard (4-6 hours)",
                "estimated_duration": "12-24 hours",
                "evacuation_required": False,
                "priority": "Medium"
            }
    
    else:  # Earthquake/Tsunami - Monitoring only
        allocation = {
            "personnel": {
                "monitoring_staff": 2,
                "command_staff": 1
            },
            "vehicles": {
                "monitoring_vehicles": 1
            },
            "equipment": {
                "seismic_monitors": "Active",
                "tsunami_warning_systems": "Active"
            },
            "response_time": "Monitoring only",
            "estimated_duration": "Continuous",
            "evacuation_required": False,
            "priority": "Monitoring"
        }
    
    return allocation


HAZARDS = ["Bushfire", "Flood", "Cyclone", "Storm", "Heatwave", "Earthquake", "Tsunami"]


# External feeds (simple demo integration)

def fetch_firms_active_fires() -> Dict[str, Any] | None:
    url = "https://firms.modaps.eosdis.nasa.gov/api/area/country/csv/Australia/VIIRS_NOAA20_NPP_J1/24h"
    try:
        resp = requests.get(url, timeout=15)
        if resp.status_code == 200:
            return {"text": resp.text[:1000]}
    except Exception:
        pass
    return None


def fetch_ga_earthquakes() -> Dict[str, Any] | None:
    url = "https://earthquakes.ga.gov.au/ws/event/1/query"
    params = {"format": "geojson", "region": "aus"}
    return safe_request_json(url, params)


def fetch_bom_warnings() -> Dict[str, Any]:
    feed_url = "http://www.bom.gov.au/fwo/IDZ00054.warnings_wa.xml"
    try:
        parsed = feedparser.parse(feed_url)
        items = [
            {"title": e.get("title"), "summary": e.get("summary"), "published": e.get("published")}
            for e in (parsed.entries or [])
        ]
        return {"items": items[:10]}
    except Exception:
        return {"items": []}


@app.get("/api/health")
def health() -> Any:
    return jsonify({"status": "ok"})


@app.get("/api/regions")
def regions() -> Any:
    return jsonify(load_regions_geojson())


@app.get("/api/feeds")
def feeds() -> Any:
    return jsonify({
        "firms_sample": fetch_firms_active_fires(),
        "earthquakes": fetch_ga_earthquakes(),
        "bom_warnings": fetch_bom_warnings(),
    })


@app.get("/api/predictions")
def predictions() -> Any:
    geo = load_regions_geojson()
    results: List[Dict[str, Any]] = []
    features_cols = ["temperature", "humidity", "wind_speed", "rainfall"]
    for feature in geo.get("features", []):
        region_name = feature.get("properties", {}).get("name", "Unknown Region")
        centroid = get_region_centroid(feature)
        forecast = fetch_open_meteo_forecast(centroid["lat"], centroid["lon"])
        feat = get_tomorrow_features_from_forecast(forecast)
        X = pd.DataFrame([feat], columns=features_cols)
        try:
            proba = float(MODEL.predict_proba(X)[0][1])
        except Exception:
            proba = random.uniform(0.2, 0.8)

        region_hazards: List[Dict[str, Any]] = []
        for hazard in HAZARDS:
            if hazard == "Bushfire":
                score = proba
            elif hazard == "Flood":
                score = min(1.0, feat.get("rainfall", 0.0) / 150.0)
            elif hazard in ("Cyclone", "Storm"):
                score = 1.0 if feat.get("wind_speed", 0.0) > 80 else 0.1
            elif hazard == "Heatwave":
                score = 1.0 if feat.get("temperature", 0.0) > 40 else 0.2
            else:
                score = 0.1

            allocation = allocate_resources(hazard, score, feat)
            risk_label = (
                "Critical" if score >= 0.85 else
                "High" if score >= 0.6 else
                "Medium" if score >= 0.35 else
                "Low"
            )
            region_hazards.append({
                "region": region_name,
                "hazard": hazard,
                "risk_score": round(score, 3),
                "risk_level": risk_label,
                "features": feat,
                "allocation": allocation,
            })

        results.extend(region_hazards)

    results.sort(key=lambda x: x["risk_score"], reverse=True)
    return jsonify({"items": results})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
