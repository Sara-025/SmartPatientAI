# 🏥 SmartPatient AI

### AI-Powered Hospital Patient Deterioration Prediction System

**SmartPatient AI** is an intelligent healthcare application that uses Machine Learning and Semi-Supervised Learning to predict the risk of clinical deterioration in hospitalized patients within the next **12 hours**.

The system analyzes patients' vital signs, laboratory results, medical information, and historical measurements to identify patients who may be at risk of deterioration, helping healthcare professionals make earlier and more informed decisions.

---

## 🎯 Project Objectives

The main objective of SmartPatient AI is to move from reactive healthcare monitoring to proactive patient care.

Instead of simply displaying a patient's current medical condition, the system aims to answer an important question:

**"Is this patient likely to experience clinical deterioration within the next 12 hours?"**

The application provides:

- Early prediction of potential patient deterioration.
- Risk classification: Low, Medium, and High.
- Analysis of vital signs and laboratory measurements.
- Patient monitoring through historical clinical data.
- Early alerts for patients identified as high risk.
- An interactive dashboard for healthcare professionals.

---

## 🧠 Machine Learning Approach

SmartPatient AI uses **Semi-Supervised Learning**, specifically the Self-Training approach with Pseudo-Labeling.

This approach is particularly useful in healthcare datasets where obtaining labeled medical data can be expensive and time-consuming.

### Self-Training with Pseudo-Labeling

The learning process uses two types of training data:

| Dataset        | Percentage | Purpose                                     |
| -------------- | ---------: | ------------------------------------------- |
| Labeled data   |        20% | Train the initial supervised model          |
| Unlabeled data |        80% | Generate pseudo-labels and improve learning |

**Learning process:**

1. Split the training dataset into labeled and unlabeled subsets.
2. Train an initial classification model using labeled data.
3. Predict labels for the unlabeled samples.
4. Select reliable predictions based on confidence thresholds.
5. Add selected pseudo-labeled samples to the training set.
6. Retrain the model using the expanded dataset.
7. Evaluate the final model on an independent test set.

### Prediction Target

The model focuses on predicting:

`deterioration_next_12h`

This represents whether a patient is expected to experience clinical deterioration within the next 12 hours.

---

## 📊 Dataset

The project uses the **Hospital Deterioration Dataset**, obtained from Hugging Face.

Dataset: [Hospital Deterioration Dataset](https://huggingface.co/datasets/tarekmasryo/hospital-deterioration-dataset)

Main dataset file:

`hospital_deterioration_hourly_panel.csv`

### Dataset Overview

- Approximately 417,866 hourly records.
- 10,000 patients.
- 28 original columns.
- Clinical measurements collected over time.
- Patient demographic and admission information.
- Deterioration-related target variables.

### Main Features

| Category            | Examples                                                                     |
| ------------------- | ---------------------------------------------------------------------------- |
| Vital Signs         | Heart rate, blood pressure, respiratory rate, temperature, oxygen saturation |
| Laboratory Results  | Clinical laboratory measurements                                             |
| Patient Information | Age, gender, comorbidity index                                               |
| Medical Information | Admission type, baseline risk score                                          |
| Clinical Monitoring | Oxygen device, oxygen flow, mobility score                                   |
| Target Variable     | Deterioration within the next 12 hours                                       |

### Data Preprocessing

The preprocessing stage includes:

- Data cleaning and consistency checks.
- Removing measurements recorded after the deterioration event to prevent data leakage.
- Handling missing values.
- Encoding categorical variables.
- Scaling numerical features.
- Preparing labeled and unlabeled subsets.
- Splitting data into training and testing sets.

---

## 🖥️ Application Features

SmartPatient AI provides an interactive interface designed for healthcare professionals.

### 1. Healthcare Dashboard

- Overview of monitored patients.
- Patient statistics and risk distribution.
- High-risk patient alerts.
- Quick access to patient information.

### 2. Patient Monitoring

- Patient demographic information.
- Historical vital signs.
- Laboratory measurements.
- Clinical information and monitoring history.

### 3. AI-Powered Risk Prediction

- Predicts the probability of deterioration within the next 12 hours.
- Classifies patients into Low, Medium, and High risk categories.
- Displays prediction results to support clinical monitoring.

### 4. Early Warning System

- Highlights patients with high predicted risk.
- Helps healthcare professionals prioritize patient monitoring.
- Supports proactive clinical decision-making.

---

## 🛠️ Technologies Used

| Technology       | Purpose                      |
| ---------------- | ---------------------------- |
| Python           | Machine Learning development |
| Pandas & NumPy   | Data processing and analysis |
| Scikit-learn     | Machine Learning algorithms  |
| React            | Frontend development         |
| FastAPI          | Backend and ML model API     |
| JavaScript / CSS | User interface               |
| Git & GitHub     | Version control              |

---

## 🏗️ Project Architecture

The application follows a frontend-backend-machine-learning architecture.

```text
             SMARTPATIENT AI
                    |
          +---------+---------+
          |                   |
       FRONTEND             BACKEND
        React               FastAPI
          |                   |
          |              ML Prediction API
          |                   |
          |             Preprocessing Pipeline
          |                   |
          |              Trained ML Model
          |                   |
          +-------- API ------+
                    |
              Prediction
                    |
          Risk Classification
                    |
          Healthcare Dashboard
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- Node.js and npm
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/Sara-025/SmartPatientAI.git
cd SmartPatientAI
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the FastAPI server:

```bash
uvicorn main:app --reload
```

The backend API will be available at:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 3. Frontend Setup

Open another terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the React application:

```bash
npm run dev
```

Open the local URL displayed in your terminal.

*Note: Adjust directory names and model-loading requirements according to the repository structure.*

---

## 📈 Model Evaluation

The Machine Learning model is evaluated using several classification metrics:

- Accuracy
- Precision
- Recall
- F1-score
- ROC-AUC
- PR-AUC

Particular attention is given to Recall and PR-AUC because identifying patients who may deteriorate is especially important in this healthcare prediction task.

Model performance and hyperparameter comparisons are evaluated using cross-validation and an independent test set.

---

## 🔮 Future Improvements

- Integration with real-time hospital monitoring systems.
- Continuous patient monitoring and automatic risk updates.
- Explainable AI (XAI) to improve prediction transparency.
- Integration of additional clinical data sources.
- Improved model calibration and threshold optimization.
- Secure integration with hospital information systems.

---

## ⚠️ Medical Disclaimer

SmartPatient AI is an academic research and decision-support project. Its predictions are not medical diagnoses and must not replace professional medical judgment. All predictions require interpretation and verification by qualified healthcare professionals.

---

##

---

