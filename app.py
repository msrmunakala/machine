from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
import joblib

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

model = joblib.load("model.pkl")
preprocessor = joblib.load("preprocessor.pkl")
trained_threshold = joblib.load("threshold.pkl")

UI_THRESHOLD = 0.5

class InputData(BaseModel):
    Type: str
    Air_temperature_K: float
    Process_temperature_K: float
    Rotational_speed_rpm: int
    Torque_Nm: float
    Tool_wear_min: int

@app.post("/predict")
def predict(data: InputData):

    df = pd.DataFrame([{
        "udi": 0,
        "product_id": "P0",
        "type": data.Type,
        "air_temperature_[k]": data.Air_temperature_K,
        "process_temperature_[k]": data.Process_temperature_K,
        "rotational_speed_[rpm]": data.Rotational_speed_rpm,
        "torque_[nm]": data.Torque_Nm,
        "tool_wear_[min]": data.Tool_wear_min,
        "twf": 0,
        "hdf": 0,
        "pwf": 0,
        "osf": 0,
        "rnf": 0
    }])

    df["temp_diff"] = df["process_temperature_[k]"] - df["air_temperature_[k]"]
    df["power_proxy"] = (df["torque_[nm]"] * df["rotational_speed_[rpm]"]).clip(upper=50000)
    df["wear_speed_ratio"] = (df["tool_wear_[min]"] / (df["rotational_speed_[rpm]"] + 1)).clip(upper=0.1)

    X = preprocessor.transform(df)
    prob = model.predict_proba(X)[0][1]

    if prob < 0.2:
        risk = "Low Risk"
    elif prob < 0.5:
        risk = "Medium Risk"
    else:
        risk = "High Risk"

    return {
        "failure_probability": round(float(prob), 4),
        "risk_level": risk,
        "prediction": "Failure" if prob >= UI_THRESHOLD else "No Failure"
    }

@app.get("/")
def root():
    return {"status": "Machine Failure Prediction API running"}
