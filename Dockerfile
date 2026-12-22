# Use lightweight Python base image
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Configure Python environment
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Copy dependencies
COPY requirements.txt .

# Install required libraries
RUN pip install --no-cache-dir -r requirements.txt

# Copy training script
COPY train.py .

# Copy training dataset
COPY data/cicd_build_training_dataset.csv ./data/

# Train model and generate model.pkl
RUN python train.py

# Copy inference script
COPY inference.py .

# Create input and output directories
RUN mkdir -p /input/data /output

# Expose application port
EXPOSE 5000

# Start application using Gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--timeout", "120", "inference:app"]