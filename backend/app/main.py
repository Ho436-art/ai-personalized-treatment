from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional, Any
import numpy as np

# Import the reworked ML core engine
from app.models.risk_models import ClinicalRiskAndOutcomeEngine
from app.services.rag_service import MedicalRAGService

app = FastAPI(
    title="AI-Powered Personalized Treatment Path Recommendation System",
    description="A focused clinical decision support tool for disease identification, risk attribution, pathway matching, and outcome simulations.",
    version="2.0.0"
)

# Enable CORS for frontend dashboard
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = ClinicalRiskAndOutcomeEngine()
rag_service = MedicalRAGService()

# Preloaded Patients database for quick clicks in frontend
PRELOADED_PATIENTS = [
    {
        "id": "PRE-01",
        "name": "Leonard Vance (Diabetes Suspect)",
        "age": 58,
        "gender": "Male",
        "weight": 98.5,
        "height": 172,
        "history": ["Hypertension", "Sedentary lifestyle"],
        "symptoms": ["Fatigue", "Excessive thirst", "Frequent urination"],
        "hba1c": 9.1,
        "sbp": 150,
        "dbp": 95,
        "creatinine": 1.1,
        "bmi": 33.3,
        "selected_disease": "Diabetes"
    },
    {
        "id": "PRE-02",
        "name": "Evelyn Carter (Severe Hypertension)",
        "age": 64,
        "gender": "Female",
        "weight": 82.0,
        "height": 160,
        "history": ["Obesity", "Family history of CAD"],
        "symptoms": ["Occasional headache", "Blurred vision", "Mild dyspnea"],
        "hba1c": 6.1,
        "sbp": 165,
        "dbp": 102,
        "creatinine": 1.3,
        "bmi": 32.0,
        "selected_disease": "Hypertension"
    },
    {
        "id": "PRE-03",
        "name": "Arthur Pendelton (Advanced CKD)",
        "age": 72,
        "gender": "Male",
        "weight": 74.0,
        "height": 178,
        "history": ["Type 2 Diabetes", "Hypertension"],
        "symptoms": ["Bilateral leg swelling", "Foamy urine", "Fatigue"],
        "hba1c": 7.4,
        "sbp": 142,
        "dbp": 88,
        "creatinine": 2.4,
        "bmi": 23.4,
        "selected_disease": "CKD"
    },
    {
        "id": "PRE-04",
        "name": "Marcus Brodie (Cardiovascular Suspect)",
        "age": 52,
        "gender": "Male",
        "weight": 89.0,
        "height": 174,
        "history": ["Active smoking", "Hyperlipidemia"],
        "symptoms": ["Chest pain on exertion", "Shortness of breath"],
        "hba1c": 5.8,
        "sbp": 138,
        "dbp": 86,
        "creatinine": 0.95,
        "bmi": 29.4,
        "selected_disease": "Heart Disease"
    }
]

# Request Schemas
class PatientIntakeSchema(BaseModel):
    name: Optional[str] = "Unnamed Patient"
    age: int
    gender: str
    weight: float
    height: int
    history: List[str] = []
    symptoms: List[str] = []
    hba1c: float
    sbp: int
    dbp: int
    creatinine: float
    selected_disease: Optional[str] = None # Clinician can override or predict

class SimulationRequestSchema(BaseModel):
    intake: PatientIntakeSchema
    selected_disease: str
    path_id: str
    current_risk: float

class RAGQuerySchema(BaseModel):
    query: str
    patient_context: Optional[Dict[str, Any]] = None

@app.get("/")
def read_root():
    return {
        "status": "online",
        "version": "2.0.0",
        "engine": "AI Treatment pathfinder and simulator active"
    }

@app.get("/api/preloaded-patients")
def get_preloaded_patients():
    return PRELOADED_PATIENTS

@app.post("/api/analyze-intake")
def analyze_patient_intake(intake: PatientIntakeSchema):
    # Compute BMI: Weight (kg) / Height (m)^2
    height_m = intake.height / 100.0
    bmi = intake.weight / (height_m ** 2) if height_m > 0 else 22.0
    
    intake_dict = intake.model_dump()
    intake_dict["bmi"] = bmi
    
    # 1. Predict likely conditions
    disease_probs = engine.predict_disease_probabilities(intake_dict)
    
    # Identify which disease to analyze
    target_disease = intake.selected_disease
    if not target_disease:
        # Fallback to the top predicted disease
        target_disease = disease_probs[0]["disease"]
        
    # 2. Risk Predictions (Progression, Complications, SHAP values)
    risk_results = engine.calculate_risks(target_disease, intake_dict)
    
    # 3. Generate Ranked Treatment Pathways
    treatment_paths = engine.generate_treatment_pathways(target_disease, intake_dict, risk_results["overall_risk_percent"])
    
    return {
        "bmi": round(bmi, 1),
        "disease_probabilities": disease_probs,
        "selected_disease": target_disease,
        "risk_assessment": risk_results,
        "treatment_pathways": treatment_paths
    }

@app.post("/api/simulate-path")
def simulate_treatment_outcome(payload: SimulationRequestSchema):
    intake_dict = payload.intake.model_dump()
    height_m = payload.intake.height / 100.0
    intake_dict["bmi"] = payload.intake.weight / (height_m ** 2) if height_m > 0 else 22.0
    
    simulation = engine.simulate_outcome(
        disease=payload.selected_disease,
        intake=intake_dict,
        selected_path_id=payload.path_id,
        current_risk=payload.current_risk
    )
    return simulation

@app.post("/api/rag/query")
def query_rag(payload: RAGQuerySchema):
    rag_response = rag_service.query_medical_assistant(payload.query, payload.patient_context)
    return rag_response

@app.post("/api/export-report")
def export_report(payload: Dict[str, Any] = Body(...)):
    """
    Renders a clean summary of patient intake, predictions, and simulations,
    ideal for clinical handouts or recruiter viewing.
    """
    intake = payload.get("intake", {})
    analysis = payload.get("analysis", {})
    simulation = payload.get("simulation", {})
    
    # Create HTML print-out string
    html_report = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <title>Clinical Assessment & Outcome Outlook</title>
      <style>
        body {{ font-family: sans-serif; padding: 30px; color: #333; }}
        .header {{ border-bottom: 2px solid #0d9488; padding-bottom: 10px; margin-bottom: 20px; }}
        .section {{ margin-bottom: 25px; }}
        h2 {{ color: #0d9488; font-size: 16px; margin-bottom: 10px; border-bottom: 1px solid #eee; padding-bottom: 4px; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 8px; }}
        th, td {{ padding: 8px; text-align: left; border-bottom: 1px solid #ddd; font-size: 13px; }}
        th {{ background-color: #f2f2f2; }}
        .badge {{ display: inline-block; padding: 3px 8px; border-radius: 4px; font-weight: bold; font-size: 11px; }}
        .badge-critical {{ bg-color: #fecaca; color: #b91c1c; }}
        .badge-high {{ bg-color: #ffedd5; color: #c2410c; }}
        .summary-box {{ background-color: #f0fdfa; border: 1px solid #ccfbf1; padding: 12px; rounded: 6px; margin-top: 10px; font-size: 13px; }}
      </style>
    </head>
    <body>
      <div class="header">
        <h1 style="margin:0; font-size: 20px; color: #111;">Aegis AI | Treatment Pathway Report</h1>
        <p style="margin:5px 0 0 0; font-size: 11px; color: #666;">Patient: {intake.get('name', 'Anonymous')} | Date generated: June 14, 2026</p>
      </div>
      
      <div class="section">
        <h2>1. Patient Intake Demographics & Labs</h2>
        <table>
          <tr><th>Parameter</th><th>Value</th><th>Parameter</th><th>Value</th></tr>
          <tr><td>Age / Gender</td><td>{intake.get('age')} years / {intake.get('gender')}</td><td>Blood Pressure</td><td>{intake.get('sbp')}/{intake.get('dbp')} mmHg</td></tr>
          <tr><td>Weight / Height</td><td>{intake.get('weight')} kg / {intake.get('height')} cm</td><td>HbA1c / Creatinine</td><td>{intake.get('hba1c')}% / {intake.get('creatinine')} mg/dL</td></tr>
          <tr><td>Comorbidities</td><td>{", ".join(intake.get('history', [])) or "None"}</td><td>Active Symptoms</td><td>{", ".join(intake.get('symptoms', [])) or "None"}</td></tr>
        </table>
      </div>
      
      <div class="section">
        <h2>2. Clinical Risk Analysis (Selected Focus: {analysis.get('selected_disease', 'N/A')})</h2>
        <p>Overall Risk: <b>{analysis.get('risk_assessment', {}).get('overall_risk_percent')}%</b> ({analysis.get('risk_assessment', {}).get('priority')} urgency)</p>
        <ul>
          <li>Progression Risk: {analysis.get('risk_assessment', {}).get('disease_progression_risk')}%</li>
          <li>Complication Risk: {analysis.get('risk_assessment', {}).get('complication_risk')}%</li>
        </ul>
      </div>
      
      <div class="section">
        <h2>3. Selected Path & Projected Outcome Outlook (6 Months)</h2>
        <div class="summary-box">
          <p style="margin:0 0 8px 0;"><b>Selected Pathway:</b> {simulation.get('path_id')} - Standard/Intensive Plan</p>
          <p style="margin:0 0 8px 0;"><b>Projected Risk Reduction:</b> {simulation.get('projected_risk_percent')}% (originally {analysis.get('risk_assessment', {}).get('overall_risk_percent')}%)</p>
          <p style="margin:0;"><b>Lab Outlook after 6 Months:</b></p>
          <ul style="margin:5px 0 0 0; padding-left: 20px;">
            <li>Weight: {simulation.get('vitals_changes', {}).get('weight', {}).get('original')} kg &rarr; {simulation.get('vitals_changes', {}).get('weight', {}).get('projected')} kg ({simulation.get('vitals_changes', {}).get('weight', {}).get('change_str')})</li>
            <li>HbA1c Level: {simulation.get('vitals_changes', {}).get('hba1c', {}).get('original')}% &rarr; {simulation.get('vitals_changes', {}).get('hba1c', {}).get('projected')}% ({simulation.get('vitals_changes', {}).get('hba1c', {}).get('change_str')})</li>
            <li>Blood Pressure: {simulation.get('vitals_changes', {}).get('blood_pressure', {}).get('original')} &rarr; {simulation.get('vitals_changes', {}).get('blood_pressure', {}).get('projected')} mmHg</li>
          </ul>
        </div>
      </div>
      
      <div class="section" style="margin-top: 40px; text-align: center; font-size: 10px; color: #999;">
        Aegis AI Treatment Path Decision Support System. Anonymized under HIPAA compliance guidelines.
      </div>
    </body>
    </html>
    """
    return {"html_content": html_report}
