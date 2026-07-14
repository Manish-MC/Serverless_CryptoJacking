from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import joblib
import json
import random

app = FastAPI()

# Allow React (running on port 5173) to talk to this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to localhost:5173
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load the ML brain
print("Loading ML Model and Vectorizer...")
rf_model = joblib.load("models/rf_model.pkl")
vectorizer = joblib.load("models/tfidf_vectorizer.pkl")

# Load the dummy logs
with open("data/simulated_cloud_logs.json", "r") as f:
    all_logs = json.load(f)

@app.get("/api/next-log")
def get_next_log():
    # 1. Pick a random log to simulate live traffic
    log_data = random.choice(all_logs)
    
    # 2. Format and predict
    api_string = ' '.join(log_data['cloudtrail_events'])
    vectorized_data = vectorizer.transform([api_string])
    prediction = rf_model.predict(vectorized_data)[0]
    
    status = "Attack Detected" if prediction == 1 else "Normal"
    
    # 3. Send the packaged data back to React
    return {
        "id": str(log_data['window_id']) + str(random.randint(1000, 9999)),
        "timestamp": log_data['timestamp'].split("T")[1][:8], # Format time nicely
        "target": log_data['target_function'],
        "apis": log_data['cloudtrail_events'],
        "cpu": log_data['cloudwatch_metrics']['avg_cpu_percent'],
        "status": status
    }