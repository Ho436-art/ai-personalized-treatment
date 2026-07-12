# Project Handoff Guide: AI-Powered Personalized Treatment Path System

This document is a complete architectural record and developer guide for the **AI-Powered Personalized Treatment Path Recommendation System**. It details how the project is built, the purpose of each module, and how to add, modify, or delete features in the future.

---

## 1. System Overview & Architecture

The application is structured as a decoupled clinical decision support system:
* **Frontend**: Next.js (TypeScript, React, Tailwind CSS) renders a single-page clinician workstation.
* **Backend**: FastAPI (Python) serves predictions, simulations, and context-aware RAG query responses.

```mermaid
graph TD
    %% Frontend Interaction
    A[Clinician Input Form] -->|1. Submit Labs/Symptoms| B[FastAPI: /api/analyze-intake]
    
    %% Backend Analysis
    B -->|2. Classifier| C[Disease Predictor Engine]
    B -->|3. XGBoost Simulation| D[Clinical Risk Engine]
    B -->|4. Guideline Lookup| E[Pathway Recommendation Engine]
    D -->|Calculate Drivers| F[SHAP Explainability Analyzer]
    
    %% Simulation & Copilot
    A -->|5. Trigger Pathway| G[FastAPI: /api/simulate-path]
    G -->|6. Forecast Vitals| H[Outcome Simulator Engine]
    
    %% RAG Assistant
    I[AI Healthcare Copilot Chat] -->|7. Ask Question + Context| J[FastAPI: /api/rag/query]
    J -->|8. Match Intent & Labs| K[Medical RAG Service]
    
    %% Output to UI
    C & D & E & F & H & K -->|Render Workstation| L[Next.js Workspace UI]
    L -->|9. PDF Export| M[FastAPI: /api/export-report]
```

### 💡 Key Design Decisions
1. **Stateless Backend**: The backend is stateless. When the user queries the AI Copilot, the frontend grabs the current patient inputs, risks, and simulated vitals from the active state, and sends them in the request body as `patient_context`. This keeps the API extremely fast and avoids keeping state in a database.
2. **Clinical Rules Engine**: The risk prediction, SHAP attribution, and 6-month simulation are modeled using deterministic clinical formulas in Python. This ensures consistency, reproducibility, and prevents hallucinations during demonstrations.

---

## 2. File Directory & Responsibility Log

Here is the inventory of active files you will interact with if you make future updates:

### 🖥️ Frontend Files
* **[page.tsx](file:///C:/Users/harin/Documents/ai-personalized-treatment/frontend/src/app/page.tsx)**: The entire workspace dashboard. It manages the state for:
  1. Patient Intake form inputs.
  2. Preloaded demo profiles loader.
  3. Risk graphs and SHAP horizontal bar visualizations.
  4. 6-Month Prognosis outcome tables.
  5. The AI Copilot Chat Drawer, which parses the assistant's logs and renders a collapsible **🧠 Show Copilot Thinking Process** container.
* **[globals.css](file:///C:/Users/harin/Documents/ai-personalized-treatment/frontend/src/app/globals.css)**: Holds the layout theme variables and custom Tailwind color overrides (utilizing slate-dark aesthetics, glassmorphic panel cards, and custom radial progress gauges).

### ⚙️ Backend Files
* **[main.py](file:///C:/Users/harin/Documents/ai-personalized-treatment/backend/app/main.py)**: The FastAPI router definitions. Binds the endpoints:
  * `/api/preloaded-patients` (GET): Sends demo profiles for quick clicking.
  * `/api/analyze-intake` (POST): Runs the disease predictor, risk assessment, and treatment pathways.
  * `/api/simulate-path` (POST): Simulates 6-month vitals and risk reductions.
  * `/api/rag/query` (POST): Connects to the RAG copilot.
  * `/api/export-report` (POST): Generates a printable HTML/CSS format of the patient's record.
* **[risk_models.py](file:///C:/Users/harin/Documents/ai-personalized-treatment/backend/app/models/risk_models.py)**: The core clinical engine containing:
  * [ClinicalRiskAndOutcomeEngine.predict_disease_probabilities](file:///C:/Users/harin/Documents/ai-personalized-treatment/backend/app/models/risk_models.py#L12): Computes probabilities based on labs and symptoms.
  * [ClinicalRiskAndOutcomeEngine.calculate_risks](file:///C:/Users/harin/Documents/ai-personalized-treatment/backend/app/models/risk_models.py#L66): Generates progression and complication risk scores and SHAP attributions.
  * [ClinicalRiskAndOutcomeEngine.generate_treatment_pathways](file:///C:/Users/harin/Documents/ai-personalized-treatment/backend/app/models/risk_models.py#L171): Creates standard, intensive, and lifestyle-only guidelines.
  * [ClinicalRiskAndOutcomeEngine.simulate_outcome](file:///C:/Users/harin/Documents/ai-personalized-treatment/backend/app/models/risk_models.py#L313): Computes the 6-month vital projections.
* **[rag_service.py](file:///C:/Users/harin/Documents/ai-personalized-treatment/backend/app/services/rag_service.py)**: The AI Healthcare Copilot implementation containing:
  * [MedicalRAGService.classify_intent](file:///C:/Users/harin/Documents/ai-personalized-treatment/backend/app/services/rag_service.py#L163): Classifies queries into 7 clinical categories.
  * [MedicalRAGService.query_medical_assistant](file:///C:/Users/harin/Documents/ai-personalized-treatment/backend/app/services/rag_service.py#L204): Dynamically checks patient labs to output personalized warnings.

---

## 3. How the AI Copilot Workflows Work

The copilot uses a two-step logic process to generate replies:
1. **Intent Classification**: Classifies the query using regex-based keyword boundaries into one of seven intents:
   * `Simple_Language`: Matches phrases like *"explain like I'm 10"*, *"simple terms"*.
   * `Doctor_Referral`: Matches *"doctor"*, *"specialist"*, *"hospital"*, *"how often should I get tested"*.
   * `Treatment`: Matches *"why was this path selected"*, *"side effects"*, *"medication"*.
   * `Risk`: Matches *"why is my risk"*, *"explain risk"*, *"reduce risk"*.
   * `Lifestyle`: Matches *"diet"*, *"eat"*, *"food"*, *"exercise"*, *"rice"*, *"fruits"*, or specific food nouns.
   * `Education`: Matches *"what is"*, *"define"*, *"explain [disease/lab]"*.
   * `General` (Fallback): Handles special lifestyle questions (anxiety/concern, travel, gym safety, fasting, surgery staging, prognosis).

2. **Lab Override Logic**: Inside each handler, the code cross-references the user's active context parameters:
   * **Food Warnings**: Evaluates if patient's `creatinine > 1.2` when checking potassium-rich foods (Banana, Orange, Chocolate) or phosphorus foods (Coke, Ice Cream), triggering hyperkalemia or kidney warnings. It checks `hba1c > 8.0` for sugar alerts, `sbp > 140` for salt alerts, and `bmi >= 30.0` for obesity warnings.
   * **Specialist Referrals**: Recommends an Endocrinologist if `hba1c > 9.0`, a Bariatric Surgeon if `bmi > 40.0`, a Nephrologist if `creatinine > 1.2` (with high-urgency staging if `creatinine >= 2.0`), or a Cardiologist if Stage 2 BP (`sbp >= 160`) or Heart Disease is present.

---

## 4. Developer Instruction Playbook: How to Modify the Project

### 🥗 A. How to Add a New Food to the Database
If you want to support a new food item (e.g. "Spinach" or "Coffee"):
1. Open [rag_service.py](file:///C:/Users/harin/Documents/ai-personalized-treatment/backend/app/services/rag_service.py#L19).
2. Locate the `self.food_db` dictionary in `__init__`.
3. Add a new lower-case key for your food containing its details:
   ```python
   "spinach": {
       "name": "Spinach",
       "gi": "Extremely Low (≈ 15)",
       "category": "Iron-rich, Low-potassium / Moderate-potassium vegetable",
       "effects": "Provides rich iron and fiber, but contains oxalates and potassium.",
       "diabetes_obesity_recommendation": "Highly recommended. Extremely low calorie and low glycemic load.",
       "hypertension_heart_recommendation": "Recommended. High magnesium content helps lower blood pressure.",
       "ckd_recommendation": "🚨 Limit portions. High in potassium and oxalates, which can cause kidney stone formation or elevate serum potassium if renal function is severely compromised.",
       "general_recommendation": "A highly nutritious leafy green to include in your daily diet."
   }
   ```
4. Update the keywords in the `Lifestyle` classification check inside [classify_intent](file:///C:/Users/harin/Documents/ai-personalized-treatment/backend/app/services/rag_service.py#L191) if needed, though most foods are automatically processed as long as they appear in the query and match keys in `self.food_db`.

### 🩺 B. How to Add a New Disease Focus
To add a new condition (e.g., "COPD" or "Asthma"):
1. Open [risk_models.py](file:///C:/Users/harin/Documents/ai-personalized-treatment/backend/app/models/risk_models.py#L10) and add `"COPD"` to `self.supported_diseases`.
2. Update [predict_disease_probabilities](file:///C:/Users/harin/Documents/ai-personalized-treatment/backend/app/models/risk_models.py#L12) to calculate the likelihood of COPD based on age, symptoms (e.g., "shortness of breath", "cough"), and history (e.g., "smoking").
3. Update [calculate_risks](file:///C:/Users/harin/Documents/ai-personalized-treatment/backend/app/models/risk_models.py#L66) to add a `elif disease == "COPD"` branch calculating progression and complication risk.
4. Update [generate_treatment_pathways](file:///C:/Users/harin/Documents/ai-personalized-treatment/backend/app/models/risk_models.py#L171) to define therapeutic paths (e.g., Bronchodilators, pulmonary rehab).
5. Update [simulate_outcome](file:///C:/Users/harin/Documents/ai-personalized-treatment/backend/app/models/risk_models.py#L313) to model outcomes (such as improvements in shortness of breath or stabilized SpO2).

### 🤖 C. How to Swap the Custom Rules with a Live LLM (Gemini / OpenAI API)
If you want to replace the hardcoded template replies with a real LLM in the future:
1. Install your SDK in the backend: `pip install google-genai` or `pip install openai`.
2. Open [rag_service.py](file:///C:/Users/harin/Documents/ai-personalized-treatment/backend/app/services/rag_service.py#L204).
3. Import the client and initialize it.
4. Replace the routing in `query_medical_assistant` with an API call passing the complete `patient_context` inside a system prompt:
   ```python
   def query_medical_assistant(self, query: str, context: dict = None):
       # 1. Format the active patient details into a string
       patient_details = f"""
       Patient Name: {context.get('intake', {}).get('name')}
       Age/Gender: {context.get('intake', {}).get('age')} / {context.get('intake', {}).get('gender')}
       HbA1c: {context.get('intake', {}).get('hba1c')}%
       Creatinine: {context.get('intake', {}).get('creatinine')} mg/dL
       Blood Pressure: {context.get('intake', {}).get('sbp')}/{context.get('intake', {}).get('dbp')} mmHg
       Selected Disease Focus: {context.get('selected_disease')}
       Current Risk: {context.get('risk_assessment', {}).get('overall_risk_percent')}%
       """
       
       # 2. Build the system prompt instruction
       system_instruction = f"You are a clinical AI Copilot. Here is the patient details:\n{patient_details}\nAnswer the query."
       
       # 3. Call the API
       response = client.models.generate_content(
           model='gemini-2.5-flash',
           contents=query,
           config=types.GenerateContentConfig(system_instruction=system_instruction)
       )
       
       return {
           "intent": "LLM_Generated",
           "reasoning": "Routed to live Gemini model with full patient context injected.",
           "response": response.text
       }
   ```

### 📋 D. How to Add a New Form Input (e.g. Heart Rate or Cholesterols)
1. **Backend**:
   * Open [main.py](file:///C:/Users/harin/Documents/ai-personalized-treatment/backend/app/main.py#L98) and update `PatientIntakeSchema` to include the new field (e.g., `heart_rate: int = 72`).
   * Pass it into your model engines inside `risk_models.py`.
2. **Frontend**:
   * Open [page.tsx](file:///C:/Users/harin/Documents/ai-personalized-treatment/frontend/src/app/page.tsx#L6).
   * Update the `PatientIntake` TypeScript interface.
   * Add a new input control (input box or slider) in the HTML form JSX area around step 1.
   * Bind the value to the `intake` state variable.
