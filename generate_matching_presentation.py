import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

# Paths
template_path = r"C:\Users\harin\Downloads\SLM-4 R4.pptx"
output_path = r"C:\Users\harin\Downloads\SIP_Presentation.pptx"
images_dir = r"C:\Users\harin\Documents\ai-personalized-treatment\docs\images"

# Load presentation
prs = Presentation(template_path)

# Slide 1 text replacement in-place to keep original styling exactly
slide1 = prs.slides[0]
for shape in slide1.shapes:
    if shape.has_text_frame:
        text = shape.text_frame.text.strip()
        if "STUDENT LEARNING" in text:
            shape.text_frame.text = "FIELD PRACTICUM REVIEW (SIP)"
        elif "Energy-Aware" in text:
            shape.text_frame.text = "AI-POWERED PERSONALIZED TREATMENT PATH RECOMMENDATION SYSTEM"
        elif "Batch Number" in text:
            shape.text_frame.text = "Submitted by:\nKasanagottu Harini\nRoll No: 24951A1229"
        elif "Under the Guidance" in text:
            shape.text_frame.text = "Under the Guidance of\nDr. U Sivaji"
        elif "Department of" in text:
            shape.text_frame.text = "Department of Information Technology"

# Helper function to delete slide and its relationship properly
def delete_slide(prs, index):
    sldIdLst = prs.slides._sldIdLst
    slide_id_element = sldIdLst[index]
    rId = slide_id_element.rId
    if rId in prs.part.rels:
        prs.part.rels.pop(rId)
    sldIdLst.remove(slide_id_element)

# Delete all template slides from 2 to 15 (indices 1 to 14)
num_slides = len(prs.slides)
for _ in range(num_slides - 1):
    delete_slide(prs, 1)

# Mapped Slide Data
slides_data = [
    # Slide 2: Internship Overview
    (
        "Internship Overview",
        [
            ("Duration: 20 Days (3 Weeks)", 0),
            ("Organization: Institute of Aeronautical Engineering, Hyderabad.", 0),
            ("Domains Explored:", 0),
            ("Full-Stack Web Architectures & RESTful APIs", 1),
            ("Explainable AI (XAI) & SHAP Local Attributions", 1),
            ("Ensemble Predictive Modeling (XGBoost)", 1),
            ("Medical Natural Language Processing & RAG", 1),
            ("Worked on:", 0),
            ("Aegis AI - AI-Powered Personalized Treatment Path Recommendation System", 1),
        ],
        None
    ),
    # Slide 3: Objectives
    (
        "Objectives",
        [
            ("Understand modern full-stack web engineering architectures", 0),
            ("Apply predictive modeling (XGBoost) and Explainable AI (SHAP) to solve real-world clinical diagnostic challenges", 0),
            ("Bridge the operational gap between black-box predictions and transparent clinician decision support", 0),
            ("Experience industrial Software Development Life Cycle (SDLC) and Agile sprint workflows", 0),
            ("Enhance technical expertise in API serialization, context-aware RAG processing, and EHR schemas", 0),
        ],
        None
    ),
    # Slide 4: System Overview & Problem Statement
    (
        "System Overview & Problem Statement",
        [
            ("Problem Statement:", 0),
            ("Traditional clinical support tools operate in silos, requiring manual calculator cross-referencing and separate textbook guides.", 1),
            ("Standard medical QA software lacks patient context awareness, generating generic and potentially contraindicated recommendations.", 1),
            ("Conversely, lack of transparency in black-box ML models restricts clinician trust, delaying critical patient triage.", 1),
            ("Proposed Solution:", 0),
            ("A purely software-driven Interactive Clinical Workstation Dashboard that abstracts demographics, stages risks, calculates local SHAP drivers, projects 6-month vital changes, and embeds a context-aware AI Treatment Copilot.", 1),
        ],
        None
    ),
    # Slide 5: System Architecture (CUSTOM FLOWCHART GENERATION)
    (
        "System Architecture",
        [], # Empty points because we will draw shapes!
        None
    ),
    # Slide 6: Module Deep-Dive - Disease Classifier & Risk Engine
    (
        "Module Deep-Dive – Disease Classifier & Risk Engine",
        [
            ("Disease Probability Scoring:", 0),
            ("Automatically assesses symptom indicators and lab weights to output percentage probabilities for Diabetes, Hypertension, CKD, Heart Disease, and Obesity.", 1),
            ("XGBoost Risk Assessment:", 0),
            ("Calculates progression and complication risk percentages.", 1),
            ("Triage Prioritization: Groups patients into severity classes: CRITICAL (>=75%), HIGH (>=50%), MEDIUM (>=30%), or LOW (<30%) to guide care teams.", 1),
        ],
        None
    ),
    # Slide 7: Module Deep-Dive - Explainable AI (SHAP Drivers)
    (
        "Module Deep-Dive – Explainable AI (SHAP Drivers)",
        [
            ("Local Attribution Framework:", 0),
            ("Explains risk predictions using SHAP values to output positive/negative feature contributions.", 1),
            ("Decomposes overall risk score to identify primary drivers (e.g. HbA1c +28%, BMI +15%, Systolic BP -5%).", 1),
            ("Normalization Constraint:", 0),
            ("Values are mathematically normalized to sum to the difference between the patient's overall risk and a baseline value (25.0%).", 1),
            ("Renders visual horizontal bars on the Next.js frontend to provide clinical transparency.", 1),
        ],
        None
    ),
    # Slide 8: Module Deep-Dive - Ranked Pathways & Outcome Simulator
    (
        "Module Deep-Dive – Ranked Pathways & Outcome Simulator",
        [
            ("Therapeutic Pathway Ranking:", 0),
            ("Generates standard care (Path-A), intensive care (Path-B), and lifestyle-only interventions (Path-C) based on clinical severity.", 1),
            ("Outcome Trajectory Simulation:", 0),
            ("Models 6-month vital changes (weight, BMI, blood sugar, blood pressure) under physiological decay rates:", 1),
            ("Enforces expected weight loss (e.g., 12% drop for GLP-1 Path-B, 6% for standard Path-A).", 2),
            ("Estimates HbA1c drops (e.g. -2.1% for intensive, -1.3% for standard).", 2),
        ],
        None
    ),
    # Slide 9: Module Deep-Dive - AI Healthcare Copilot (RAG)
    (
        "Module Deep-Dive – AI Healthcare Copilot (RAG)",
        [
            ("Intent Classification Loop:", 0),
            ("Classifies user queries into 7 intents: Simple Language, Doctor Referral, Treatment, Risk, Lifestyle, Education, and General.", 1),
            ("EHR-Linked Lab Overrides:", 0),
            ("Intercepts answers to enforce safety constraints:", 1),
            ("Sugar Alert: If hba1c > 8.0, blocks high-sugar items (Coke, Mango, Ice Cream).", 2),
            ("Potassium Limit: If creatinine > 1.2, blocks potassium-rich items (Banana, Orange, Chocolate) to prevent hyperkalemia.", 2),
            ("Sodium Clamp: If sbp > 140, blocks high-sodium items (Pizza, Burger, Biryani) to protect blood pressure.", 2),
        ],
        None
    ),
    # Slide 10: Project Output: Dashboard Interface
    (
        "Project Output: Dashboard Interface",
        [
            ("Clinical Workstation UI:", 0),
            ("Single-page slate-dark interface coordinating forms, probability charts, priority gauges, and SHAP attribution bars.", 1),
            ("Integrates Use Case and Sequence diagrams tracing intake validation and ML engine handshakes.", 1),
        ],
        "use_case_diagram_1781458372718.jpg"
    ),
    # Slide 11: Project Output: Outcome Simulation & Copilot Chat
    (
        "Project Output: Outcome Simulation & Copilot Chat",
        [
            ("Prognosis & Guidance Views:", 0),
            ("Renders 6-month outcome prediction tables and charts comparing vital decay paths.", 1),
            ("Integrated AI Treatment Copilot chat drawer displaying collapsible 'Show Copilot Thinking Process' logs and dynamic evidence-cites.", 1),
        ],
        "sequence_diagram_1781458388027.jpg"
    ),
    # Slide 12: Skills Acquired
    (
        "Skills Acquired:",
        [
            ("Technical Skills Acquired:", 0),
            ("Explainable AI (SHAP) & Predictive Modeling (XGBoost)", 1),
            ("Medical NLP (Retrieval-Augmented Generation & Intent Detection)", 1),
            ("Full-Stack Web Development (Next.js & FastAPI REST APIs)", 1),
            ("Relational Database Storing (SQLite)", 1),
            ("Structured EHR Parameterization & Object-Oriented Design", 1),
            ("Soft Skills Developed:", 0),
            ("Agile Sprint Planning & Sprint Execution", 1),
            ("Clinical System Debugging & Accuracy Checking", 1),
            ("Technical Analysis & Architecture Mapping", 1),
        ],
        None
    ),
    # Slide 13: SDGs Addressed (No Title shape in original)
    (
        None,
        [
            ("SDG 3 – Good Health and Well-being: Delivers personalized, guideline-compliant clinical pathways to prevent complication risks.", 0),
            ("SDG 9 – Industry, Innovation and Infrastructure: Builds an innovative, software-driven decision support workstation for digital health.", 0),
            ("SDG 12 – Responsible Consumption and Production: Customizes treatment regimens, preventing medication waste and adverse drug interactions.", 0),
            ("SDGS Addressed:", 0),
        ],
        None
    ),
    # Slide 14: OUTCOMES AND LEARNINGS
    (
        "OUTCOMES AND LEARNINGS",
        [
            ("Key Learnings & Outcomes:", 0),
            ("Mastered full-stack clinical CDSS development and RESTful payload integration.", 1),
            ("Gained hands-on experience translating clinical guidelines (ADA, AHA, KDIGO) into machine learning rules and RAG constraints.", 1),
            ("Successfully optimized software response times and eliminated build warnings across Next.js and FastAPI services.", 1),
        ],
        None
    ),
    # Slide 15: CONCLUSION
    (
        "CONCLUSION",
        [
            ("The project successfully delivered a unified, software-driven workstation that merges chronic disease prediction, visual SHAP explanation, outcome simulation, and a safe, lab-constrained AI Copilot.", 0),
            ("The hands-on exposure to predictive healthcare modeling, medical safety verification, and full-stack software development serves as a solid foundation for future biomedical engineering and systems engineering careers.", 0),
        ],
        None
    ),
    # Slide 16: THANK YOU
    (
        "THANK YOU",
        [],
        None
    )
]

# Generate slides
for idx_slide, (title, points, img_name) in enumerate(slides_data):
    slide = prs.slides.add_slide(prs.slide_layouts[1]) # Layout 1: Head Only Slide
    
    if title is None:
        if slide.shapes.title:
            slide.shapes._spTree.remove(slide.shapes.title._element)
    else:
        slide.shapes.title.text = title

    # Find body placeholder
    body_placeholder = None
    for p in slide.placeholders:
        if p.placeholder_format.type in (2, 7): # BODY or OBJECT
            body_placeholder = p
            break
            
    # Draw custom flowchart for Slide 5: System Architecture
    if title == "System Architecture":
        # Delete body placeholder so we have a clean canvas below the header
        if body_placeholder:
            slide.shapes._spTree.remove(body_placeholder._element)
            
        # Draw 8 horizontal blocks and 7 connecting arrows
        steps = [
            "Patient Data",
            "Data Validation",
            "Risk Prediction\nModel",
            "Treatment Rec.\nEngine",
            "Treatment\nRanking",
            "Outcome\nSimulation",
            "AI Healthcare\nCopilot",
            "PDF Report"
        ]
        
        box_width = Inches(0.92)
        box_height = Inches(1.8)
        spacing = Inches(0.24)
        arrow_width = Inches(0.14)
        
        # Calculate total width to center it horizontally
        # 8 boxes and 7 spaces (which contain arrows)
        total_flowchart_width = (8 * box_width) + (7 * spacing)
        start_left = (Inches(10.0) - total_flowchart_width) / 2
        box_top = Inches(2.2)
        
        for i, step_text in enumerate(steps):
            current_left = start_left + i * (box_width + spacing)
            
            # Create box (Rectangle)
            box = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE, 
                current_left, 
                box_top, 
                box_width, 
                box_height
            )
            
            # Style the box: Aegis clinical teal color
            box.fill.solid()
            box.fill.fore_color.rgb = RGBColor(13, 148, 136) # Teal
            box.line.color.rgb = RGBColor(255, 255, 255)     # White border
            box.line.width = Pt(1.5)
            
            # Write text in box
            tf = box.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = step_text
            p.font.name = 'Calibri'
            p.font.size = Pt(10)
            p.font.bold = True
            p.font.color.rgb = RGBColor(255, 255, 255) # White text
            p.alignment = 1 # Center
            
            # Draw right-pointing arrow if it's not the last step
            if i < 7:
                arrow_left = current_left + box_width + (spacing - arrow_width) / 2
                arrow_top = box_top + (box_height - Inches(0.22)) / 2
                
                arrow = slide.shapes.add_shape(
                    MSO_SHAPE.RIGHT_ARROW, 
                    arrow_left, 
                    arrow_top, 
                    arrow_width, 
                    Inches(0.22)
                )
                
                # Style the arrow
                arrow.fill.solid()
                arrow.fill.fore_color.rgb = RGBColor(180, 180, 180) # Gray
                arrow.line.color.rgb = RGBColor(180, 180, 180)
                
        print("Generated Slide 5 System Architecture Flowchart successfully.")
        
    else:
        # Normal bullet point layout
        if body_placeholder:
            is_image_slide = img_name is not None
            
            # Position adjustments
            if is_image_slide:
                body_placeholder.left = Inches(0.4)
                body_placeholder.top = Inches(0.9)
                body_placeholder.width = Inches(4.4)
                body_placeholder.height = Inches(4.2)
            else:
                body_placeholder.left = Inches(0.31)
                body_placeholder.top = Inches(0.84)
                body_placeholder.width = Inches(9.13)
                body_placeholder.height = Inches(3.82)
                
            tf = body_placeholder.text_frame
            tf.clear()
            
            # Populate text
            for idx, (point_text, level) in enumerate(points):
                if idx == 0:
                    p = tf.paragraphs[0]
                else:
                    p = tf.add_paragraph()
                p.text = point_text
                p.level = level
                p.font.name = 'Calibri'
                if is_image_slide:
                    p.font.size = Pt(11) if level == 2 else (Pt(12) if level == 1 else Pt(14))
                    p.space_after = Pt(4)
                else:
                    p.font.size = Pt(12) if level == 2 else (Pt(13) if level == 1 else Pt(15))
                    p.space_after = Pt(6)
                    
            # Insert image on the right if applicable
            if is_image_slide:
                img_path = os.path.join(images_dir, img_name)
                if os.path.exists(img_path):
                    slide.shapes.add_picture(img_path, Inches(5.0), Inches(1.0), Inches(4.6), Inches(4.2))
                    print(f"Embedded image {img_name} on slide '{title}'")
                else:
                    print(f"Warning: image path {img_path} not found!")

# Save the presentation
prs.save(output_path)
print("Saved exact match presentation successfully to:", output_path)
