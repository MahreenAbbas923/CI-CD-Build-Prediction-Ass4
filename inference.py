import os
import pandas as pd
import joblib

from flask import Flask, jsonify

# Initialize Flask application
app = Flask(__name__)

# Define file paths
MODEL_PATH = "/app/model.pkl"
INPUT_PATH = "/input/data/cicd_build_test_data.csv"
OUTPUT_PATH = "/output/predictions.csv"

# Load trained model
model = joblib.load(MODEL_PATH)

print("Model loaded successfully")

# Define input features
features = [
    "changed_files",
    "build_duration",
    "previous_test_failures",
    "dependency_changes",
    "previous_build_errors"
]


# Function to generate predictions
def generate_predictions():

    # Check whether input file exists
    if not os.path.exists(INPUT_PATH):
        raise FileNotFoundError("Test dataset not found")

    # Read testing dataset
    data = pd.read_csv(INPUT_PATH)

    # Select input features
    X = data[features]

    # Generate predictions
    predictions = model.predict(X)

    # Calculate prediction confidence
    confidence = model.predict_proba(X).max(axis=1)

    # Create output dataframe
    results = pd.DataFrame({
        "build_id": data["build_id"],
        "predicted_build_status": predictions,
        "prediction_confidence": confidence.round(4)
    })

    # Create output directory
    os.makedirs("/output", exist_ok=True)

    # Save predictions
    results.to_csv(OUTPUT_PATH, index=False)

    print("Predictions generated successfully")
    print("Total predictions:", len(results))

    return {
        "message": "Predictions generated successfully",
        "total_predictions": len(results),
        "class_counts": {
            str(key): int(value)
            for key, value in results[
                "predicted_build_status"
            ].value_counts().items()
        },
        "output_file": OUTPUT_PATH
    }


# Home endpoint
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "application": "CI/CD Build Failure Prediction",
        "status": "Running",
        "endpoints": [
            "/health",
            "/predict",
            "/results"
        ]
    })


# Health check endpoint
@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "Healthy",
        "model_loaded": True
    })


# Prediction endpoint
@app.route("/predict", methods=["POST"])
def predict():
    try:
        result = generate_predictions()
        return jsonify(result)

    except FileNotFoundError as error:
        return jsonify({"error": str(error)}), 404

    except Exception as error:
        return jsonify({"error": str(error)}), 500


# View prediction results
@app.route("/results", methods=["GET"])
def results():

    if not os.path.exists(OUTPUT_PATH):
        return jsonify({
            "error": "Predictions not generated yet"
        }), 404

    data = pd.read_csv(OUTPUT_PATH)

    return jsonify(data.to_dict(orient="records"))


# Automatically generate predictions at startup
try:
    generate_predictions()

except FileNotFoundError:
    print("Waiting for input dataset")

except Exception as error:
    print("Prediction error:", error)


# Run Flask application
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)