import numpy as np

class ClinicalRiskAndOutcomeEngine:
    """
    Reworked ML engine focusing strictly on Disease Prediction, Risk Assessment,
    Personalized Treatment Pathway Generation, and Treatment Outcome Simulation.
    """
    def __init__(self):
        # Base coefficients for risk prediction based on labs
        self.supported_diseases = ["Diabetes", "Hypertension", "CKD", "Heart Disease", "Obesity"]

    def predict_disease_probabilities(self, intake):
        """
        Calculates probabilities of having each condition based on symptoms and lab inputs.
        """
        age = intake.get("age", 50)
        bmi = intake.get("bmi", 25.0)
        hba1c = intake.get("hba1c", 5.5)
        sbp = intake.get("sbp", 120)
        dbp = intake.get("dbp", 80)
        creatinine = intake.get("creatinine", 0.9)
        symptoms = [s.lower() for s in intake.get("symptoms", [])]
        history = [h.lower() for h in intake.get("history", [])]

        probs = {}

        # 1. Type 2 Diabetes
        diab_score = (hba1c - 5.5) * 20.0 + (bmi - 25.0) * 1.5
        if "excessive thirst" in symptoms or "frequent urination" in symptoms:
            diab_score += 25
        if "fatigue" in symptoms:
            diab_score += 10
        probs["Diabetes"] = min(max(diab_score, 5.0), 98.0)

        # 2. Hypertension
        hyp_score = (sbp - 110) * 1.2 + (dbp - 70) * 1.5 + (bmi - 25.0) * 0.8
        if "headache" in symptoms or "blurred vision" in symptoms:
            hyp_score += 15
        probs["Hypertension"] = min(max(hyp_score, 5.0), 98.0)

        # 3. CKD (Chronic Kidney Disease)
        ckd_score = (creatinine - 0.7) * 45.0 + (age - 50) * 0.4
        if "foamy urine" in symptoms or "swelling" in symptoms:
            ckd_score += 30
        if "diabetes" in history or probs["Diabetes"] > 70:
            ckd_score += 15
        probs["CKD"] = min(max(ckd_score, 3.0), 95.0)

        # 4. Heart Disease
        hd_score = (sbp - 120) * 0.8 + (bmi - 25.0) * 1.2 + (age - 45) * 0.6
        if "chest pain" in symptoms or "shortness of breath" in symptoms or "short breath" in symptoms:
            hd_score += 35
        if "smoking" in history or "hypertension" in history or probs["Hypertension"] > 75:
            hd_score += 15
        probs["Heart Disease"] = min(max(hd_score, 4.0), 96.0)

        # 5. Obesity
        ob_score = (bmi - 25.0) * 5.0
        probs["Obesity"] = min(max(ob_score, 2.0), 99.0)

        # Sort and return rounded values
        sorted_probs = [{"disease": d, "probability": round(probs[d], 1)} for d in self.supported_diseases]
        sorted_probs = sorted(sorted_probs, key=lambda x: x["probability"], reverse=True)
        return sorted_probs

    def calculate_risks(self, disease, intake):
        """
        Predicts disease-specific progression and complication risks.
        """
        age = intake.get("age", 50)
        bmi = intake.get("bmi", 25.0)
        hba1c = intake.get("hba1c", 5.5)
        sbp = intake.get("sbp", 120)
        dbp = intake.get("dbp", 80)
        creatinine = intake.get("creatinine", 0.9)

        risk_factors = []
        overall_risk_score = 30.0

        if disease == "Diabetes":
            prog_score = (hba1c - 5.5) * 12.0 + (bmi - 25) * 0.8 + (age - 45) * 0.2
            comp_score = (hba1c - 5.5) * 9.0 + (creatinine - 0.8) * 18.0
            overall_risk_score = (prog_score + comp_score) / 2
            
            # Attributions for XAI
            risk_factors = [
                {"feature": "HbA1c Level", "value": round((hba1c - 5.7) / 4.0 * 45, 1)},
                {"feature": "Body Mass Index (BMI)", "value": round((bmi - 25.0) / 15.0 * 20, 1)},
                {"feature": "Age Factor", "value": round((age - 45) / 40.0 * 15, 1)},
                {"feature": "Systolic BP Contribution", "value": round((sbp - 120) / 60.0 * 10, 1)}
            ]

        elif disease == "Hypertension":
            prog_score = (sbp - 120) * 0.9 + (dbp - 80) * 1.3 + (bmi - 25) * 0.5
            comp_score = (sbp - 120) * 0.7 + (age - 45) * 0.4
            overall_risk_score = (prog_score + comp_score) / 2
            
            risk_factors = [
                {"feature": "Blood Pressure (SBP/DBP)", "value": round((sbp - 120) / 50.0 * 50 + (dbp - 80) / 30.0 * 20, 1)},
                {"feature": "Body Mass Index (BMI)", "value": round((bmi - 25.0) / 15.0 * 15, 1)},
                {"feature": "Age Factor", "value": round((age - 45) / 40.0 * 10, 1)}
            ]

        elif disease == "CKD":
            prog_score = (creatinine - 0.8) * 45.0 + (age - 50) * 0.3
            comp_score = (creatinine - 0.8) * 30.0 + (hba1c - 5.5) * 4.0
            overall_risk_score = (prog_score + comp_score) / 2
            
            risk_factors = [
                {"feature": "Serum Creatinine", "value": round((creatinine - 0.8) / 2.0 * 60, 1)},
                {"feature": "HbA1c Blood Sugar", "value": round((hba1c - 5.5) / 4.0 * 15, 1)},
                {"feature": "Age Factor", "value": round((age - 50) / 35.0 * 10, 1)},
                {"feature": "Blood Pressure", "value": round((sbp - 120) / 50.0 * 8, 1)}
            ]

        elif disease == "Heart Disease":
            prog_score = (sbp - 120) * 0.8 + (bmi - 25) * 0.9 + (age - 45) * 0.4
            comp_score = (sbp - 120) * 0.6 + (hba1c - 5.5) * 3.0
            overall_risk_score = (prog_score + comp_score) / 2
            
            risk_factors = [
                {"feature": "Systolic BP", "value": round((sbp - 120) / 50.0 * 40, 1)},
                {"feature": "Body Mass Index (BMI)", "value": round((bmi - 25.0) / 15.0 * 25, 1)},
                {"feature": "Age Factor", "value": round((age - 45) / 40.0 * 20, 1)},
                {"feature": "Blood Glucose (HbA1c)", "value": round((hba1c - 5.5) / 4.0 * 10, 1)}
            ]
        else: # Obesity
            prog_score = (bmi - 25) * 4.0
            comp_score = (bmi - 25) * 2.5 + (sbp - 120) * 0.3
            overall_risk_score = (prog_score + comp_score) / 2
            
            risk_factors = [
                {"feature": "Body Mass Index (BMI)", "value": round((bmi - 25.0) / 15.0 * 75, 1)},
                {"feature": "Blood Pressure", "value": round((sbp - 120) / 50.0 * 10, 1)},
                {"feature": "Age Factor", "value": round((age - 45) / 40.0 * 8, 1)}
            ]

        # Standardize range
        overall_risk_score = min(max(overall_risk_score, 10.0), 98.0)
        
        # Risk classification
        if overall_risk_score >= 75.0:
            priority = "CRITICAL"
        elif overall_risk_score >= 50.0:
            priority = "HIGH"
        elif overall_risk_score >= 30.0:
            priority = "MEDIUM"
        else:
            priority = "LOW"

        # Generate attributions
        # Ensure we have a base value
        base_value = 25.0
        # Normalize attributions to sum roughly to overall_risk_score - base_value
        sum_attr = sum(f["value"] for f in risk_factors)
        diff = overall_risk_score - base_value
        if sum_attr > 0:
            for f in risk_factors:
                f["value"] = round(f["value"] * (diff / sum_attr), 2)

        return {
            "disease": disease,
            "overall_risk_percent": round(overall_risk_score, 1),
            "priority": priority,
            "disease_progression_risk": round(min(max(prog_score, 5.0), 98.0), 1),
            "complication_risk": round(min(max(comp_score, 5.0), 98.0), 1),
            "shap_base_value": base_value,
            "shap_contributions": risk_factors
        }

    def generate_treatment_pathways(self, disease, intake, risk_score):
        """
        Generates three therapeutic pathways (A: Standard/Pharma, B: Intensive Comb, C: Lifestyle)
        and success metrics based on clinical guidelines.
        """
        # Baseline success values modified by risk severity
        # High risk patient needs intensive combined path to succeed
        is_high_risk = risk_score > 60.0
        
        paths = []
        
        if disease == "Diabetes":
            paths = [
                {
                    "path_id": "Path-A",
                    "name": "Standard Pharmacotherapy Regimen",
                    "therapies": ["Metformin 500mg BID", "Dietary glycemic control", "Basic Aerobic Plan"],
                    "success_score": 76 if is_high_risk else 85,
                    "description": "Standard first-line medication focusing on insulin sensitivity and standard diet control."
                },
                {
                    "path_id": "Path-B",
                    "name": "Intensive Combined Pathway",
                    "therapies": ["Metformin 1000mg BID", "Basal Insulin (Glargine 10U QD)", "Strict Low-Carb Nutrition", "Weekly outcome tracker"],
                    "success_score": 89 if is_high_risk else 78,
                    "description": "Recommended for high HbA1c levels. Directly supplements pancreatic activity and enforces strict diet."
                },
                {
                    "path_id": "Path-C",
                    "name": "Lifestyle-Only Intervention",
                    "therapies": ["Strict low-carb diet", "Structured exercise 150m/wk", "Weight monitoring QD"],
                    "success_score": 45 if is_high_risk else 68,
                    "description": "Non-pharmaceutical pathway. Suitable for mild hyperglycemia; high failure risk in advanced progression."
                }
            ]
        elif disease == "Hypertension":
            paths = [
                {
                    "path_id": "Path-A",
                    "name": "Standard Anti-Hypertensive Regimen",
                    "therapies": ["Lisinopril 10mg QD", "Sodium restriction (<2g/day)", "Moderate aerobic plan"],
                    "success_score": 74 if is_high_risk else 84,
                    "description": "Standard ACE-inhibitor pathway to dilate blood vessels and protect renal functions."
                },
                {
                    "path_id": "Path-B",
                    "name": "Intensive Dual Agent Pathway",
                    "therapies": ["Lisinopril 10mg QD", "Amlodipine 5mg QD", "Dash Diet", "Stress management therapy"],
                    "success_score": 88 if is_high_risk else 72,
                    "description": "Combines ACE-inhibitor and Calcium Channel Blocker for double-action vessel dilation."
                },
                {
                    "path_id": "Path-C",
                    "name": "Lifestyle-Only Intervention",
                    "therapies": ["Strict dash diet", "Weight reduction plan", "Aerobic training 180m/wk"],
                    "success_score": 48 if is_high_risk else 65,
                    "description": "Useful for borderline hypertension. Relies entirely on sodium reduction and cardiorespiratory health."
                }
            ]
        elif disease == "CKD":
            paths = [
                {
                    "path_id": "Path-A",
                    "name": "Renoprotective Pharmacotherapy",
                    "therapies": ["Lisinopril 5mg QD (ACE)", "Protein-controlled diet (0.8g/kg/d)", "Salt reduction"],
                    "success_score": 70 if is_high_risk else 80,
                    "description": "Low-dose ACE-inhibitor to reduce pressure inside renal tubules while avoiding potassium surges."
                },
                {
                    "path_id": "Path-B",
                    "name": "Intensive Renal-Cardio Co-Management",
                    "therapies": ["Lisinopril 10mg QD", "Furosemide 20mg QD", "SGLT2 Inhibitor (Dapagliflozin)", "Strict low-potassium diet"],
                    "success_score": 85 if is_high_risk else 70,
                    "description": "Combines vessel protection, loop diuretic for volume management, and SGLT2 inhibitors for advanced filtration defense."
                },
                {
                    "path_id": "Path-C",
                    "name": "Dietary & Supportive Plan",
                    "therapies": ["Strict low-sodium, low-potassium diet", "Blood pressure tracking twice daily", "Fluid limit 1.5L/day"],
                    "success_score": 40 if is_high_risk else 55,
                    "description": "Supportive fluid and electrolyte management. Does not actively halt filtration decline but prevents complications."
                }
            ]
        elif disease == "Heart Disease":
            paths = [
                {
                    "path_id": "Path-A",
                    "name": "Standard Beta-Blocker & Statin Care",
                    "therapies": ["Metoprolol 25mg QD", "Atorvastatin 20mg QD", "Low-cholesterol Diet"],
                    "success_score": 72 if is_high_risk else 83,
                    "description": "Slows heart rate, stabilizes arterial plaque, and lowers systemic vascular resistance."
                },
                {
                    "path_id": "Path-B",
                    "name": "Aggressive Cardio-Regimen",
                    "therapies": ["Metoprolol 50mg QD", "Atorvastatin 40mg QD", "Aspirin 81mg QD", "Cardiac Rehabilitation program"],
                    "success_score": 87 if is_high_risk else 74,
                    "description": "Intensive plaque management combined with beta-blockers, anti-platelets, and monitored rehabilitation."
                },
                {
                    "path_id": "Path-C",
                    "name": "Cardiovascular Lifestyle Rehabilitation",
                    "therapies": ["Strict mediterranean diet", "Supervised walking program 5d/wk", "Smoking cessation program"],
                    "success_score": 42 if is_high_risk else 60,
                    "description": "Addresses core lifestyle risk factors. Important co-therapy, highly risky as a monotherapy in severe cases."
                }
            ]
        else: # Obesity
            paths = [
                {
                    "path_id": "Path-A",
                    "name": "Standard Medical Weight Management",
                    "therapies": ["Caloric deficit (1500 kcal/day)", "Weekly health coaching", "Active exercise 150m/wk"],
                    "success_score": 68 if is_high_risk else 78,
                    "description": "Focuses on sustained calorie deficit under monthly medical supervision."
                },
                {
                    "path_id": "Path-B",
                    "name": "Intensive Pharmacotherapy & Coaching",
                    "therapies": ["GLP-1 Receptor Agonist (Semaglutide)", "Caloric restriction (1200 kcal/day)", "Strength training 3x/wk"],
                    "success_score": 88 if is_high_risk else 75,
                    "description": "Combines satiety-regulating GLP-1 hormone therapy with strict portion control and muscle preservation."
                },
                {
                    "path_id": "Path-C",
                    "name": "Lifestyle & Diet Modification",
                    "therapies": ["Ketogenic/Low-carb diet", "General exercise plan", "Behavioral therapy"],
                    "success_score": 52 if is_high_risk else 66,
                    "description": "Purely behavioral and nutritional adjustments without pharmaceutical support."
                }
            ]

        # Sort paths: Path-B is recommended first if high risk, Path-A otherwise
        if is_high_risk:
            # Sort Path-B, then Path-A, then Path-C
            paths = sorted(paths, key=lambda x: x["path_id"] == "Path-B", reverse=True)
        else:
            # Sort Path-A, then Path-B, then Path-C
            paths = sorted(paths, key=lambda x: x["path_id"] == "Path-A", reverse=True)
            
        return paths

    def simulate_outcome(self, disease, intake, selected_path_id, current_risk):
        """
        Simulates clinical improvements (Lab values, Risk reductions) after 6 months
        on the selected treatment pathway.
        """
        age = intake.get("age", 50)
        bmi = intake.get("bmi", 25.0)
        hba1c = intake.get("hba1c", 5.5)
        sbp = intake.get("sbp", 120)
        dbp = intake.get("dbp", 80)
        creatinine = intake.get("creatinine", 0.9)
        weight = intake.get("weight", 80.0)

        # Scale parameters based on path efficacy
        if selected_path_id == "Path-B": # Intensive
            risk_reduction_ratio = 0.45 # Reduce risk by 45% (to 55% of original)
            hba1c_reduction = 2.1
            bp_sbp_reduction = 28
            bp_dbp_reduction = 15
            weight_loss_pct = 0.12 # 12% weight loss
            creatinine_adj = -0.15 if creatinine > 1.2 else 0.0
        elif selected_path_id == "Path-A": # Standard
            risk_reduction_ratio = 0.30 # Reduce risk by 30%
            hba1c_reduction = 1.3
            bp_sbp_reduction = 18
            bp_dbp_reduction = 10
            weight_loss_pct = 0.06 # 6% weight loss
            creatinine_adj = -0.05 if creatinine > 1.2 else 0.0
        else: # Lifestyle only
            risk_reduction_ratio = 0.15 # Reduce risk by 15%
            hba1c_reduction = 0.6
            bp_sbp_reduction = 8
            bp_dbp_reduction = 5
            weight_loss_pct = 0.03 # 3% weight loss
            creatinine_adj = 0.0

        # Apply simulation math (clamped to realistic floors)
        sim_risk = current_risk * (1 - risk_reduction_ratio)
        sim_hba1c = max(hba1c - hba1c_reduction, 5.2)
        sim_sbp = max(sbp - bp_sbp_reduction, 115)
        sim_dbp = max(dbp - bp_dbp_reduction, 72)
        sim_weight = max(weight * (1 - weight_loss_pct), 50.0)
        
        # Calculate new BMI
        height_m = intake.get("height", 175) / 100.0
        sim_bmi = sim_weight / (height_m ** 2)

        return {
            "path_id": selected_path_id,
            "projected_risk_percent": round(sim_risk, 1),
            "projected_risk_reduction": round(risk_reduction_ratio * 100, 0),
            "vitals_changes": {
                "weight": {
                    "original": weight,
                    "projected": round(sim_weight, 1),
                    "change_str": f"-{round(weight * weight_loss_pct, 1)} kg"
                },
                "bmi": {
                    "original": round(bmi, 1),
                    "projected": round(sim_bmi, 1),
                    "change_str": f"-{round(bmi - sim_bmi, 1)}"
                },
                "hba1c": {
                    "original": hba1c,
                    "projected": round(sim_hba1c, 1),
                    "change_str": f"-{round(hba1c - sim_hba1c, 1)}%"
                },
                "blood_pressure": {
                    "original": f"{sbp}/{dbp}",
                    "projected": f"{int(sim_sbp)}/{int(sim_dbp)}",
                    "change_str": f"-{int(sbp - sim_sbp)}/-{int(dbp - sim_dbp)} mmHg"
                }
            },
            "timeline": "6 Months (Follow-up every 30 days)"
        }
