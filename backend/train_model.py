import os
from typing import List

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(APP_DIR, "data")
MODEL_DIR = os.path.join(APP_DIR, "model")
MODEL_PATH = os.path.join(MODEL_DIR, "rf_fire_model.joblib")
CSV_PATH = os.path.join(DATA_DIR, "training_sample.csv")

os.makedirs(MODEL_DIR, exist_ok=True)


def main() -> None:
    df = pd.read_csv(CSV_PATH)
    features: List[str] = ["temperature", "humidity", "wind_speed", "rainfall"]
    X = df[features]
    y = df["fire_occurred"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)

    model = RandomForestClassifier(n_estimators=200, max_depth=None, random_state=42)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    print("RandomForest evaluation on hold-out set:")
    print(classification_report(y_test, y_pred, digits=3))

    joblib.dump(model, MODEL_PATH)
    print(f"Model saved to {MODEL_PATH}")


if __name__ == "__main__":
    main()
