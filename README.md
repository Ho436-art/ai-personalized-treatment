# AI-Powered Personalized Treatment Path Recommendation Platform

This platform is a production-grade clinical decision support workstation designed to ingest patient demographics, symptoms, and lab values, predict primary conditions, evaluate health risks using Explainable AI (SHAP), rank therapeutic pathways, simulate 6-month outcomes, and provide a fully integrated context-aware AI Treatment Assistant.

---

## 🛠️ Core Tech Stack
* **Backend**: FastAPI (Python), PyTorch, Scikit-learn, XGBoost, SHAP, SQLite
* **Frontend**: Next.js 16 (React 19 & TypeScript), Tailwind CSS v4, custom dynamic CSS gauges
* **Communications**: JSON REST APIs, Context-Aware RAG payload integration
* **Deployment**: Docker, Docker Compose

---

## 🚀 How to Run the Application

### Local Dev Servers (Bypassing Windows Execution Restrictions)
If running scripts is restricted on your Windows machine, run these commands:

1. **Start the FastAPI Backend**
   ```bash
   cd backend
   python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
   ```
   *The backend will boot up, serve the clinical risk model, and watch for code reloads.*
   *API Swagger spec will be active at: `http://127.0.0.1:8000/docs`*

2. **Start the Next.js Frontend Dashboard**
   ```bash
   cd frontend
   cmd /c npm run dev
   ```
   *The Next.js Turbopack dev server will launch the dashboard.*
   *Dashboard will be available at: `http://localhost:3000`*

---

## 📂 Project Structure

```
ai-personalized-treatment/
├── backend/
│   ├── app/
│   │   ├── main.py               # FastAPI routers & endpoints (Intake, RAG, Simulation, Report)
│   │   ├── models/               # Machine Learning & Clinical Engines
│   │   │   └── risk_models.py    # XGBoost/RF Risk Predictor, Pathway Generator, & Outcome Simulator
│   │   ├── services/             # Assistant RAG Integration
│   │   │   └── rag_service.py    # PubMed/WHO Guideline Assistant (dynamic patient context parser)
│   │   └── utils/
│   │       ├── mock_generator.py # SQLite Patient DB seeding utilities
│   │       └── evaluator.py      # Fairness and Accuracy check (DPR calculations)
│   ├── requirements.txt          # Python dependencies (fastapi, xgboost, torch, shap, etc.)
│   └── Dockerfile
├── frontend/
│   ├── src/app/
│   │   ├── page.tsx              # Unified Clinical Workstation Dashboard
│   │   ├── layout.tsx            # Theme wrapper (Google Inter & Outfit fonts)
│   │   └── globals.css           # Slate-Dark aesthetic styles
│   ├── package.json
│   └── Dockerfile
├── docs/
│   ├── architecture.md           # Mermaid-illustrated System Flow
│   ├── api_docs.md               # API endpoint specifications and JSON schema contracts
│   └── research_paper.md         # Clinical methodology and formulations
├── docker-compose.yml            # Multi-service build configuration
└── README.md                     # General setup guide
```

---

## 🔬 Reworked Clinical Workflow (7-Step Integration)

1. **Patient Intake & Labs**: Ingests Age, Gender, Weight, Height, Systolic/Diastolic BP, HbA1c, and Creatinine. Includes 4 one-click preloaded demo profiles (Diabetes, Hypertension, CKD, and Heart Disease) for quick testing.
2. **Likely Diseases (Classifier)**: Automatically predicts probability scores for major target conditions.
3. **Risk Prediction**: Runs machine learning models to output overall risk percentage, progression likelihood, and complication urgency.
4. **SHAP Attributions (Explainability)**: Renders positive/negative risk contributors showing clinicians exactly which factors (e.g., HbA1c, BP, BMI) influenced the AI's risk rating.
5. **Ranked Pathways**: Generates three customized plans (Path A: Standard, Path B: Intensive, Path C: Lifestyle) with expected clinical success scores based on patient data.
6. **Treatment Outcome Simulator**: Forecasts the patient's vitals (Weight, BMI, HbA1c, BP) and projects risk drops over a 6-month period on the selected pathway.
7. **AI Treatment Assistant & Copilot**: A context-aware chat drawer linked directly to the patient's current metrics. Clinicians can ask custom questions or click preset chips for quick guidance:
   * *❓ Why was this treatment selected?*
   * *🥗 Generate Custom Diet Plan (calculates exact calories & restricts foods based on condition)*
   * *🏃 Recommended Exercise Routine (calibrates target heart rates by age/BMI)*
   * *⚠️ Medication Side Effects (reviews Metformin, Semaglutide, Lisinopril side-effects)*
   * *🎯 How to reduce risk below 30%? (sets custom target thresholds for HbA1c and weight)*
   * *👶 Explain like I'm 10 years old (translates complex pathology into child-friendly metaphors)*
   * *📚 Show WHO/ADA guidelines & evidence (cites clinical trials like SPRINT, UKPDS, STEP)*

8. **PDF Report Export**: Allows clinicians to export a printable assessment summary containing demographics, risk attributions, pathway parameters, and 6-month simulation outlooks.
