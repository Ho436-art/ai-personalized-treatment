import re

class MedicalRAGService:
    """
    Advanced AI Healthcare Copilot with Intent Detection and Context-Aware Reasoning.
    Classifies user queries into 7 distinct clinical categories and generates
    personalized, evidence-backed answers using active patient context.
    """
    def __init__(self):
        # Guideline database
        self.guidelines = {
            "Diabetes": "ADA 2024 Standards: First-line therapy for type 2 diabetes with poor glycemic control (HbA1c > 9.0%) and high BMI recommends GLP-1 receptor agonists (e.g., Semaglutide) or basal insulin co-therapy. Metformin is standard first-line.",
            "Hypertension": "AHA/ACC 2023 Guidelines: High-risk hypertension (Stage 2, BP > 140/90) should be managed with dual pharmacological agents (e.g., ACE inhibitor Lisinopril + Calcium Channel Blocker Amlodipine) to reduce stroke risk.",
            "CKD": "KDIGO 2023 Guidelines: Chronic Kidney Disease with elevated creatinine requires ACE inhibitor blockade (Lisinopril) for glomerular pressure defense, paired with strict potassium dietary restrictions.",
            "Heart Disease": "AHA 2024 Protocol: Stable cardiovascular disease requires beta-blocker therapy (Metoprolol) to reduce cardiac load, and high-intensity statins (Atorvastatin) for arterial plaque stabilization.",
            "Obesity": "AACE 2023 Guidelines: Severe obesity (BMI > 30 with comorbidities) benefits from pharmacological metabolic control (GLP-1 receptor agonists) paired with structured 500 kcal deficit deficits."
        }
        
        # Food database
        self.food_db = {
            "biryani": {
                "name": "Biryani",
                "gi": "High (≈ 75)",
                "category": "High-carb, High-sodium, High-fat",
                "effects": "Causes substantial postprandial glucose spikes due to refined basmati rice and increases blood pressure/fluid retention due to high sodium/oil content.",
                "diabetes_obesity_recommendation": "Avoid or strictly limit. A single portion contains over 600-800 kcal and a high glycemic load. If consumed, restrict portion to 1/2 cup and choose lean chicken breast over red meat.",
                "hypertension_heart_recommendation": "Avoid or strictly limit due to high sodium content (often > 1,500mg per serving) and saturated fats which exacerbate vascular resistance and arterial plaque.",
                "ckd_recommendation": "Use caution. Contains significant phosphorus and potassium (from spices, tomatoes, and meat). Keep portions small to avoid overloading kidney filtration.",
                "general_recommendation": "Consume in moderation as an occasional meal, preferring home-prepared versions with low oil and salt."
            },
            "rice": {
                "name": "White Rice",
                "gi": "High (≈ 72)",
                "category": "High-carb",
                "effects": "Causes rapid increase in blood sugar. Lacks fiber to slow digestion.",
                "diabetes_obesity_recommendation": "Avoid white rice. Substitute with wild rice, brown rice, quinoa, or cauliflower rice in restricted portions (1/2 cup max).",
                "hypertension_heart_recommendation": "Brown or wild rice is acceptable, but ensure no added salt or soy sauce is used during cooking.",
                "ckd_recommendation": "Generally acceptable in moderate portions as a low-potassium/low-phosphorus carbohydrate source.",
                "general_recommendation": "Prefer fiber-rich whole grains like brown rice over white rice."
            },
            "coke": {
                "name": "Coke",
                "gi": "Extremely High (≈ 63, liquid sugar)",
                "category": "High-sugar, High-phosphate",
                "effects": "Causes immediate blood sugar spikes, accelerates weight gain, promotes visceral fat deposition, and contains phosphoric acid which alters calcium-phosphate balance.",
                "diabetes_obesity_recommendation": "Avoid completely. One 12oz can contains 39g of sugar (exceeding recommended daily limits), spiking blood sugar instantly.",
                "hypertension_heart_recommendation": "Avoid. High sugar intake promotes systemic vascular inflammation, arterial stiffening, and metabolic syndrome.",
                "ckd_recommendation": "Avoid completely. Contains high levels of added phosphoric acid, which leads to hyperphosphatemia, vascular calcification, and bone diseases when kidneys are compromised.",
                "general_recommendation": "Avoid carbonated sugary beverages, substituting with water or herbal infusions."
            },
            "soda": {
                "name": "Soda",
                "gi": "High (≈ 60-70)",
                "category": "High-sugar / High-additive",
                "effects": "Similar to sweet tea or sodas, they introduce rapid liquid carbohydrates and chemical buffers.",
                "diabetes_obesity_recommendation": "Avoid regular soda. Diet soda can be an occasional substitute but artificial sweeteners may still affect insulin response.",
                "hypertension_heart_recommendation": "Avoid regular soda due to high sugar-induced vascular stress.",
                "ckd_recommendation": "Avoid dark sodas (colas) due to inorganic phosphorus additives which are highly bioavailable and strain filtration.",
                "general_recommendation": "Limit consumption of sweetened aerated drinks."
            },
            "banana": {
                "name": "Banana",
                "gi": "Moderate (≈ 51)",
                "category": "High-potassium Fruit",
                "effects": "Provides vital cardiorespiratory support via potassium but raises concerns in patients with reduced filtration clearance.",
                "diabetes_obesity_recommendation": "Eat in moderation. Prefer slightly green bananas (higher resistant starch/lower GI) and limit to half a banana per serving.",
                "hypertension_heart_recommendation": "Highly recommended! Rich in potassium, which helps the body excrete sodium and naturally lowers blood pressure.",
                "ckd_recommendation": "🚨 Avoid or limit strictly. Bananas are extremely high in potassium (≈420mg). In CKD, high potassium cannot be filtered, potentially causing life-threatening hyperkalemia (arrhythmias).",
                "general_recommendation": "A healthy source of potassium, fiber, and energy for general health."
            },
            "mango": {
                "name": "Mango",
                "gi": "Moderate-High (≈ 60)",
                "category": "High-sugar Fruit",
                "effects": "Contains high natural fructose levels which increase liver fat synthesis and blood sugar if eaten in excess.",
                "diabetes_obesity_recommendation": "Limit strictly. One mango contains ≈ 45g of sugar. Restrict portion to 1/2 cup of slices and pair with a protein to slow absorption.",
                "hypertension_heart_recommendation": "Acceptable in moderate portions, providing vitamins and carotenoids.",
                "ckd_recommendation": "Use caution. Contains moderate potassium (≈168mg per 100g). Limit portion size.",
                "general_recommendation": "A nutrient-rich fruit to be enjoyed in moderation."
            },
            "apple": {
                "name": "Apple",
                "gi": "Low (≈ 36)",
                "category": "Low-GI, High-fiber Fruit",
                "effects": "Pectin fiber slows digestion, supporting stable glycemic responses and reducing LDL cholesterol.",
                "diabetes_obesity_recommendation": "Highly recommended! Excellent low-GI snack. Eat whole with skin; do not juice.",
                "hypertension_heart_recommendation": "Highly recommended. Soluble fibers and polyphenols actively protect blood vessels and cardiovascular health.",
                "ckd_recommendation": "Highly recommended. Safe low-potassium fruit option for patients with kidney disease.",
                "general_recommendation": "An excellent daily dietary fruit."
            },
            "orange": {
                "name": "Orange",
                "gi": "Low-Moderate (≈ 43)",
                "category": "High-potassium Citric Fruit",
                "effects": "High Vitamin C and potassium content supports vascular endothelial function.",
                "diabetes_obesity_recommendation": "Eat whole oranges in moderation. Avoid orange juice, which lacks fiber and spikes blood sugar.",
                "hypertension_heart_recommendation": "Highly recommended. High potassium assists in blood pressure reduction.",
                "ckd_recommendation": "🚨 Avoid or limit strictly. Oranges and orange juice are rich in potassium (≈237mg per orange) and can accumulate to toxic levels in kidney failure.",
                "general_recommendation": "Great source of Vitamin C and hydration."
            },
            "grapes": {
                "name": "Grapes",
                "gi": "Moderate (≈ 53)",
                "category": "Moderate-GI Fruit",
                "effects": "Rich in polyphenols like resveratrol which support vascular health, but dense in simple sugars.",
                "diabetes_obesity_recommendation": "Eat in moderation. Grapes are easy to overconsume; limit to 10-12 grapes per serving.",
                "hypertension_heart_recommendation": "Recommended. Polyphenols help reduce arterial stiffness.",
                "ckd_recommendation": "Highly recommended. Grapes are relatively low in potassium, making them a safe fruit choice in CKD.",
                "general_recommendation": "Healthy fruit option when portion sizes are controlled."
            },
            "pizza": {
                "name": "Pizza",
                "gi": "High (≈ 80)",
                "category": "High-carb, High-sodium, High-fat",
                "effects": "Combines refined flour, cheese, and processed tomato sauce, leading to high glycemic load, blood pressure spikes, and cholesterol elevation.",
                "diabetes_obesity_recommendation": "Avoid. Refined crust and high fat promote insulin resistance and contribute to metabolic load.",
                "hypertension_heart_recommendation": "Avoid. Extremely high sodium content (often >800mg per slice) causes acute fluid retention and elevates blood pressure.",
                "ckd_recommendation": "Avoid completely. Processing agents in cheese, sauce, and processed meats are high in sodium, potassium, and phosphorus.",
                "general_recommendation": "Limit to rare occasions, preferring thin-crust vegetable pizzas with minimal cheese."
            },
            "burger": {
                "name": "Burger",
                "gi": "High (≈ 75)",
                "category": "High-sodium, High-saturated-fat",
                "effects": "Refined white bun spikes blood sugar, while saturated fats and high sodium strain the cardiovascular system.",
                "diabetes_obesity_recommendation": "Avoid or choose bunless. Refined carbs + saturated fat promote insulin resistance and weight gain.",
                "hypertension_heart_recommendation": "Avoid. Heavy sodium content and saturated fat promote vascular stiffness and raise BP.",
                "ckd_recommendation": "Avoid. High protein and phosphorus from beef patties and cheese put heavy filtration stress on compromised kidneys.",
                "general_recommendation": "Prefer lean, home-grilled versions using whole wheat buns and plenty of vegetables."
            },
            "ice cream": {
                "name": "Ice Cream",
                "gi": "High (≈ 65)",
                "category": "High-sugar, High-saturated-fat, Dairy-phosphorus",
                "effects": "Combined milk fat and sucrose spikes glucose, stimulates fat storage, and introduces dairy-derived organic phosphorus.",
                "diabetes_obesity_recommendation": "Avoid. Heavy glycemic and metabolic load. Leads to rapid weight gain.",
                "hypertension_heart_recommendation": "Limit strictly due to saturated fats and sugar-induced arterial stiffness.",
                "ckd_recommendation": "🚨 Avoid or limit strictly. Dairy products contain high amounts of organic phosphorus, which is poorly cleared in kidney failure and leads to bone-mineral disorders.",
                "general_recommendation": "Consume only as an occasional treat."
            },
            "chocolate": {
                "name": "Chocolate",
                "gi": "Moderate (Dark) to High (Milk/White)",
                "category": "Potassium-rich Sweet",
                "effects": "Cocoa contains rich heart-healthy flavonoids, but processed milk chocolate contains excessive sugar.",
                "diabetes_obesity_recommendation": "Avoid milk/white chocolate. Dark chocolate (>=70% cocoa) is acceptable in small portions (1 square, ≈10g) due to lower sugar content.",
                "hypertension_heart_recommendation": "Dark chocolate (>=70%) is recommended in moderation. Flavonoids actively support nitric oxide release and lower BP.",
                "ckd_recommendation": "🚨 Avoid. Cocoa is extremely high in potassium and phosphorus, presenting high toxicity risks for renal patients.",
                "general_recommendation": "Prefer dark chocolate with high cocoa percentage."
            },
            "alcohol": {
                "name": "Alcohol",
                "gi": "Varies (Beer/Sweet drinks are high)",
                "category": "Hepatotoxic / High-calorie",
                "effects": "Can cause acute hypoglycemia in diabetics, elevates blood pressure, dehydrates the body, and interferes with cardiac/renal medications.",
                "diabetes_obesity_recommendation": "Limit strictly. Can block liver gluconeogenesis leading to sudden hypoglycemia, especially if on insulin/sulfonylureas. Adds empty calories.",
                "hypertension_heart_recommendation": "Avoid or limit strictly. Directly elevates blood pressure, increases cardiomyopathy risk, and counteracts anti-hypertensive drugs (e.g. Lisinopril).",
                "ckd_recommendation": "Avoid. Dehydrates renal tissues, interferes with electrolyte balance, and accelerates kidney function decline.",
                "general_recommendation": "Limit intake to standard guidelines (max 1 drink/day for women, 2 for men) or avoid entirely."
            }
        }

    def classify_intent(self, query: str) -> tuple:
        """
        Hidden reasoning step: Identifies the clinical category of the user's query
        and outputs a step-by-step thinking plan.
        """
        q_lower = query.lower()
        
        # 1. Simple Language Intent
        if any(w in q_lower for w in ["explain like i'm 10", "explain like i'm 5", "simple words", "simple english", "uneducated", "non-medical", "child", "kid", "easy terms"]):
            reasoning = "User requested simplified terminology. Routing to Simple Language handler to transform clinical jargon into kid-friendly analogies."
            return "Simple_Language", reasoning
            
        # 2. Care Navigation / Doctor Referral Intent
        if any(w in q_lower for w in ["doctor", "specialist", "consult", "hospital", "physician", "cardiologist", "nephrologist", "endocrinologist", "test", "visit", "clinic", "appointment", "how often"]):
            reasoning = "User is asking about care management, specialized referrals, or testing frequency. Routing to Care Navigation / Doctor Referral handler."
            return "Doctor_Referral", reasoning
            
        # 3. Treatment / Medication Intent
        if any(w in q_lower for w in ["why was this treatment", "why path", "why selected", "reason for path", "treatment selection", "side effect", "side-effect", "complication", "danger of med", "semaglutide", "metformin", "lisinopril", "medication", "drug"]):
            reasoning = "User query relates to medication, drug side effects, or reasoning behind selected treatment pathways. Routing to Treatment / Medication handler."
            return "Treatment", reasoning

        # 4. Risk Intent
        if any(w in q_lower for w in ["why is my risk", "why is the risk", "why risk", "explain risk", "risk score", "reduce risk", "lower risk"]):
            reasoning = "User is asking about risk assessments or how to lower their clinical risk score. Routing to Risk engine handler."
            return "Risk", reasoning

        # 5. Lifestyle Intent
        if any(w in q_lower for w in ["diet", "eat", "food", "nutrition", "meal", "rice", "fruit", "sugar", "carb", "alcohol", "smoke", "exercise", "workout", "activity", "walk"]):
            reasoning = "User is asking about dietary adjustments, food choices (e.g. rice, fruits), or physical workouts. Routing to Lifestyle handler."
            return "Lifestyle", reasoning

        # 6. Education Intent
        if any(w in q_lower for w in ["what is", "explain", "what does", "define", "definition", "disease", "condition", "hba1c", "creatinine", "bmi", "blood pressure"]):
            reasoning = "User is requesting basic medical facts or definitions for a disease, lab marker, or vital index. Routing to Education handler."
            return "Education", reasoning
            
        # 7. Fallback General Question Intent
        reasoning = "Query does not map directly to primary clinical templates. Routing to General handler to synthesize a patient-centered response."
        return "General", reasoning

    def query_medical_assistant(self, query: str, context: dict = None):
        q_lower = query.lower()
        
        # Default empty context handles
        if not context:
            context = {}
            
        intake = context.get("intake", {})
        risk = context.get("risk_assessment", {}) or {}
        disease = context.get("selected_disease", "Diabetes")
        selected_path_id = context.get("selected_path_id", "Path-B")
        simulation = context.get("simulation", {}) or {}
        
        # Get patient details
        name = intake.get("name", "Patient")
        age = intake.get("age", 50)
        gender = intake.get("gender", "Male")
        weight = intake.get("weight", 80)
        height = intake.get("height", 175)
        hba1c = intake.get("hba1c", 5.5)
        sbp = intake.get("sbp", 120)
        dbp = intake.get("dbp", 80)
        creatinine = intake.get("creatinine", 0.9)
        
        # Calculate BMI
        height_m = height / 100.0
        bmi = round(weight / (height_m ** 2), 1) if height_m > 0 else 25.0
        
        # 1. Run Hidden Intent Classification Step
        intent, reasoning = self.classify_intent(query)
        
        # 2. Answer Generator Routing
        response = ""
        
        if intent == "Simple_Language":
            # Identify which concept they want simplified
            if "diabetes" in q_lower:
                response = (
                    "Think of your body like a locked house, and food (sugar) is the guest trying to get inside. "
                    "Insulin is the key that opens the front door. In Diabetes, the locks get rusty and the keys stop working. "
                    "So sugar guests get stuck waiting outside in the driveway (your blood), causing a huge traffic jam. "
                    "Our goal is to clean the locks (with diet, exercise, and medicine) so the keys work again!"
                )
            elif "obesity" in q_lower:
                response = (
                    "Think of your body like a backpack. Food is the items we pack into it. "
                    "If we pack more items than we need for our hike, the backpack gets very heavy. "
                    "Carrying a heavy backpack all day makes your back (your heart) and legs work much harder. "
                    "Our plan helps unpack the extra weight so your body can hike easily!"
                )
            elif "hypertension" in q_lower or "blood pressure" in q_lower:
                response = (
                    "Think of your blood vessels like a garden hose. If you turn the faucet on all the way and squeeze the end of the hose, "
                    "the pressure inside goes way up, and the hose gets tight and might burst. "
                    "Hypertension is when your blood hose is under too much pressure. Our medicine helps relax the hose so the water flows gently."
                )
            elif "ckd" in q_lower or "kidney" in q_lower:
                response = (
                    "Your kidneys are like coffee filters in your body, cleaning out waste from your blood. "
                    "In CKD, the filters get clogged or torn. This means dirt stays in your coffee (your blood). "
                    "We use medicine and special diets to make sure we don't put too much coffee ground stress on the filters."
                )
            elif "hba1c" in q_lower:
                response = (
                    "Red blood cells are like little trucks carrying cargo around your body. "
                    "When there is too much sugar in your blood, the sugar sticks to the outside of the trucks like cotton candy. "
                    "HbA1c measures what percentage of the truck is covered in sticky sugar. Your score is sticky, so we want to wash it off!"
                )
            elif "creatinine" in q_lower:
                response = (
                    "Creatinine is trash that your muscles make when you move. Your kidneys are the trash collector. "
                    "If creatinine builds up in your blood, it means the trash collector is running slow and needs help!"
                )
            elif "bmi" in q_lower:
                response = (
                    "BMI is a math formula that compares your weight to your height. It helps us see if your body matches your height, "
                    "like seeing if your clothes are too small, just right, or too big for you!"
                )
            else:
                response = (
                    f"Let's explain your **{disease}** plan simply. Think of your health pathway **{selected_path_id}** "
                    f"as a training schedule for a marathon. Your body needs a bit of medicine to help it recover, "
                    f"a specific eating plan (like low sugar or low salt) to avoid getting tired, and small active walks "
                    f"to keep your heart strong. This team effort helps bring down your risk level from {risk.get('overall_risk_percent', 50)}% to {simulation.get('projected_risk_percent', 30)}%!"
                )

        elif intent == "Doctor_Referral":
            # 1. Parse symptoms for acute chest pain / dyspnea
            symptoms = [s.lower() for s in intake.get("symptoms", [])]
            has_chest_pain = "chest pain" in q_lower or any("chest pain" in s for s in symptoms)
            has_dyspnea = "breath" in q_lower or any("breath" in s for s in symptoms)
            
            # Determine specialists based on clinical status
            recommended_specialists = []
            
            # Emergency Check
            if has_chest_pain or has_dyspnea:
                recommended_specialists.append({
                    "specialist": "Emergency Medical Department (ER) / Cardiologist",
                    "urgency": "🚨 IMMEDIATE URGENCY",
                    "reason": "Exertional chest pain or shortness of breath suggests active myocardial ischemia or acute pulmonary/vascular congestion. Seek immediate emergency evaluation."
                })
                
            # Diabetes Check
            if disease == "Diabetes" or hba1c > 6.5:
                if hba1c > 9.0:
                    recommended_specialists.append({
                        "specialist": "Endocrinologist (Glycemic Specialist)",
                        "urgency": "🔴 HIGH URGENCY",
                        "reason": f"HbA1c of {hba1c}% indicates severe hyperglycemia and glycemic control failure, requiring specialist insulin/GLP-1 titration."
                    })
                else:
                    recommended_specialists.append({
                        "specialist": "Primary Care Physician / Endocrinologist",
                        "urgency": "🟡 MODERATE URGENCY" if hba1c > 7.5 else "🟢 ROUTINE URGENCY",
                        "reason": f"HbA1c is {hba1c}%. Ongoing monitoring is needed to maintain glycemic targets below 7.0%."
                    })
                    
            # Obesity Check
            if disease == "Obesity" or bmi >= 30.0:
                if bmi >= 40.0:
                    recommended_specialists.append({
                        "specialist": "Bariatric Surgeon / Medical Weight Specialist",
                        "urgency": "🔴 HIGH URGENCY",
                        "reason": f"BMI is {bmi} (Class III Severe Obesity). Requires consultation for bariatric options and intensive metabolic support."
                    })
                elif bmi >= 35.0:
                    recommended_specialists.append({
                        "specialist": "Medical Weight Specialist / Endocrinologist",
                        "urgency": "🟡 MODERATE URGENCY",
                        "reason": f"BMI is {bmi} (Class II Obesity with comorbidities). Requires pharmacological metabolic control."
                    })
                else:
                    recommended_specialists.append({
                        "specialist": "Weight Management Specialist / Dietitian",
                        "urgency": "🟢 ROUTINE URGENCY",
                        "reason": f"BMI is {bmi} (Class I Obesity). Recommended for structured dietary and exercise counseling."
                    })
                    
            # CKD Check
            if disease == "CKD" or creatinine > 1.2:
                if creatinine >= 2.0:
                    recommended_specialists.append({
                        "specialist": "Nephrologist (Renal Specialist)",
                        "urgency": "🔴 HIGH URGENCY",
                        "reason": f"Creatinine is {creatinine} mg/dL, indicating advanced kidney damage (Stage 4/5 CKD). Requires nephrology management to retard filtration decline and plan supportive care."
                    })
                else:
                    recommended_specialists.append({
                        "specialist": "Nephrologist / Primary Care Physician",
                        "urgency": "🟡 MODERATE URGENCY",
                        "reason": f"Creatinine of {creatinine} mg/dL indicates mild-to-moderate renal impairment. Requires nephroprotective tracking (ACE inhibitors, sodium clamp)."
                    })
                    
            # Hypertension / Heart Disease Check
            if disease in ["Hypertension", "Heart Disease"] or sbp > 140 or dbp > 90:
                if sbp >= 160 or dbp >= 100:
                    recommended_specialists.append({
                        "specialist": "Cardiologist (Vascular Specialist)",
                        "urgency": "🔴 HIGH URGENCY",
                        "reason": f"Blood pressure is {sbp}/{dbp} mmHg (Stage 2 Severe Hypertension). Requires aggressive combination therapy to protect against stroke and cardiovascular events."
                    })
                elif disease == "Heart Disease":
                    recommended_specialists.append({
                        "specialist": "Cardiologist",
                        "urgency": "🔴 HIGH URGENCY" if risk.get("priority") == "CRITICAL" else "🟡 MODERATE URGENCY",
                        "reason": f"History or suspicion of stable ischemic heart disease requires cardiac optimization."
                    })
                else:
                    recommended_specialists.append({
                        "specialist": "Cardiologist / Primary Care Physician",
                        "urgency": "🟢 ROUTINE URGENCY" if sbp < 130 else "🟡 MODERATE URGENCY",
                        "reason": f"BP is {sbp}/{dbp} mmHg. Follow-up is required to prevent target-organ damage."
                    })

            # Ensure we recommend at least a PCP if no specific checks are triggered
            if not recommended_specialists:
                recommended_specialists.append({
                    "specialist": "Primary Care Physician (GP)",
                    "urgency": "🟢 ROUTINE URGENCY",
                    "reason": "Recommended for general health checkups, guideline monitoring, and preventative care."
                })

            # Format the output responses dynamically
            referrals_str = ""
            for r in recommended_specialists:
                referrals_str += (
                    f"#### 👨‍⚕️ {r['specialist']}\n"
                    f"* **Priority Staging**: {r['urgency']}\n"
                    f"* **Clinical Indication**: {r['reason']}\n\n"
                )

            # Determine testing frequency
            frequencies = {
                "Diabetes": "an **HbA1c blood test every 3 months** to check sugar control, along with an annual diabetic eye and foot exam.",
                "Hypertension": "a **semi-annual physician review** and daily blood pressure logs at home.",
                "CKD": "a **serum creatinine and eGFR blood filtration panel every 3 months** to track kidney performance.",
                "Heart Disease": "a **lipid panel test every 6 months** and an annual electrocardiogram (ECG) or cardiac stress test.",
                "Obesity": "a **monthly weight check** and a comprehensive metabolic lab panel every 6 months."
            }
            freq = frequencies.get(disease, "regular clinical follow-ups.")

            # Urgent warnings
            urgent_warning = ""
            if has_chest_pain or has_dyspnea:
                urgent_warning = (
                    "\n\n> [!CAUTION]\n"
                    f"> **CRITICAL EMERGENCY WARNING**: {name} is presenting with **{' and '.join(filter(None, ['chest pain' if has_chest_pain else None, 'shortness of breath' if has_dyspnea else None]))}**. "
                    "This is an emergency. Please dial 911 or go to the nearest emergency department immediately. Do not wait for a specialist appointment."
                )

            response = (
                f"### Personalized Specialist Referrals & Care Navigation for {name}:\n\n"
                f"Based on {name}'s clinical EHR profile (Disease Focus: **{disease}**, Risk: **{risk.get('overall_risk_percent')}%**):\n\n"
                f"{referrals_str}"
                f"**Monitoring & Test Schedules:**\n"
                f"* **Lab Work**: The patient should receive {freq}\n"
                f"* **Home Tracking**: Log daily metrics (BP, blood sugar, or daily weight) to share with specialists at consultations."
                f"{urgent_warning}"
            )

        elif intent == "Treatment":
            # Side effect information
            side_effects_info = (
                "**Potential Drug Side Effects to Monitor:**\n"
                "* *GLP-1 Receptor Agonists (e.g. Semaglutide/Ozempic)*: Nausea, stomach discomfort, reduced appetite. Persistent severe abdominal pain is rare and requires ER screening.\n"
                "* *Metformin*: Mild metallic taste, diarrhea, stomach upset (mitigated by taking with meals).\n"
                "* *Lisinopril (ACE)*: Dry cough, mild dizziness. Monitor BP to avoid hypotension."
            )
            
            if any(w in q_lower for w in ["why was this treatment", "why this treatment", "why path", "why selected", "reason for path", "treatment selection"]):
                if selected_path_id == "Path-B":
                    response = (
                        f"Path-B (Intensive Treatment) was selected because {name}'s risk is **{risk.get('priority', 'HIGH')}** ({risk.get('overall_risk_percent')}%).\n\n"
                        f"Specifically, your HbA1c of **{hba1c}%** and BMI of **{bmi}** indicate standard therapies are insufficient. "
                        f"Clinical protocols advise starting dual-action drugs (Metformin combined with GLP-1 agonists or Insulin) and intensive dietary controls. "
                        f"This path yields the highest predicted outcome (reducing risk to {simulation.get('projected_risk_percent', 45)}% in 6 months).\n\n"
                        f"{side_effects_info}"
                    )
                elif selected_path_id == "Path-A":
                    response = (
                        f"Path-A (Standard Care) was chosen because {name}'s baseline metrics show moderate {disease} progression. "
                        f"Starting with standard first-line therapies (such as Metformin 500mg or Lisinopril 10mg) minimizes drug interactions and side effects, "
                        f"while targeting a projected risk level of {simulation.get('projected_risk_percent', 55)}%."
                    )
                else:
                    response = (
                        f"Path-C (Lifestyle Only) was chosen as a conservative start. Since risk is manageable or there are other clinical preferences, "
                        f"we prioritize nutrition and activity. If metrics do not improve, we must escalate to pharmacotherapy."
                    )
            else:
                # Just general drug/side effects question
                response = (
                    f"Based on {name}'s active treatment path (**{selected_path_id}**), here is the medication guidance:\n\n"
                    f"{side_effects_info}"
                )

        elif intent == "Risk":
            current_r = risk.get("overall_risk_percent", 80)
            target_r = simulation.get('projected_risk_percent', current_r * 0.5)
            
            # Attributions list
            contribs = risk.get("shap_contributions", [])
            contrib_text = ""
            if contribs:
                contrib_text = "\n".join([f"* **{c['feature']}**: contributed +{c['value']}% to the risk score." for c in contribs])
                contrib_text = f"\n\n**SHAP Risk Driver Attribution:**\n{contrib_text}"

            response = (
                f"### Clinical Risk Breakdown for {name}:\n\n"
                f"* **Current Risk Level**: {current_r}% ({risk.get('priority', 'HIGH')} Urgency)\n"
                f"* **Projected 6-Month Risk**: {target_r}% (after successful {selected_path_id} compliance){contrib_text}\n\n"
                f"**How to reduce risk below 30%:**\n"
                f"1. **Weight Target**: Lose **{round(weight * 0.10, 1)} kg** (10% body weight) to reduce adipose inflammatory load.\n"
                f"2. **HbA1c Target**: Bring blood sugar below **7.0%** (current: {hba1c}%).\n"
                f"3. **Blood Pressure Target**: Maintain BP below **130/80 mmHg** (current: {sbp}/{dbp} mmHg).\n"
                f"4. **Medication Compliance**: Adhere strictly to the active {selected_path_id} schedule."
            )

        elif intent == "Lifestyle":
            # Diet, Food-specific lookup, and exercise recommendations
            matched_foods = []
            for food_key, food_data in self.food_db.items():
                if re.search(r'\b' + re.escape(food_key) + r'\b', q_lower):
                    matched_foods.append(food_data)
            
            response_list = []
            
            if matched_foods:
                response_list.append(f"### 🥗 Personalized Food Safety Analysis for {name}:")
                for food in matched_foods:
                    food_name = food["name"]
                    category = food["category"]
                    gi = food["gi"]
                    effects = food["effects"]
                    
                    # 1. Determine baseline recommendation based on the patient's primary disease focus
                    if disease == "Diabetes" or disease == "Obesity":
                        rec = food["diabetes_obesity_recommendation"]
                    elif disease == "CKD":
                        rec = food["ckd_recommendation"]
                    elif disease == "Hypertension" or disease == "Heart Disease":
                        rec = food["hypertension_heart_recommendation"]
                    else:
                        rec = food["general_recommendation"]
                        
                    # 2. Add personalized clinical overrides based on labs
                    personalized_notes = []
                    
                    # HbA1c check
                    if hba1c > 8.0 and food_name in ["Coke", "Soda", "Ice Cream", "Mango", "Biryani", "Pizza", "Chocolate"]:
                        personalized_notes.append(
                            f"⚠️ **Critical Glucose Warning**: Your HbA1c is **{hba1c}%** (severely elevated, indicating poor glycemic control). "
                            f"Eating/drinking {food_name} will trigger severe blood glucose spikes. Avoid completely."
                        )
                        
                    # Potassium/Creatinine check
                    if creatinine > 1.2 and food_name in ["Banana", "Orange", "Chocolate", "Coke", "Soda", "Ice Cream"]:
                        if food_name in ["Banana", "Orange", "Chocolate"]:
                            personalized_notes.append(
                                f"🚨 **Hyperkalemia Threat**: Your serum creatinine is **{creatinine} mg/dL** (indicating kidney filtration impairment). "
                                f"{food_name} is extremely rich in potassium. Since your kidneys cannot clear potassium efficiently, "
                                "consuming this poses a high risk of hyperkalemia and dangerous cardiac arrhythmias. Avoid completely."
                            )
                        elif food_name in ["Coke", "Soda", "Ice Cream"]:
                            personalized_notes.append(
                                f"⚠️ **Phosphorus Filtration Strain**: With a creatinine of **{creatinine} mg/dL**, your kidneys struggle to clear phosphorus. "
                                f"{food_name} contains high levels of bioavailable phosphate additives or dairy proteins. Avoid to prevent calcium precipitation in blood vessels."
                            )
                            
                    # Blood Pressure / Sodium check
                    if sbp > 140 and food_name in ["Pizza", "Burger", "Biryani", "Alcohol"]:
                        personalized_notes.append(
                            f"⚠️ **Hypertensive Strain**: Your current blood pressure is **{sbp}/{dbp} mmHg** (Stage 2 Hypertension). "
                            f"{food_name} is packed with sodium/oils that promote fluid retention, which directly spikes arterial pressure and strains your heart. Avoid or restrict strictly."
                        )
                        
                    # BMI check
                    if bmi >= 30.0 and food_name in ["Biryani", "Pizza", "Burger", "Ice Cream", "Chocolate"]:
                        personalized_notes.append(
                            f"⚠️ **Metabolic Load warning**: Your BMI is **{bmi}** (Obesity range). "
                            f"{food_name} has high caloric density and glycemic load, which promotes fat accumulation and insulin resistance."
                        )
                        
                    # Risk Priority check
                    if risk.get("priority") == "CRITICAL" and food_name in ["Alcohol", "Coke", "Pizza", "Burger"]:
                        personalized_notes.append(
                            f"🚨 **Clinical Alert**: Because your overall clinical risk is **CRITICAL ({risk.get('overall_risk_percent')}% )**, "
                            f"you must maintain zero-tolerance for high-risk items like {food_name} to stabilize your metrics."
                        )

                    # Construct food markdown block
                    notes_str = "\n".join([f"* {n}" for n in personalized_notes])
                    if notes_str:
                        notes_str = f"\n\n**Personalized Lab Constraints:**\n{notes_str}"
                        
                    food_block = (
                        f"#### 🏷️ {food_name} ({category})\n"
                        f"* **Glycemic Index (GI)**: {gi}\n"
                        f"* **Pathological Effect**: {effects}\n"
                        f"* **Standard Protocol Recommendation**: {rec}"
                        f"{notes_str}"
                    )
                    response_list.append(food_block)
            else:
                # Fallback to general dietary advice if no food item is explicitly matched
                is_rice = "rice" in q_lower
                is_fruit = "fruit" in q_lower
                
                if is_rice:
                    if disease == "Diabetes" or disease == "Obesity":
                        response_list.append(
                            "**Rice Guidance:**\n"
                            "White rice has a high Glycemic Index (GI ≈ 72) and converts rapidly to glucose, causing blood sugar spikes. "
                            "We recommend avoiding white rice. Prefer small portions (1/2 cup) of **brown wild rice, quinoa, or cauliflower rice**."
                        )
                    else:
                        response_list.append(
                            "**Rice Guidance:**\n"
                            "Yes, brown or wild rice is healthy. However, avoid adding table salt or eating soy sauce fried rice (high sodium) to protect blood pressure."
                        )
                elif is_fruit:
                    if disease == "CKD":
                        response_list.append(
                            "**Fruit Guidance:**\n"
                            "Warning! Many fruits are high in potassium. Since creatinine is elevated, the kidneys cannot excrete potassium efficiently. "
                            "Avoid high-potassium fruits like **bananas, oranges, mangoes, and kiwis** to prevent heart rhythm complications. "
                            "Prefer low-potassium fruits like **blueberries, strawberries, and apples** in moderation."
                        )
                    elif disease == "Diabetes" or disease == "Obesity":
                        response_list.append(
                            "**Fruit Guidance:**\n"
                            "Yes, but choose **low-glycemic fruits (berries, green apples, grapefruit)** in moderation. Avoid high-glycemic tropical fruits (mangoes, watermelons, grapes) or fruit juices, which spike blood sugar."
                        )
                    else:
                        response_list.append(
                            "**Fruit Guidance:**\n"
                            "Absolutely! Fresh fruits provide essential potassium and fiber, which actively support vessel elasticity and lower blood pressure."
                        )
                else:
                    # General diet and exercise advice
                    if disease == "Diabetes" or disease == "Obesity":
                        response_list.append(
                            f"For managing {disease} (BMI: {bmi}, HbA1c: {hba1c}%), follow a **Calorie-Restricted Low-Carb diet**:\n"
                            f"* Daily target: 1200-1500 kcal/day (aiming for {simulation.get('vitals_changes', {}).get('weight', {}).get('projected', weight)} kg).\n"
                            "* Breakfast: Eggs, spinach, avocado.\n"
                            "* Lunch/Dinner: Grilled chicken/fish with non-starchy vegetables.\n"
                            "* Avoid: Sodas, white bread, processed sugars."
                        )
                    elif disease == "Hypertension":
                        response_list.append(
                            f"For Hypertension control (BP: {sbp}/{dbp} mmHg), follow the **DASH diet**:\n"
                            "* Clamp daily sodium intake below 1500 mg.\n"
                            "* Limit processed meats, chips, and canned soups.\n"
                            "* Prioritize magnesium and calcium rich vegetables."
                        )
                    elif disease == "CKD":
                        response_list.append(
                            f"For Kidney Protection (Creatinine: {creatinine} mg/dL), follow a **Renal diet**:\n"
                            "* Restrict protein to 0.6-0.8 g/kg of body weight daily.\n"
                            "* Limit potassium (bananas, potatoes) and phosphorus (nuts, colas).\n"
                            "* Limit fluids to 1.5 Liters daily to avoid leg swelling."
                        )
                    else:
                        response_list.append(
                            "Follow a heart-healthy Mediterranean diet rich in fish, extra virgin olive oil, and green vegetables."
                        )

            # Add exercise recommendation
            exercise_rec = (
                "\n\n**Physical Exercise Plan:**\n"
                f"* **Aerobic**: 30 mins of brisk walking or swimming 5 days/week (target HR: 110-130 bpm).\n"
                f"* **Resistance**: Light bodyweight exercises 2 days/week to preserve muscle tissue during calorie deficits."
            )
            response = "\n\n".join(response_list) + exercise_rec

        elif intent == "Education":
            if "diabetes" in q_lower:
                response = (
                    "**Type 2 Diabetes** is a chronic metabolic disease characterized by insulin resistance, where cells fail to respond to the insulin hormone. "
                    "This leads to chronic hyperglycemia (excess blood sugar), which damages microvasculature in the eyes, kidneys, and nerves over time."
                )
            elif "hypertension" in q_lower or "blood pressure" in q_lower or " bp" in q_lower:
                response = (
                    "**Hypertension** is a cardiovascular condition where blood exerts excessive pressure against arterial walls (consistently > 130/80 mmHg). "
                    "This forces the heart to work harder to circulate blood, leading to ventricular hypertrophy, arterial hardening, and heightened stroke risk."
                )
            elif "ckd" in q_lower or "kidney" in q_lower:
                response = (
                    "**Chronic Kidney Disease (CKD)** is the gradual decline in renal filtration capacity, measured by elevated serum creatinine and declining eGFR. "
                    "Damaged nephrons fail to excrete metabolic wastes, leading to toxin accumulation, volume overload, and cardiovascular stress."
                )
            elif "hba1c" in q_lower:
                response = (
                    "**HbA1c** (Glycated Hemoglobin) is a blood test representing average blood sugar control over the past 3 months. "
                    "It measures the percentage of hemoglobin coated with glucose. Normal: <5.7%, Prediabetes: 5.7%-6.4%, Diabetes: >=6.5%."
                )
            elif "creatinine" in q_lower:
                response = (
                    "**Creatinine** is a byproduct of muscle breakdown filtered out of the blood by the kidneys. "
                    "Elevated serum creatinine levels indicate declining kidney function, as the kidneys fail to clear this waste product."
                )
            elif "bmi" in q_lower or "body mass index" in q_lower:
                response = (
                    "**Body Mass Index (BMI)** is a height-to-weight ratio (kg/m²) used to screen for weight categories: "
                    "Underweight (<18.5), Normal (18.5-24.9), Overweight (25.0-29.9), and Obese (>=30.0)."
                )
            else:
                response = (
                    f"**{disease}** is a complex condition managed through clinical guidelines. "
                    f"Please check the active risk dashboards and selected treatment path details for clinical values."
                )

        else: # General / Fallback
            guide_text = self.guidelines.get(disease, "Consult standard therapeutic protocols.")
            
            # Check for specific patient-aware questions
            is_worried = any(w in q_lower for w in ["worried", "concern", "scared", "afraid", "anxious", "severity", "bad", "worry"])
            is_travel = any(w in q_lower for w in ["travel", "fly", "flight", "trip", "vacation"])
            is_gym = any(w in q_lower for w in ["gym", "heavy lift", "exercise safety", "weightlift", "fitness", "workout"])
            is_fast = any(w in q_lower for w in ["fast", "fasting", "skip meals", "starve", "starving"])
            is_surgery = any(w in q_lower for w in ["surgery", "operation", "invasive", "procedure", "bariatric", "operate"])
            is_improving = any(w in q_lower for w in ["improving", "getting better", "progress", "improvement", "prognosis"])
            
            if is_worried:
                overall_r = risk.get("overall_risk_percent", 50)
                priority = risk.get("priority", "HIGH")
                proj_r = simulation.get("projected_risk_percent", 35)
                symptoms = intake.get("symptoms", [])
                
                symptoms_warning = ""
                if symptoms:
                    symptoms_warning = f"\n\n* **Active Symptom Watch**: Since you have experienced **{', '.join(symptoms)}**, please monitor for urgent warning signs (like sudden chest pressure, leg swelling, or breathing difficulty) and seek immediate emergency care if they occur."
                
                response = (
                    f"### Clinical Concern & Risk Staging for {name}:\n\n"
                    f"Your current clinical risk is calculated at **{overall_r}%**, which places you in the **{priority}** urgency category for **{disease}**.\n\n"
                    f"* **What this means**: This score reflects your active metabolic and cardiovascular markers. While it requires prompt attention, it is an actionable warning, not a permanent diagnosis.\n"
                    f"* **Clinical Outlook**: By following the recommended **{selected_path_id}** care path, clinical models project your risk dropping to **{proj_r}%** within 6 months. Focus on daily consistency with your medication and diet."
                    f"{symptoms_warning}"
                )
                
            elif is_travel:
                if disease == "CKD" or creatinine > 1.2:
                    response = (
                        f"### Travel Recommendations for {name} (CKD Focus):\n\n"
                        f"Yes, you can travel, but since your creatinine is elevated at **{creatinine} mg/dL**, take the following kidney-safe travel precautions:\n"
                        f"* **Hydration**: Maintain steady, moderate water intake during travel to avoid dehydration (which damages remaining nephrons).\n"
                        f"* **Food safety**: Avoid high-sodium restaurant meals and high-potassium travel snacks (like bananas or oranges).\n"
                        f"* **Dialysis/Care planning**: Know the locations of hospitals near your destination.\n"
                        f"* **Medication**: Pack all your prescription drugs in your carry-on luggage, keeping them in their original bottles."
                    )
                elif disease == "Hypertension" or disease == "Heart Disease" or sbp > 140:
                    response = (
                        f"### Travel Safety Guidelines for {name} (Cardiovascular/Hypertension Focus):\n\n"
                        f"Yes, travel is safe, but because your blood pressure is currently **{sbp}/{dbp} mmHg**, follow these guidelines:\n"
                        f"* **DVT Prevention**: Long-haul flights increase deep vein thrombosis risk. Wear compression stockings, stretch your legs, and walk the cabin aisle every hour.\n"
                        f"* **Medication Schedules**: Keep all medications in your carry-on luggage. If crossing time zones, adjust your medication timers to maintain consistent intervals.\n"
                        f"* **Avoid Salt**: Skip salty airline snacks (peanuts, pretzels) which trigger immediate volume-based blood pressure spikes."
                    )
                else:
                    response = (
                        f"### Travel Guidance:\n\n"
                        f"Yes, travel is fully permitted. Ensure you carry all your active **{selected_path_id}** medications in your carry-on bag, stay hydrated, and maintain your medication schedule if crossing time zones."
                    )
                    
            elif is_gym:
                if disease == "Heart Disease" or any(s in [sym.lower() for sym in intake.get("symptoms", [])] for s in ["chest pain", "short breath", "shortness of breath"]):
                    response = (
                        f"### Gym Exercise Precaution for {name} (Cardiovascular Focus):\n\n"
                        f"⚠️ **Precautionary Exercise Warning**: Because you have a history or suspicion of **Heart Disease** with symptoms of exertional chest pain/breathlessness, you must avoid heavy strain:\n"
                        f"* **NO Heavy Weightlifting**: Avoid maximum lifts or intense isometric strain, which cause acute cardiac pressure surges.\n"
                        f"* **Cardio target**: Stick to low-impact cardiorespiratory exercises (brisk walking, stationary cycling) and keep your heart rate below **120 bpm**.\n"
                        f"* **Physician Clearance**: Do not start high-intensity weight training without cardiologist clearance."
                    )
                elif disease == "Hypertension" and sbp > 150:
                    response = (
                        f"### Gym Exercise Safety for {name} (Hypertension Focus):\n\n"
                        f"⚠️ **Blood Pressure Constraints**: Your BP is currently **{sbp}/{dbp} mmHg** (Stage 2 Hypertension):\n"
                        f"* **Avoid isometric training**: Heavy squats, leg presses, or bench presses can cause temporary but dangerous spikes in systolic BP. \n"
                        f"* **Preferred activity**: Focus on moderate aerobic cardiovascular workouts (swimming, cycling, walking) to help naturally vasodilate and lower your baseline blood pressure.\n"
                        f"* **Resuming weights**: Delay heavy lifting until your pressure is stable below 130/80 mmHg."
                    )
                else:
                    response = (
                        f"### Gym Exercise Guidance:\n\n"
                        f"Going to the gym is highly recommended! Under **{selected_path_id}**, focus on 30 minutes of moderate aerobic cardiorespiratory exercise 5 days a week, "
                        f"and light resistance training (bodyweight or light weights) 2 days a week to preserve lean muscle tissue."
                    )
                    
            elif is_fast:
                if disease == "Diabetes" or hba1c > 7.5:
                    response = (
                        f"### Fasting Guidance for {name} (Diabetes Focus):\n\n"
                        f"🚨 **Hypoglycemia Alert**: Because you are being treated for **Diabetes** (current HbA1c: {hba1c}%), prolonged fasting (or skipping meals) is highly risky:\n"
                        f"* **Blood Sugar Crash**: Diabetes medications (like Metformin or Insulin) reduce blood glucose. Fasting while taking these can lead to severe hypoglycemia (shakiness, confusion, fainting).\n"
                        f"* **Guideline**: Do not perform intermittent fasting or long religious fasts without coordinating with your doctor to adjust drug dosages. Check blood sugar frequently."
                    )
                elif disease == "CKD" or creatinine > 1.2:
                    response = (
                        f"### Fasting Constraints for {name} (Renal Focus):\n\n"
                        f"⚠️ **Dehydration Hazard**: With kidney filtration impairment (creatinine: {creatinine} mg/dL), fasting presents renal risks:\n"
                        f"* **Acute Kidney Injury**: Dry fasting or restricted fluid intake causes rapid volume depletion, which can accelerate kidney failure.\n"
                        f"* **Guideline**: Ensure constant hydration. Fasting is not advised; prioritize a steady, balanced protein-restricted diet."
                    )
                else:
                    response = (
                        f"Fasting or strict caloric deficits should be planned carefully. Your current **{selected_path_id}** pathway targets "
                        f"a controlled deficit (e.g. 1200-1500 kcal/day) rather than starvation, which helps optimize metabolic levels without muscle loss."
                    )
                    
            elif is_surgery:
                if disease == "Obesity" and bmi >= 35.0:
                    weight_change = simulation.get("vitals_changes", {}).get("weight", {}) or {}
                    response = (
                        f"### Surgical Staging for {name} (Obesity Focus):\n\n"
                        f"Based on your BMI of **{bmi}** (Severe Obesity), you are a candidate for bariatric surgery (such as gastric sleeve or bypass) if non-surgical paths fail.\n\n"
                        f"* **Current Strategy**: We are prioritizing the non-invasive **{selected_path_id}** pathway (GLP-1 receptor agonist + calorie restriction). This is projected to reduce your weight from {weight_change.get('original', weight)} kg to **{weight_change.get('projected', weight)} kg** over 6 months.\n"
                        f"* **Surgical Threshold**: If your weight does not respond to this optimized pathway within 6 months, a surgical consult should be scheduled."
                    )
                elif disease == "Heart Disease":
                    response = (
                        f"### Surgical Staging for {name} (Heart Disease Focus):\n\n"
                        f"Because you are presenting with symptoms of coronary heart disease (chest pain on exertion):\n"
                        f"* **Diagnostic Step**: Your cardiologist may order an angiogram to inspect coronary artery occlusion.\n"
                        f"* **Procedures**: If blockages are severe, you may require a stent (angioplasty) or coronary artery bypass surgery (CABG).\n"
                        f"* **Current Action**: We are using medication under **{selected_path_id}** to stabilize plaque and reduce cardiac workload to avoid emergency surgery."
                    )
                else:
                    response = (
                        f"### Surgery Staging:\n\n"
                        f"Currently, there is no clinical indication for surgery. Your condition is managed pharmacologically and behaviorally under **{selected_path_id}**. "
                        f"Surgical interventions would only be evaluated if your labs deteriorate or if you fail to respond to the 6-month optimized pathway."
                    )
                    
            elif is_improving:
                current_r = risk.get("overall_risk_percent", 50)
                proj_r = simulation.get("projected_risk_percent", 35)
                risk_reduction = simulation.get("projected_risk_reduction", 30)
                weight_c = simulation.get("vitals_changes", {}).get("weight", {}) or {}
                hba1c_c = simulation.get("vitals_changes", {}).get("hba1c", {}) or {}
                bp_c = simulation.get("vitals_changes", {}).get("blood_pressure", {}) or {}
                
                response = (
                    f"### Clinical Progress Forecast for {name}:\n\n"
                    f"Based on your simulation metrics under the **{selected_path_id}** pathway, you are projected to make significant improvements over the next 6 months:\n\n"
                    f"1. **Risk Reduction**: Your overall clinical risk is projected to drop from **{current_r}%** to **{proj_r}%** (a **{risk_reduction}% improvement**).\n"
                    f"2. **Body Weight**: Projected to drop from {weight_c.get('original')} kg to **{weight_c.get('projected')} kg** ({weight_c.get('change_str')}).\n"
                    f"3. **HbA1c Sugar**: Projected to improve from {hba1c_c.get('original')}% to **{hba1c_c.get('projected')}%** ({hba1c_c.get('change_str')}).\n"
                    f"4. **Blood Pressure**: Projected to decrease from {bp_c.get('original')} mmHg to **{bp_c.get('projected')} mmHg** ({bp_c.get('change_str')}).\n\n"
                    f"*Note: These improvements are conditional on strict compliance with your medication, diet, and aerobic exercise targets.*"
                )
                
            else:
                response = (
                    f"Hello, I am your **AI Healthcare Copilot**. Here is the clinical summary for **{name}** ({age}yo {gender}) focusing on **{disease}**:\n\n"
                    f"* **Current Risk Score**: {risk.get('overall_risk_percent', 50)}% (Urgency: {risk.get('priority', 'HIGH')})\n"
                    f"* **Active Pathway**: {selected_path_id} (6-month projected risk: {simulation.get('projected_risk_percent', '45')}%)\n\n"
                    f"**Clinical Guideline Standards:**\n"
                    f"{guide_text}\n\n"
                    f"You can ask me questions about:\n"
                    f"1. **Treatment reasoning & side effects** (e.g. 'Why was this path selected?')\n"
                    f"2. **Specific food queries** (e.g. 'Can I eat rice?', 'Can I eat fruit?')\n"
                    f"3. **Care Navigation & Referrals** (e.g. 'Which doctor should I consult?')\n"
                    f"4. **Disease education** (e.g. 'What is HbA1c?')\n"
                    f"5. **Simplifications** (e.g. 'Explain in simple words')"
                )

        return {
            "intent": intent,
            "reasoning": reasoning,
            "response": response
        }
