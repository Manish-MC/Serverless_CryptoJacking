import json
import random
import time
from datetime import datetime, timedelta
import os

# Ensure data directory exists
os.makedirs("data", exist_ok=True)

# Define API vocabularies
BENIGN_APIS = ["GetMetricData", "ReadLog", "DescribeInstances", "ListFunctions", "GetFunctionConfiguration"]
MALICIOUS_APIS = ["UpdateFunctionConfiguration", "CreateFunction", "PutFunctionConcurrency", "Invoke", "PassRole"]

def generate_logs(num_windows, is_attack, start_id):
    logs = []
    current_time = datetime.now()

    for i in range(num_windows):
        window_id = start_id + i
        
        # Determine behavior based on mode
        if is_attack:
            # Attackers spam setup APIs and cause high CPU
            api_sequence = random.choices(MALICIOUS_APIS, weights=[40, 20, 20, 10, 10], k=random.randint(15, 30))
            cpu_usage = round(random.uniform(85.0, 100.0), 2)
            duration = random.randint(15000, 30000) # Long execution times
        else:
            # Normal users have random, sparse APIs and low CPU
            api_sequence = random.choices(BENIGN_APIS, weights=[30, 30, 20, 10, 10], k=random.randint(2, 8))
            cpu_usage = round(random.uniform(5.0, 30.0), 2)
            duration = random.randint(100, 500) # Short execution times

        # Build the 30-second window log payload
        log_entry = {
            "window_id": window_id,
            "timestamp": current_time.isoformat(),
            "target_function": "victim-function-dummy",
            "cloudtrail_events": api_sequence,
            "cloudwatch_metrics": {
                "avg_cpu_percent": cpu_usage,
                "execution_duration_ms": duration
            },
            "label": 1 if is_attack else 0 # 1 for attack, 0 for benign
        }
        
        logs.append(log_entry)
        current_time += timedelta(seconds=30) # Advance time by 30 seconds

    return logs

# Generate Dataset: 800 normal windows, 200 attack windows
print("Generating dummy cloud telemetry...")
benign_data = generate_logs(800, is_attack=False, start_id=1)
attack_data = generate_logs(200, is_attack=True, start_id=801)

# Combine and shuffle
dataset = benign_data + attack_data
random.shuffle(dataset)

# Save to JSON file
output_path = "data/simulated_cloud_logs.json"
with open(output_path, "w") as f:
    json.dump(dataset, f, indent=4)

print(f"Success! {len(dataset)} log windows saved to {output_path}")