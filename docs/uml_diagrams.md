# UML Diagrams: Aegis AI Clinical Workstation

This document contains the visual UML diagrams representing the architecture, behaviors, classes, and workflows of the **AI-Powered Personalized Treatment Path Recommendation System**.

---

## 1. Use Case Diagram
Describes user interactions with the system boundary.

```mermaid
graph TD
    subgraph Actor: Clinician
        C[Clinician / Physician]
    end
    subgraph Actor: System Administrator
        A[Developer / Admin]
    end
    subgraph Aegis AI Workstation Boundary
        UC1((Select Preloaded Profile))
        UC2((Enter Patient Intake & Labs))
        UC3((View Condition Probabilities))
        UC4((Analyze Risk & Urgency))
        UC5((View SHAP Attributions))
        UC6((Select Treatment Pathway))
        UC7((Simulate 6-Month Trajectory))
        UC8((Query AI Copilot RAG))
        UC9((Export Clinical PDF Report))
        UC10((Maintain Guidelines & DB))
    end
    C --> UC1
    C --> UC2
    C --> UC3
    C --> UC4
    C --> UC5
    C --> UC6
    C --> UC7
    C --> UC8
    C --> UC9
    A --> UC10
```

---

## 2. Sequence Diagram
Traces the chronological data flow of a clinical workstation session.

```mermaid
sequenceDiagram
    autonumber
    actor Clinician
    participant UI as Next.js Dashboard UI
    participant API as FastAPI Router (main.py)
    participant ML as ML Risk Engine (risk_models.py)
    participant RAG as Medical RAG Service (rag_service.py)

    Clinician->>UI: Selects Patient or Enters Labs
    UI->>API: POST /api/analyze-intake (intake payload)
    API->>ML: predict_disease_probabilities(intake)
    ML-->>API: disease probabilities list
    API->>ML: calculate_risks(disease, intake)
    ML-->>API: risk metrics & SHAP attributions
    API->>ML: generate_treatment_pathways(disease, intake, risk)
    ML-->>API: ranked pathways (Path A/B/C)
    API-->>UI: Complete analysis payload
    UI->>Clinician: Renders Probabilities, Risks, SHAP Bars & Paths

    Clinician->>UI: Selects Pathway & Triggers Simulation
    UI->>API: POST /api/simulate-path (simulation payload)
    API->>ML: simulate_outcome(disease, intake, path_id, risk)
    ML-->>API: 6-month projected vitals & risk drop
    API-->>UI: Simulation results
    UI->>Clinician: Displays 6-Month Prognosis forecast

    Clinician->>UI: Enters query in Copilot (e.g. 'Can I eat rice?')
    UI->>API: POST /api/rag/query (query + context)
    API->>RAG: query_medical_assistant(query, context)
    RAG->>RAG: classify_intent(query)
    Note over RAG: Runs lab constraint overrides (creatinine, HbA1c, BP)
    RAG-->>API: Response payload (intent, reasoning logs, text response)
    API-->>UI: Copilot response payload
    UI->>Clinician: Displays response & Collapsible Thinking Process
```

---

## 3. Class Diagram
Represents the structural attributes, methods, and schemas.

```mermaid
classDiagram
    class PathfinderDashboard {
        +PatientIntake intake
        +number bmi
        +DiseaseProb[] diseaseProbs
        +RiskAssessment riskAssessment
        +TreatmentPath[] treatmentPaths
        +SimulationResult simulation
        +runAnalysis(currentIntake)
        +runSimulation(currentIntake, disease, pathId, risk)
        +queryRAG(query, patient_context)
    }

    class PatientIntakeSchema {
        +string name
        +int age
        +string gender
        +float weight
        +int height
        +string[] history
        +string[] symptoms
        +float hba1c
        +int sbp
        +int dbp
        +float creatinine
        +string selected_disease
    }

    class ClinicalRiskAndOutcomeEngine {
        +string[] supported_diseases
        +predict_disease_probabilities(intake)
        +calculate_risks(disease, intake)
        +generate_treatment_pathways(disease, intake, risk)
        +simulate_outcome(disease, intake, path_id, current_risk)
    }

    class MedicalRAGService {
        +dict guidelines
        +dict food_db
        +classify_intent(query)
        +query_medical_assistant(query, context)
    }

    PathfinderDashboard ..> PatientIntakeSchema : validated by
    PathfinderDashboard --> ClinicalRiskAndOutcomeEngine : calls via API
    PathfinderDashboard --> MedicalRAGService : calls via API
```

---

## 4. Activity Diagram
Defines the control flow from data ingestion to report export.

```mermaid
stateDiagram-v2
    [*] --> StartSession
    StartSession --> LoadPreloads : Fetch /api/preloaded-patients
    LoadPreloads --> IntakeSelect : Clinician selects profile or enters manual labs
    IntakeSelect --> RunAnalysis : Click "Analyze Patient Intake"
    RunAnalysis --> CheckValidation : Validation checks
    CheckValidation --> PredictCondition : Yes
    CheckValidation --> IntakeSelect : No (Display Errors)
    PredictCondition --> CalculateRisks : Compute overall risk & complications
    CalculateRisks --> GenerateSHAP : Local explainability attributions
    GenerateSHAP --> RankPathways : Staging & success rankings (Path-A/B/C)
    RankPathways --> AutoSelectOptimal : Select optimal path (Path-B if high-risk)
    AutoSelectOptimal --> SimulateTraject : Project 6-month vitals
    SimulateTraject --> RenderDashboard : Update UI widgets
    
    state RenderDashboard {
        [*] --> IdleState
        IdleState --> UserChat : Input query in Copilot
        UserChat --> ClassifyIntent : Route query
        ClassifyIntent --> CheckLabs : Parse lab overrides
        CheckLabs --> FormulateResponse : Generate dynamic feedback
        FormulateResponse --> UpdateChatHistory : Display message + Thinking process
        UpdateChatHistory --> IdleState
        
        IdleState --> ExportReport : Click "Export Assessment Report"
        ExportReport --> PrintHandout : Render PDF/HTML handout
        PrintHandout --> IdleState
    }
    
    RenderDashboard --> [*] : Close Workstation
```
