# API Documentation: Aegis Treatment Recommendation Service

This document defines the REST API endpoints exposed by the Aegis AI backend microservice (default port `8000`).

---

## 1. General System Endpoints

### Get System Status
* **Endpoint**: `GET /`
* **Response**:
```json
{
  "status": "online",
  "system": "AI treatment pathway recommendations active",
  "database": "connected"
}
```

---

## 2. Patient Data & Telemetry Endpoints

### Get Patient Registry
* **Endpoint**: `GET /api/patients`
* **Response**:
```json
[
  {
    "id": "PAT-1001",
    "name": "James Smith",
    "age": 45,
    "gender": "Male",
    "ethnicity": "Caucasian",
    "admission_date": "2026-06-10 14:22:10",
    "discharge_date": "",
    "reason_for_admission": "Cardiovascular failure assessment",
    "status": "Admitted"
  }
]
```

### Get Patient Details
* **Endpoint**: `GET /api/patients/{patient_id}`
* **Response**: Returns full demographics, lab history, clinical notes, and scans.
* **Error**: `404 Not Found` if the patient ID does not exist in the SQLite store.

### Get Patient Wearable Telemetry
* **Endpoint**: `GET /api/patients/{patient_id}/telemetry`
* **Description**: Returns the past 20 hours of wearable telemetry and passes the latest 10-hour sequence to the PyTorch Sequence Autoencoder for anomaly checking.
* **Response**:
```json
{
  "telemetry_stream": [
    {
      "patient_id": "PAT-1002",
      "timestamp": "2026-06-14 18:00:00",
      "heart_rate": 118,
      "spo2": 88,
      "systolic_bp": 158,
      "diastolic_bp": 98,
      "glucose_level": 172
    }
  ],
  "anomaly_analysis": {
    "anomaly": true,
    "anomaly_score": 1.25,
    "reasons": [
      "Abnormal Heart Rate: 118 bpm",
      "Hypoxia detected: SpO2 88%"
    ],
    "metrics": {
      "reconstruction_error_mse": 0.125,
      "threshold": 0.08
    }
  }
}
```

---

## 3. AI Inference & Pathways

### Run Pipeline Analysis
* **Endpoint**: `POST /api/patients/{patient_id}/analyze`
* **Description**: Runs the multi-modal clinical AI pipeline. Parses notes via BioBERT NLP, processes scans via PyTorch Vision, runs Random Forest classifiers for readmission/progression/mortality risk, applies Reinforcement Learning treatment pathways, runs Knowledge Graph guidelines contraindication check, and computes SHAP feature attributions.
* **Response**:
```json
{
  "patient_id": "PAT-1002",
  "nlp_clinical_entities": [
    {
      "entity": "Metformin",
      "type": "DRUG",
      "start": 122,
      "end": 131,
      "confidence": 0.94
    }
  ],
  "patient_profile_vector": [1.0, 0.0, 1.0, 1.0],
  "imaging_ai": {
    "scan_type": "CT Scan",
    "body_part": "Brain",
    "prediction": "Tumor/Lesion",
    "confidence": 0.8,
    "severity_score": 6.5,
    "segmentation_mask": {
      "bounding_box": [48, 52, 82, 86],
      "points": [{"x": 64, "y": 48}]
    },
    "findings_details": "Vision Model detected tumor in brain tissue."
  },
  "risk_predictions": {
    "readmission_risk": 0.72,
    "mortality_risk": 0.45,
    "progression_risk": 0.82,
    "triage_priority": "Critical"
  },
  "treatment_recommendations": {
    "ranked_paths": {
      "Standard Pharma Regimen (Option A)": 74.0,
      "Intensive Combined Pathway (Option B)": 55.0,
      "Supportive & Lifestyle-Primary Path (Option C)": 64.0
    },
    "contraindications": [],
    "guideline_conditions_detected": ["Diabetes", "Tumor"],
    "follow_up_schedule": "10 days"
  },
  "explainable_ai": {
    "shap_base_value": 0.2,
    "shap_contributions": [
      {"feature": "Serum Creatinine", "value": 0.096},
      {"feature": "Age", "value": 0.02}
    ],
    "confidence_score": 0.89
  }
}
```

---

## 4. Chat & Admin Analytics Endpoints

### Query Medical RAG Chatbot
* **Endpoint**: `POST /api/rag/query`
* **Request Body**:
```json
{
  "query": "What are the guidelines for diabetic patients with renal impairment?",
  "patient_id": "PAT-1002"
}
```
* **Response**: Returns retrieved PubMed/WHO document matches and a synthesized clinical explanation with citations.

### Get MLOps & Audit Metrics
* **Endpoint**: `GET /api/admin/metrics`
* **Response**: Returns demographic parity fairness reports across protected groups, performance drift (PSI) scores, and clinician audit logs.

### Get Workflow Triage List
* **Endpoint**: `GET /api/workflow/triage`
* **Response**: Returns the registry sorted by priority and telemetry anomaly levels (Critical, High, Medium, Low).
