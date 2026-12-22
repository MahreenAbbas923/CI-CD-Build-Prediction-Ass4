# CI/CD Build Failure Prediction

## 1. Introduction

This project implements a machine learning-based application
that predicts CI/CD pipeline build outcomes using historical
build metrics.

The application uses Random Forest classification, Docker
containerization and Kubernetes orchestration.

## 2. Objectives

- Predict CI/CD build outcomes.
- Train a Random Forest classification model.
- Containerize the application using Docker.
- Deploy the application on Kubernetes.
- Handle incoming requests through Kubernetes Service.
- Maintain persistent storage using PV and PVC.

## 3. Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Application development |
| Pandas | Dataset processing |
| NumPy | Numerical operations |
| Scikit-learn | Machine learning |
| Joblib | Model serialization |
| Flask | REST API |
| Gunicorn | Application server |
| Docker | Containerization |
| Kubernetes | Container orchestration |
| Minikube | Kubernetes cluster |
| AWS EC2 | Cloud environment |

## 4. Project Structure

```text
CI-CD-Build-Prediction/
├── data/
│   ├── cicd_build_training_dataset.csv
│   └── cicd_build_test_data.csv
├── kubernetes/
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── pv.yaml
│   └── pvc.yaml
├── train.py
├── inference.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
└── README.md
```

## 5. Dataset Information

Training dataset contains 1000 records.

Testing dataset contains 100 records.

### Input Features

- changed_files
- build_duration
- previous_test_failures
- dependency_changes
- previous_build_errors

### Target Variable

build_status

The build_status and build_id columns are excluded from
model input features.

## 6. Machine Learning Model

The application uses Random Forest Classifier with
100 decision trees.

The training dataset is divided into:

- 80% training data
- 20% validation data

Evaluation metrics include:

- Accuracy
- Precision
- Recall
- F1 Score
- Confusion Matrix
- Classification Report

After evaluation, the model is retrained using the complete
training dataset and saved as model.pkl.

## 7. Application Architecture

```mermaid
flowchart TD
    A[Training Dataset] --> B[Random Forest]
    B --> C[Trained Model]
    C --> D[Docker Image]
    D --> E[Kubernetes Deployment]
    F[Kubernetes Service] --> E
    G[Input PV and PVC] --> E
    E --> H[Prediction Results]
    H --> I[Output PV and PVC]
```

## 8. Environment Verification

Run these commands on AWS EC2.

```bash
docker --version
```

```bash
minikube status
```

```bash
kubectl get nodes
```

```bash
df -h /
```

```bash
free -h
```

```bash
docker system df
```

Verify available storage before building the image.

## 9. Clone Repository

Replace the placeholder with the actual GitHub repository URL.

```bash
git clone <repository-url> cicd-project
```

```bash
cd cicd-project
```

```bash
ls -la
```

## 10. Build Docker Image

```bash
docker build --progress=plain -t cicd-build-predictor:v1 .
```

The Docker build installs dependencies and executes train.py
to generate model.pkl.

Verify the Docker image.

```bash
docker images
```

Verify the trained model.

```bash
docker run --rm cicd-build-predictor:v1 ls -lh /app/model.pkl
```

## 11. Test Docker Container

Create an output directory.

```bash
mkdir -p output
```

Run the application.

```bash
docker run -d \
  --name cicd-test \
  -p 127.0.0.1:5000:5000 \
  -v "$PWD/data:/input/data:ro" \
  -v "$PWD/output:/output" \
  cicd-build-predictor:v1
```

Verify the running container.

```bash
docker ps
```

```bash
docker logs cicd-test
```

Test application health.

```bash
curl http://localhost:5000/health
```

Generate predictions.

```bash
curl -X POST http://localhost:5000/predict
```

View predictions.

```bash
head output/predictions.csv
```

Verify prediction count.

```bash
wc -l output/predictions.csv
```

Expected result is 101 lines including the header.

Stop and remove the temporary test container.

```bash
docker stop cicd-test
```

```bash
docker rm cicd-test
```

## 12. Load Docker Image into Minikube

Check available disk space again.

```bash
df -h /
```

Proceed when sufficient disk space is available.

```bash
minikube image load cicd-build-predictor:v1
```

Verify the image.

```bash
minikube image ls | grep cicd-build-predictor
```

## 13. Prepare Persistent Storage

Create storage directories inside the Minikube node.

```bash
minikube ssh -- "sudo mkdir -p /mnt/cicd/input /mnt/cicd/output"
```

Copy the testing dataset.

```bash
minikube cp data/cicd_build_test_data.csv /tmp/cicd_build_test_data.csv
```

Move the dataset into persistent input storage.

```bash
minikube ssh -- "sudo cp /tmp/cicd_build_test_data.csv /mnt/cicd/input/"
```

Verify the dataset.

```bash
minikube ssh -- "ls -lh /mnt/cicd/input/"
```

The Minikube node has its own filesystem. The hostPath
directories must exist inside the Minikube node.

## 14. Create Persistent Volumes

```bash
kubectl apply -f kubernetes/pv.yaml
```

```bash
kubectl get pv
```

## 15. Create Persistent Volume Claims

```bash
kubectl apply -f kubernetes/pvc.yaml
```

```bash
kubectl get pvc
```

```bash
kubectl get pv
```

Verify that both claims have Bound status.

## 16. Create Kubernetes Deployment

```bash
kubectl apply -f kubernetes/deployment.yaml
```

```bash
kubectl get deployments
```

```bash
kubectl get pods -l app=cicd-predictor
```

```bash
kubectl rollout status deployment/cicd-predictor-deployment
```

View application logs.

```bash
kubectl logs deployment/cicd-predictor-deployment
```

## 17. Create Kubernetes Service

```bash
kubectl apply -f kubernetes/service.yaml
```

```bash
kubectl get svc cicd-predictor-service
```

```bash
kubectl describe svc cicd-predictor-service
```

## 18. Test Kubernetes Application

Start port forwarding.

```bash
kubectl port-forward service/cicd-predictor-service 5000:5000
```

Keep this terminal running and open another EC2 terminal.

Check application information.

```bash
curl http://localhost:5000/
```

Check application health.

```bash
curl http://localhost:5000/health
```

Generate predictions.

```bash
curl -X POST http://localhost:5000/predict
```

View prediction results.

```bash
curl http://localhost:5000/results
```

## 19. Verify Prediction File

```bash
kubectl exec deployment/cicd-predictor-deployment -- head /output/predictions.csv
```

```bash
kubectl exec deployment/cicd-predictor-deployment -- wc -l /output/predictions.csv
```

Copy predictions to EC2.

```bash
kubectl exec deployment/cicd-predictor-deployment -- cat /output/predictions.csv > kubernetes_predictions.csv
```

## 20. Verify Persistent Storage

Create a verification file inside the output volume.

```bash
kubectl exec deployment/cicd-predictor-deployment -- sh -c 'echo "Persistence verified" > /output/check.txt'
```

Delete the application pod.

```bash
kubectl delete pod -l app=cicd-predictor
```

Verify pod recreation.

```bash
kubectl get pods -l app=cicd-predictor
```

Wait until the replacement pod is Ready.

```bash
kubectl wait --for=condition=Ready pod -l app=cicd-predictor --timeout=180s
```

Verify the previously created file.

```bash
kubectl exec deployment/cicd-predictor-deployment -- cat /output/check.txt
```

Verify the prediction file.

```bash
kubectl exec deployment/cicd-predictor-deployment -- head /output/predictions.csv
```

The verification file demonstrates that stored data survives
pod recreation independently of automatic prediction generation.

## 21. API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| / | GET | Application information |
| /health | GET | Application health |
| /predict | POST | Generate predictions |
| /results | GET | Retrieve predictions |

## 22. Report Screenshot Checklist

- Project directory structure
- Environment verification
- Training dataset
- Model training and evaluation
- Docker image build
- Docker image verification
- Trained model verification
- Running Docker container
- Docker prediction results
- Kubernetes cluster status
- Persistent Volume creation
- Persistent Volume Claim binding
- Deployment creation
- Running Kubernetes pod
- Service creation
- Application health check
- Prediction API response
- Generated predictions.csv
- Persistent storage verification

## 23. Expected Outcome

The application should generate predictions for all
100 testing records and preserve the input dataset and
prediction results across Kubernetes pod recreation.