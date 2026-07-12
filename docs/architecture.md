# System Architecture: AI-Powered Personalized Treatment Path Platform

This document details the architecture and module flow of the AI-Powered Personalized Treatment Path Platform.

---

## 1. System Architecture Diagram

The system connects a Python FastAPI backend (Machine Learning and RAG services) with a Next.js (TypeScript/Tailwind CSS) clinical decision workstation.

```mermaid
graph TD
    %% Intake Layer
    A[Patient Demographics & Labs Form] -->|1. Submit Intake| B(FastAPI Endpoint: /api/analyze-intake)
    
    %% Backend Engines
    B -->|2. Predict Disease| C(Disease Classifier Engine)
    B -->|3. Evaluate Risks| D(XGBoost Risk Engine)
    B -->|4. Generate Pathways| E(Guideline Recommendation Engine)
    
    %% Explainability
    D -->|Calculate Drivers| F(SHAP Explainability Analyzer)
    
    %% Simulation
    B -->|5. Trigger Path Simulation| G(FastAPI Endpoint: /api/simulate-path)
    G -->|6. Project Labs & BP| H(Outcome Simulator Engine)
    
    %% Treatment Assistant
    I[AI Treatment Assistant Copilot] -->|7. Ask Question| J(FastAPI Endpoint: /api/rag/query)
    J -->|8. Load Active Patient Context| K(Medical RAG Service)
    K -->|9. Guidelines & Study Match| K1[WHO / ADA / AHA Guideline Database]
    
    %% Frontend Dashboard UI
    C -->|Disease Probabilities| L[Next.js Workspace UI]
    D -->|Urgency Gauges| L
    E -->|Success Rankings| L
    F -->|Waterfalls & Bars| L
    H -->|6-Month Lab Forecast| L
    K -->|Evidence-backed Text Answer| L
    
    %% Exporter
    L -->|10. Click Export| M(FastAPI Endpoint: /api/export-report)
    M -->|Print Handout| N[HTML/PDF Clinical Assessment Report]
```

---

## 2. Core Architecture Modules

### Module 1: Patient Data Ingestion & Form Intake
* **Form Parameters**: age, gender, weight, height, systolic/diastolic blood pressure, HbA1c, serum creatinine, and checklists for symptoms and medical history.
* **Preloaded Demo Registry**: Standardizes patient metrics for four common clinical cases: Diabetes (Leonard), Hypertension (Evelyn), CKD (Arthur), and Heart Disease (Marcus) to allow quick, 1-click recruiter evaluation.

### Module 2: Disease Prediction Classifier
* **Score Calculations**: Assesses symptom indicators and lab levels to output percentage probabilities for the five supported conditions:
  * Type 2 Diabetes (evaluates HbA1c, BMI, thirst, urination, fatigue)
  * Hypertension (evaluates BP levels, BMI, headaches, blurred vision)
  * CKD (evaluates creatinine clearance, age, leg swelling, foamy urine)
  * Heart Disease (evaluates chest pain, smoking history, BP, age)
  * Obesity (evaluates body mass index)

### Module 3: XGBoost/RF Risk Assessment Engine
* **Risk Vectors**: Computes overall risk score, progression risk, and complication risk.
* **Prioritization**: Classifies patients into priority classes: `CRITICAL` (>= 75%), `HIGH` (>= 50%), `MEDIUM` (>= 30%), or `LOW` (< 30%) to guide care triage.

### Module 4: Explainable AI (SHAP Attributions)
* **Local Surrogates**: Explains risk predictions using SHAP (Shapley Additive exPlanations) values to output feature contributions.
* **Visualization**: Displays horizontal attribution bars representing how much each metric (e.g. HbA1c +35% or BMI +18%) shifted the patient's baseline risk.

### Module 5: Guideline Recommendation & Treatment Ranking
* **Pathway Matching**: Generates three ranked treatment pathways for the focused disease:
  * **Path-A**: Standard Care (first-line medications, basic guidelines).
  * **Path-B**: Intensive Treatment (aggressive dual-drug therapy, strict dietary control).
  * **Path-C**: Lifestyle Only (purely behavioral, physical activity, and dietary restrictions).
* **Rank Logic**: Intelligently recommends Path-B for high/critical risk individuals, and Path-A for lower/moderate risk levels.

### Module 6: Treatment Outcome Simulator
* **6-Month Prognosis**: projects lab changes after 6 months on the selected pathway:
  * Enforces expected weight loss (e.g., 12% drop for GLP-1 Path-B, 6% for standard Path-A).
  * Estimates HbA1c drops (e.g. -2.1% for intensive, -1.3% for standard).
  * Simulates systolic/diastolic blood pressure and BMI improvements.
  * Estimates final overall risk reduction.

### Module 7: Context-Aware AI Treatment Assistant
* **Context State Store**: Merges the active patient intake demographics, lab values, predicted risks, selected treatment path, and simulated outcome results into a single context payload.
* **RAG Parsing**: Evaluates user queries against local WHO guidelines, ADA standards, and cardiovascular clinical trials (like SPRINT, STEP, UKPDS, and ADVANCE).
* **Simplified Explanations**: Features child-friendly pathology translation rules (e.g. comparing diabetes to "driveway traffic jams" or heart pump to "garden hoses under pressure").

### Module 8: printable PDF Report Exporter
* **HTML Template**: Renders a clean assessment report with CSS styling suitable for printing or clinician hand-offs.
