import pandas as pd
import joblib

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

# Load training dataset
data = pd.read_csv("data/cicd_build_training_dataset.csv")

print("Dataset loaded successfully")
print("Total records:", len(data))

# Select input features
features = [
    "changed_files",
    "build_duration",
    "previous_test_failures",
    "dependency_changes",
    "previous_build_errors"
]

X = data[features]

# Select target variable
y = data["build_status"]

# Split dataset into 80% training and 20% validation
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("Training records:", len(X_train))
print("Validation records:", len(X_test))

# Create Random Forest model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    n_jobs=1
)

# Train the model
model.fit(X_train, y_train)

print("Model trained successfully")

# Make validation predictions
y_pred = model.predict(X_test)

# Evaluate model performance
print("\n----- Model Evaluation -----")

print("Accuracy:", accuracy_score(y_test, y_pred))
print("Precision:", precision_score(y_test, y_pred, zero_division=0))
print("Recall:", recall_score(y_test, y_pred, zero_division=0))
print("F1 Score:", f1_score(y_test, y_pred, zero_division=0))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

# Retrain model using complete training dataset
model.fit(X, y)

# Save trained model
joblib.dump(model, "model.pkl")

print("\nModel saved successfully as model.pkl")