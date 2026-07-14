import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
import joblib
import os

# 1. Load the simulated data
print("Loading cloud telemetry data...")
df = pd.read_json("data/simulated_cloud_logs.json")

# 2. Feature Engineering (The TF-IDF part)
# TF-IDF expects standard text sentences, so we join our list of APIs into a single space-separated string.
# Example: ["UpdateFunction", "PassRole"] becomes "UpdateFunction PassRole"
df['api_sequence_string'] = df['cloudtrail_events'].apply(lambda x: ' '.join(x))

print("Vectorizing API sequences using TF-IDF...")
vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(df['api_sequence_string'])
y = df['label'] # 1 is attack, 0 is normal

# 3. Split the data (80% for training, 20% for testing)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 4. Train the Random Forest Model
print("Training the Random Forest Classifier...")
rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
rf_model.fit(X_train, y_train)

# 5. Test the Model's Accuracy
print("\n--- Model Evaluation ---")
predictions = rf_model.predict(X_test)
print(f"Accuracy: {accuracy_score(y_test, predictions) * 100:.2f}%")
print(classification_report(y_test, predictions, target_names=["Normal (0)", "Attack (1)"]))

# 6. Save the trained model and vectorizer for Phase 3 (The Circuit Breaker)
os.makedirs("models", exist_ok=True)
joblib.dump(rf_model, "models/rf_model.pkl")
joblib.dump(vectorizer, "models/tfidf_vectorizer.pkl")
print("\nSuccess! Model and Vectorizer saved to the 'models' folder.")