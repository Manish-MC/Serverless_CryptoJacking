import pandas as pd
import joblib
import json
import random
import time

# 1. Load the trained ML brain and vectorizer
print("Loading ML Model and Vectorizer...")
rf_model = joblib.load("models/rf_model.pkl")
vectorizer = joblib.load("models/tfidf_vectorizer.pkl")

def analyze_log_window(log_data):
    print(f"\n--- Analyzing New 30-Second Window (ID: {log_data['window_id']}) ---")
    print(f"Captured API Sequence: {log_data['cloudtrail_events']}")
    
    # Format the data just like we did in training
    api_string = ' '.join(log_data['cloudtrail_events'])
    vectorized_data = vectorizer.transform([api_string])
    
    # Make the prediction
    prediction = rf_model.predict(vectorized_data)[0]
    
    # 2. The SOAR Remediation Logic
    if prediction == 1:
        print("🚨 [ALERT] Cryptojacking Setup Detected!")
        trigger_remediation(log_data['target_function'])
    else:
        print("✅ [NORMAL] Traffic looks benign.")

def trigger_remediation(function_name):
    print(f"⚡ [SOAR ACTION] Triggering automated response for '{function_name}'...")
    # In a real AWS environment, this is where boto3 communicates with the cloud:
    # client = boto3.client('lambda')
    # client.put_function_concurrency(FunctionName=function_name, ReservedConcurrentExecutions=0)
    print(f"🛑 [SUCCESS] Concurrency forced to 0. {function_name} is paralyzed.")

# 3. Simulate real-time monitoring
if __name__ == "__main__":
    print("Starting Real-Time Monitor...\n")
    
    # Load the dummy logs to simulate incoming traffic
    with open("data/simulated_cloud_logs.json", "r") as f:
        all_logs = json.load(f)
        
    # Pick 5 random windows to simulate a live feed
    sample_logs = random.sample(all_logs, 5)
    
    for log in sample_logs:
        analyze_log_window(log)
        time.sleep(2) # Pause for 2 seconds to simulate time passing