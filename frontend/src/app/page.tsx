"use client";

import React, { useState, useEffect } from "react";

// Types
interface PatientIntake {
  name: string;
  age: number;
  gender: string;
  weight: number;
  height: number;
  history: string[];
  symptoms: string[];
  hba1c: number;
  sbp: number;
  dbp: number;
  creatinine: number;
  selected_disease: string;
}

interface DiseaseProb {
  disease: string;
  probability: number;
}

interface SHAPContribution {
  feature: string;
  value: number;
}

interface RiskAssessment {
  disease: string;
  overall_risk_percent: number;
  priority: string;
  disease_progression_risk: number;
  complication_risk: number;
  shap_base_value: number;
  shap_contributions: SHAPContribution[];
}

interface TreatmentPath {
  path_id: string;
  name: string;
  therapies: string[];
  success_score: number;
  description: string;
}

interface SimulationResult {
  path_id: string;
  projected_risk_percent: number;
  projected_risk_reduction: number;
  vitals_changes: {
    weight: { original: number; projected: number; change_str: string };
    bmi: { original: number; projected: number; change_str: string };
    hba1c: { original: number; projected: number; change_str: string };
    blood_pressure: { original: string; projected: string; change_str: string };
  };
  timeline: string;
}

export default function PathfinderDashboard() {
  // Lists for forms
  const allSymptoms = ["Fatigue", "Excessive thirst", "Frequent urination", "Occasional headache", "Blurred vision", "Mild dyspnea", "Bilateral leg swelling", "Foamy urine", "Chest pain on exertion", "Shortness of breath"];
  const allHistory = ["Hypertension", "Type 2 Diabetes", "Obesity", "Sedentary lifestyle", "Active smoking", "Hyperlipidemia", "Family history of CAD"];

  // Preloaded Patient profiles
  const [preloadedProfiles, setPreloadedProfiles] = useState<any[]>([]);

  // Form State
  const [intake, setIntake] = useState<PatientIntake>({
    name: "Leonard Vance",
    age: 58,
    gender: "Male",
    weight: 98.5,
    height: 172,
    history: ["Hypertension", "Sedentary lifestyle"],
    symptoms: ["Fatigue", "Excessive thirst", "Frequent urination"],
    hba1c: 9.1,
    sbp: 150,
    dbp: 95,
    creatinine: 1.1,
    selected_disease: "Diabetes"
  });

  // Analysis State
  const [bmi, setBmi] = useState<number>(33.3);
  const [diseaseProbs, setDiseaseProbs] = useState<DiseaseProb[]>([]);
  const [riskAssessment, setRiskAssessment] = useState<RiskAssessment | null>(null);
  const [treatmentPaths, setTreatmentPaths] = useState<TreatmentPath[]>([]);
  const [loading, setLoading] = useState(false);

  // Selected Path & Simulation State
  const [selectedPathId, setSelectedPathId] = useState<string>("Path-B");
  const [simulation, setSimulation] = useState<SimulationResult | null>(null);
  const [simulating, setSimulating] = useState(false);

  // RAG Chat State
  const [ragQuery, setRagQuery] = useState("");
  const [chatHistory, setChatHistory] = useState<Array<{ 
    role: "user" | "assistant"; 
    text: string;
    intent?: string;
    reasoning?: string;
    showThinking?: boolean;
  }>>([]);
  const [ragLoading, setRagLoading] = useState(false);
  const [isAssistantExpanded, setIsAssistantExpanded] = useState(true);
  const chatEndRef = React.useRef<HTMLDivElement>(null);

  const toggleThinking = (index: number) => {
    setChatHistory(prev => prev.map((msg, idx) => {
      if (idx === index) {
        return { ...msg, showThinking: !msg.showThinking };
      }
      return msg;
    }));
  };

  // Auto-scroll chat to bottom
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [chatHistory]);

  // Load Preloads
  useEffect(() => {
    const fetchPreloads = async () => {
      try {
        const res = await fetch("http://localhost:8000/api/preloaded-patients");
        const data = await res.json();
        setPreloadedProfiles(data);
      } catch (err) {
        console.error("Error fetching preloads:", err);
      }
    };
    fetchPreloads();
  }, []);

  // Run initial analysis on start
  useEffect(() => {
    runAnalysis(intake);
  }, []);

  // Run analysis pipeline
  const runAnalysis = async (currentIntake: PatientIntake) => {
    setLoading(true);
    try {
      const res = await fetch("http://localhost:8000/api/analyze-intake", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(currentIntake)
      });
      const data = await res.json();
      
      setBmi(data.bmi);
      setDiseaseProbs(data.disease_probabilities);
      setRiskAssessment(data.risk_assessment);
      setTreatmentPaths(data.treatment_pathways);
      
      // Auto-select optimal pathway (first in ranked list)
      if (data.treatment_pathways.length > 0) {
        const firstPathId = data.treatment_pathways[0].path_id;
        setSelectedPathId(firstPathId);
        runSimulation(currentIntake, data.selected_disease, firstPathId, data.risk_assessment.overall_risk_percent);
      }
    } catch (err) {
      console.error("Error analyzing intake:", err);
    } finally {
      setLoading(false);
    }
  };

  // Run Outcome Simulation
  const runSimulation = async (
    currentIntake: PatientIntake, 
    disease: string, 
    pathId: string, 
    riskPct: number
  ) => {
    setSimulating(true);
    try {
      const res = await fetch("http://localhost:8000/api/simulate-path", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          intake: currentIntake,
          selected_disease: disease,
          path_id: pathId,
          current_risk: riskPct
        })
      });
      const data = await res.json();
      setSimulation(data);
    } catch (err) {
      console.error("Error simulating outcome:", err);
    } finally {
      setSimulating(false);
    }
  };

  // Handle Form Inputs
  const handlePreloadClick = (profile: any) => {
    const updated = {
      name: profile.name.split(" (")[0],
      age: profile.age,
      gender: profile.gender,
      weight: profile.weight,
      height: profile.height,
      history: profile.history,
      symptoms: profile.symptoms,
      hba1c: profile.hba1c,
      sbp: profile.sbp,
      dbp: profile.dbp,
      creatinine: profile.creatinine,
      selected_disease: profile.selected_disease
    };
    setIntake(updated);
    runAnalysis(updated);
  };

  const handleCheckboxToggle = (val: string, field: "history" | "symptoms") => {
    setIntake(prev => {
      const list = prev[field];
      const updatedList = list.includes(val)
        ? list.filter(item => item !== val)
        : [...list, val];
      return { ...prev, [field]: updatedList };
    });
  };

  const handleFormSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    runAnalysis(intake);
  };

  const handlePathSelect = (pathId: string) => {
    setSelectedPathId(pathId);
    if (riskAssessment) {
      runSimulation(intake, riskAssessment.disease, pathId, riskAssessment.overall_risk_percent);
    }
  };

  // PDF Export
  const handleExport = async () => {
    if (!riskAssessment || !simulation) return;
    try {
      const res = await fetch("http://localhost:8000/api/export-report", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          intake: intake,
          analysis: {
            selected_disease: riskAssessment.disease,
            risk_assessment: riskAssessment
          },
          simulation: simulation
        })
      });
      const data = await res.json();
      
      // Open in a new printable window
      const printWindow = window.open("", "_blank");
      if (printWindow) {
        printWindow.document.write(data.html_content);
        printWindow.document.close();
        printWindow.focus();
        printWindow.print();
      }
    } catch (err) {
      console.error("Error exporting report:", err);
    }
  };

  // Dynamic Greeting based on current patient & path selection
  useEffect(() => {
    if (riskAssessment) {
      setChatHistory([
        {
          role: "assistant",
          text: `Hello! I am your **AI Treatment Assistant & Copilot**. I have loaded the clinical profile for **${intake.name}** (${intake.age}yo ${intake.gender}, Focus: **${riskAssessment.disease}**, Risk: **${riskAssessment.overall_risk_percent}%**, Selected Pathway: **${selectedPathId}**).\n\nAsk me specific questions like "Why this treatment?", "What diet should I follow?", "What exercises are recommended?", "What are the side effects?", "How can I reduce my risk?", or "Explain like I'm 10 years old".`
        }
      ]);
    }
  }, [intake.name, intake.age, intake.gender, riskAssessment?.disease, riskAssessment?.overall_risk_percent, selectedPathId]);

  // RAG Chat Submission with full patient context
  const handleRagSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!ragQuery.trim()) return;

    const query = ragQuery;
    setChatHistory(prev => [...prev, { role: "user", text: query }]);
    setRagQuery("");
    setRagLoading(true);

    try {
      const res = await fetch("http://localhost:8000/api/rag/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query: query,
          patient_context: {
            intake: intake,
            risk_assessment: riskAssessment,
            selected_disease: riskAssessment?.disease || intake.selected_disease,
            selected_path_id: selectedPathId,
            simulation: simulation
          }
        })
      });
      const data = await res.json();
      setChatHistory(prev => [...prev, { 
        role: "assistant", 
        text: data.response,
        intent: data.intent,
        reasoning: data.reasoning,
        showThinking: false
      }]);
    } catch (err) {
      setChatHistory(prev => [...prev, { role: "assistant", text: "Error fetching clinical recommendations." }]);
    } finally {
      setRagLoading(false);
    }
  };

  // Click handler for suggestion chips
  const handleSuggestionClick = async (queryText: string) => {
    if (ragLoading) return;
    setChatHistory(prev => [...prev, { role: "user", text: queryText }]);
    setRagLoading(true);

    try {
      const res = await fetch("http://localhost:8000/api/rag/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query: queryText,
          patient_context: {
            intake: intake,
            risk_assessment: riskAssessment,
            selected_disease: riskAssessment?.disease || intake.selected_disease,
            selected_path_id: selectedPathId,
            simulation: simulation
          }
        })
      });
      const data = await res.json();
      setChatHistory(prev => [...prev, { 
        role: "assistant", 
        text: data.response,
        intent: data.intent,
        reasoning: data.reasoning,
        showThinking: false
      }]);
    } catch (err) {
      setChatHistory(prev => [...prev, { role: "assistant", text: "Error fetching clinical recommendations." }]);
    } finally {
      setRagLoading(false);
    }
  };

  const formatMessageText = (text: string) => {
    return text.split("\n").map((line, idx) => {
      const parts = line.split(/\*\*([^*]+)\*\*/g);
      return (
        <div key={idx} className={line.trim() === "" ? "h-2" : "min-h-[14px]"}>
          {parts.map((part, pIdx) => {
            if (pIdx % 2 === 1) {
              return <strong key={pIdx} className="text-teal-400 font-semibold">{part}</strong>;
            }
            return part;
          })}
        </div>
      );
    });
  };

  return (
    <div className="flex flex-col min-h-screen bg-[#070a13] text-[#f8fafc]">
      {/* Top Header */}
      <header className="flex items-center justify-between px-6 py-4 border-b border-slate-900 bg-[#0c1222]">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-lg bg-teal-500 flex items-center justify-center font-bold text-slate-950 text-lg shadow-[0_0_15px_rgba(13,148,136,0.3)]">
            T
          </div>
          <div>
            <h1 className="text-xl font-bold tracking-tight bg-gradient-to-r from-teal-400 to-indigo-400 bg-clip-text text-transparent">
              PATHFINDER AI
            </h1>
            <p className="text-[10px] text-slate-400 font-semibold uppercase tracking-wider">
              Personalized Treatment Pathway Engine & Outcome Simulator
            </p>
          </div>
        </div>

        {/* Action Controls */}
        <div className="flex items-center gap-3">
          <button
            onClick={handleExport}
            disabled={!riskAssessment || !simulation}
            className="bg-gradient-to-r from-teal-600 to-teal-500 hover:from-teal-500 hover:to-teal-400 disabled:opacity-50 text-slate-950 font-bold px-4 py-2 rounded-lg text-xs transition shadow-md flex items-center gap-2"
          >
            🖨️ Export PDF Medical Report
          </button>
        </div>
      </header>

      {/* Main Grid Workspace */}
      <main className="flex-1 grid grid-cols-1 xl:grid-cols-12 overflow-y-auto p-6 gap-6">
        
        {/* Left Column: Intake & Disease Selection (xl:col-span-4) */}
        <section className="xl:col-span-4 flex flex-col gap-6">
          
          {/* Quick Preload Profiles */}
          <div className="bg-[#0c1222] border border-slate-900 rounded-xl p-4">
            <h3 className="text-xs font-bold uppercase text-slate-400 tracking-wider mb-2.5">
              Preload Quick Demo Profiles
            </h3>
            <div className="grid grid-cols-2 gap-2">
              {preloadedProfiles.map((p) => (
                <button
                  key={p.id}
                  onClick={() => handlePreloadClick(p)}
                  className="bg-[#131b2e]/60 border border-slate-800/80 hover:border-teal-500/50 rounded-lg p-2 text-left transition text-[11px]"
                >
                  <span className="font-bold text-slate-200 block truncate">{p.name.split(" ")[0]} {p.name.split(" ")[1]}</span>
                  <span className="text-slate-500 block mt-0.5 uppercase tracking-wide text-[9px] font-semibold text-teal-400">{p.selected_disease}</span>
                </button>
              ))}
            </div>
          </div>

          {/* Manual Patient Intake Form */}
          <div className="bg-[#0c1222] border border-slate-900 rounded-xl p-5 flex-1">
            <h3 className="text-xs font-bold uppercase text-slate-400 tracking-wider mb-4 border-b border-slate-900 pb-2">
              Patient Intake & Labs Form
            </h3>
            <form onSubmit={handleFormSubmit} className="space-y-4 text-xs">
              
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-slate-400 block mb-1">Patient Name</label>
                  <input
                    type="text"
                    value={intake.name}
                    onChange={(e) => setIntake(prev => ({ ...prev, name: e.target.value }))}
                    className="w-full bg-[#131b2e] border border-slate-800 rounded px-2.5 py-1.5 focus:border-teal-500/50 text-slate-200"
                  />
                </div>
                <div>
                  <label className="text-slate-400 block mb-1">Primary Disease Focus</label>
                  <select
                    value={intake.selected_disease}
                    onChange={(e) => setIntake(prev => ({ ...prev, selected_disease: e.target.value }))}
                    className="w-full bg-[#131b2e] border border-slate-800 rounded px-2.5 py-1.5 focus:border-teal-500/50 text-slate-200"
                  >
                    <option value="Diabetes">Type 2 Diabetes</option>
                    <option value="Hypertension">Hypertension</option>
                    <option value="CKD">Chronic Kidney Disease (CKD)</option>
                    <option value="Heart Disease">Heart Disease</option>
                    <option value="Obesity">Obesity</option>
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-3 gap-3">
                <div>
                  <label className="text-slate-400 block mb-1">Age</label>
                  <input
                    type="number"
                    value={intake.age}
                    onChange={(e) => setIntake(prev => ({ ...prev, age: parseInt(e.target.value) || 0 }))}
                    className="w-full bg-[#131b2e] border border-slate-800 rounded px-2.5 py-1.5 text-slate-200"
                  />
                </div>
                <div>
                  <label className="text-slate-400 block mb-1">Weight (kg)</label>
                  <input
                    type="number"
                    step="0.1"
                    value={intake.weight}
                    onChange={(e) => setIntake(prev => ({ ...prev, weight: parseFloat(e.target.value) || 0 }))}
                    className="w-full bg-[#131b2e] border border-slate-800 rounded px-2.5 py-1.5 text-slate-200"
                  />
                </div>
                <div>
                  <label className="text-slate-400 block mb-1">Height (cm)</label>
                  <input
                    type="number"
                    value={intake.height}
                    onChange={(e) => setIntake(prev => ({ ...prev, height: parseInt(e.target.value) || 0 }))}
                    className="w-full bg-[#131b2e] border border-slate-800 rounded px-2.5 py-1.5 text-slate-200"
                  />
                </div>
              </div>

              <div className="grid grid-cols-4 gap-2">
                <div className="col-span-2">
                  <label className="text-slate-400 block mb-1">Blood Pressure (BP)</label>
                  <div className="flex items-center gap-1">
                    <input
                      type="number"
                      placeholder="SBP"
                      value={intake.sbp}
                      onChange={(e) => setIntake(prev => ({ ...prev, sbp: parseInt(e.target.value) || 0 }))}
                      className="w-full bg-[#131b2e] border border-slate-800 rounded px-2 py-1.5 text-slate-200 text-center font-mono"
                    />
                    <span className="text-slate-600">/</span>
                    <input
                      type="number"
                      placeholder="DBP"
                      value={intake.dbp}
                      onChange={(e) => setIntake(prev => ({ ...prev, dbp: parseInt(e.target.value) || 0 }))}
                      className="w-full bg-[#131b2e] border border-slate-800 rounded px-2 py-1.5 text-slate-200 text-center font-mono"
                    />
                  </div>
                </div>
                <div>
                  <label className="text-slate-400 block mb-1">HbA1c (%)</label>
                  <input
                    type="number"
                    step="0.1"
                    value={intake.hba1c}
                    onChange={(e) => setIntake(prev => ({ ...prev, hba1c: parseFloat(e.target.value) || 0 }))}
                    className="w-full bg-[#131b2e] border border-slate-800 rounded px-2.5 py-1.5 text-slate-200 font-mono"
                  />
                </div>
                <div>
                  <label className="text-slate-400 block mb-1">Creatinine</label>
                  <input
                    type="number"
                    step="0.01"
                    value={intake.creatinine}
                    onChange={(e) => setIntake(prev => ({ ...prev, creatinine: parseFloat(e.target.value) || 0 }))}
                    className="w-full bg-[#131b2e] border border-slate-800 rounded px-2.5 py-1.5 text-slate-200 font-mono"
                  />
                </div>
              </div>

              {/* Checkboxes Symptoms */}
              <div>
                <label className="text-slate-400 block mb-1.5">Active Symptoms</label>
                <div className="grid grid-cols-2 gap-1.5 max-h-[100px] overflow-y-auto bg-slate-950/40 p-2 rounded border border-slate-900">
                  {allSymptoms.map((symp) => (
                    <label key={symp} className="flex items-center gap-1.5 text-[10px] text-slate-300">
                      <input
                        type="checkbox"
                        checked={intake.symptoms.includes(symp)}
                        onChange={() => handleCheckboxToggle(symp, "symptoms")}
                        className="rounded accent-teal-500 bg-[#131b2e]"
                      />
                      <span className="truncate">{symp}</span>
                    </label>
                  ))}
                </div>
              </div>

              {/* Checkboxes History */}
              <div>
                <label className="text-slate-400 block mb-1.5">Medical History & Risk Factors</label>
                <div className="grid grid-cols-2 gap-1.5 max-h-[100px] overflow-y-auto bg-slate-950/40 p-2 rounded border border-slate-900">
                  {allHistory.map((hist) => (
                    <label key={hist} className="flex items-center gap-1.5 text-[10px] text-slate-300">
                      <input
                        type="checkbox"
                        checked={intake.history.includes(hist)}
                        onChange={() => handleCheckboxToggle(hist, "history")}
                        className="rounded accent-teal-500 bg-[#131b2e]"
                      />
                      <span className="truncate">{hist}</span>
                    </label>
                  ))}
                </div>
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full bg-teal-500 text-[#070a13] font-bold py-2 rounded-lg hover:bg-teal-400 transition shadow-[0_0_12px_rgba(20,184,166,0.2)]"
              >
                {loading ? "Re-Evaluating Patient Profile..." : "Evaluate Risks & Generate Paths"}
              </button>

            </form>
          </div>
        </section>

        {/* Center Column: Condition Classifier, Risk Attribution, & SHAP (xl:col-span-4) */}
        <section className="xl:col-span-4 flex flex-col gap-6">
          
          {/* Disease Predictions list */}
          <div className="bg-[#0c1222] border border-slate-900 rounded-xl p-5">
            <h3 className="text-xs font-bold uppercase text-slate-400 tracking-wider mb-3.5">
              Likely Conditions (Disease Classifier)
            </h3>
            <div className="space-y-2.5">
              {diseaseProbs.slice(0, 3).map((d) => {
                const isActive = riskAssessment?.disease === d.disease;
                return (
                  <div key={d.disease} className={`p-3 rounded-lg border flex justify-between items-center ${isActive ? "bg-teal-500/10 border-teal-500/30 font-semibold" : "bg-slate-950/40 border-slate-900"}`}>
                    <span className={isActive ? "text-teal-400" : "text-slate-300"}>{d.disease}</span>
                    <div className="flex items-center gap-3">
                      <span className="font-mono text-slate-300">{d.probability}%</span>
                      {isActive && (
                        <span className="bg-teal-500 text-slate-950 text-[9px] px-1.5 py-0.5 rounded font-bold uppercase">Focus</span>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Risk Dashboard Card */}
          {riskAssessment && (
            <div className="bg-[#0c1222] border border-slate-900 rounded-xl p-5 flex-1 flex flex-col justify-between">
              <div>
                <h3 className="text-xs font-bold uppercase text-slate-400 tracking-wider mb-4 border-b border-slate-900 pb-2">
                  Clinical Risk Assessment
                </h3>
                
                {/* Circular Gauge / Center Score */}
                <div className="flex flex-col items-center py-4">
                  <div className="relative w-28 h-28 flex items-center justify-center">
                    {/* Ring background */}
                    <svg className="absolute w-full h-full transform -rotate-90">
                      <circle cx="56" cy="56" r="46" stroke="#1e293b" strokeWidth="8" fill="none" />
                      <circle
                        cx="56"
                        cy="56"
                        r="46"
                        stroke={riskAssessment.overall_risk_percent > 65 ? "#ef4444" : "#0d9488"}
                        strokeWidth="8"
                        fill="none"
                        strokeDasharray={2 * Math.PI * 46}
                        strokeDashoffset={2 * Math.PI * 46 * (1 - riskAssessment.overall_risk_percent / 100)}
                        className="transition-all duration-500"
                      />
                    </svg>
                    <div className="text-center">
                      <span className="text-2xl font-bold font-mono tracking-tight">{riskAssessment.overall_risk_percent}%</span>
                      <span className="block text-[9px] text-slate-400 uppercase font-semibold mt-0.5">{riskAssessment.priority}</span>
                    </div>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-3 text-center py-2">
                  <div className="bg-slate-950/40 border border-slate-900 p-2.5 rounded-lg">
                    <span className="text-[10px] text-slate-500 block uppercase font-semibold">Progression Risk</span>
                    <span className="text-sm font-bold font-mono text-slate-200 mt-1 block">{riskAssessment.disease_progression_risk}%</span>
                  </div>
                  <div className="bg-slate-950/40 border border-slate-900 p-2.5 rounded-lg">
                    <span className="text-[10px] text-slate-500 block uppercase font-semibold">Complications</span>
                    <span className="text-sm font-bold font-mono text-slate-200 mt-1 block">{riskAssessment.complication_risk}%</span>
                  </div>
                </div>
              </div>

              {/* Explainability Attributions (SHAP) */}
              <div className="mt-6 border-t border-slate-900 pt-4">
                <h4 className="text-[10px] font-bold text-slate-400 uppercase tracking-wider mb-3">
                  Why Risk Is {riskAssessment.priority} (SHAP Attribution)
                </h4>
                <div className="space-y-3">
                  {riskAssessment.shap_contributions.map((item) => {
                    const isPositive = item.value >= 0;
                    const barWidth = Math.min(100, Math.abs(item.value) * 1.5);
                    return (
                      <div key={item.feature} className="text-xs">
                        <div className="flex justify-between text-[10px] text-slate-400 mb-0.5">
                          <span>{item.feature}</span>
                          <span className={`font-mono font-bold ${isPositive ? "text-red-400" : "text-emerald-400"}`}>
                            {isPositive ? "+" : ""}{item.value}%
                          </span>
                        </div>
                        <div className="flex items-center h-1.5 w-full bg-slate-950 rounded-full overflow-hidden relative">
                          <div className="absolute left-1/2 w-0.5 h-full bg-slate-800 z-10"></div>
                          <div
                            className={`h-full absolute z-20 rounded-full ${isPositive ? "bg-red-500/80 left-1/2" : "bg-emerald-500/80 right-1/2"}`}
                            style={{
                              width: `${barWidth}%`,
                              [isPositive ? 'left' : 'right']: '50%'
                            }}
                          ></div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>

            </div>
          )}
        </section>

        {/* Right Column: Ranked Pathways & Outcome Simulator (xl:col-span-4) */}
        <section className="xl:col-span-4 flex flex-col gap-6">
          
          {/* Treatment Path Options */}
          <div className="bg-[#0c1222] border border-slate-900 rounded-xl p-5">
            <h3 className="text-xs font-bold uppercase text-slate-400 tracking-wider mb-4 border-b border-slate-900 pb-2">
              Ranked Treatment Pathways
            </h3>
            
            <div className="space-y-3">
              {treatmentPaths.map((path) => {
                const isSelected = selectedPathId === path.path_id;
                return (
                  <button
                    key={path.path_id}
                    onClick={() => handlePathSelect(path.path_id)}
                    className={`w-full text-left p-3.5 rounded-lg border transition-all ${
                      isSelected
                        ? "bg-teal-500/10 border-teal-500/40 shadow-sm"
                        : "bg-slate-950/40 border-slate-900 hover:border-slate-800"
                    }`}
                  >
                    <div className="flex justify-between items-center mb-1">
                      <span className={`text-xs font-bold ${isSelected ? "text-teal-400" : "text-slate-200"}`}>
                        {path.path_id} • {path.name}
                      </span>
                      <span className="text-xs font-bold text-emerald-400 font-mono">{path.success_score}% Success</span>
                    </div>
                    
                    <p className="text-[10px] text-slate-400 leading-normal mt-1.5">
                      {path.description}
                    </p>
                    
                    {/* Tiny badge therapies */}
                    <div className="flex flex-wrap gap-1 mt-2.5">
                      {path.therapies.map((th) => (
                        <span key={th} className="bg-slate-900 text-slate-300 text-[9px] px-1.5 py-0.5 rounded border border-slate-800">
                          {th}
                        </span>
                      ))}
                    </div>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Outcome Simulator */}
          <div className="bg-[#0c1222] border border-slate-900 rounded-xl p-5 flex-1 flex flex-col justify-between">
            <div>
              <h3 className="text-xs font-bold uppercase text-slate-400 tracking-wider mb-4 border-b border-slate-900 pb-2 flex items-center justify-between">
                <span>Treatment Outcome Simulator</span>
                <span className="text-[9px] bg-teal-500/20 text-teal-400 px-1.5 py-0.5 rounded font-bold">6-Month Forecast</span>
              </h3>

              {simulating || !simulation ? (
                <div className="flex-1 flex flex-col items-center justify-center text-slate-400 py-12">
                  <div className="w-5 h-5 border-2 border-teal-500 border-t-transparent rounded-full animate-spin"></div>
                  <p className="mt-3 text-[10px] uppercase tracking-wide">Predicting outcomes...</p>
                </div>
              ) : (
                <div className="space-y-4">
                  
                  {/* Risk Reduction simulation comparison */}
                  <div className="flex justify-between items-center bg-slate-950/50 p-3 rounded-lg border border-slate-900">
                    <div>
                      <span className="text-[10px] text-slate-500 block uppercase font-semibold">Current Risk</span>
                      <b className="text-red-400 font-mono text-sm">{riskAssessment?.overall_risk_percent}%</b>
                    </div>
                    <div className="text-center font-bold text-teal-400 text-xs px-2 py-0.5 bg-teal-500/10 border border-teal-500/25 rounded">
                      &darr; {simulation.projected_risk_reduction}% Risk Reduction
                    </div>
                    <div className="text-right">
                      <span className="text-[10px] text-slate-500 block uppercase font-semibold">Projected Risk</span>
                      <b className="text-emerald-400 font-mono text-sm">{simulation.projected_risk_percent}%</b>
                    </div>
                  </div>

                  {/* Vitals Improvements list */}
                  <div className="space-y-2.5">
                    {Object.entries(simulation.vitals_changes).map(([key, change]: [string, any]) => {
                      const name = key.replace("_", " ").toUpperCase();
                      return (
                        <div key={key} className="text-xs flex justify-between items-center border-b border-slate-900/60 pb-2">
                          <span className="text-slate-400 font-medium">{name === "HBA1C" ? "HbA1c Level" : name}</span>
                          <div className="flex items-center gap-3">
                            <span className="text-slate-500 font-mono">{change.original}</span>
                            <span className="text-slate-600">&rarr;</span>
                            <span className="text-emerald-400 font-bold font-mono">{change.projected}</span>
                            <span className="text-[10px] text-slate-500 font-medium">({change.change_str})</span>
                          </div>
                        </div>
                      );
                    })}
                  </div>

                </div>
              )}
            </div>

            {/* floating button for RAG Guideline Lookup */}
            <div className="mt-6 border-t border-slate-900 pt-4 flex justify-between items-center text-[10px] text-slate-500">
              <span>Guideline Standard: <b>WHO/ADA/AHA</b></span>
              <span>Timeline: <b>6 Months Prognosis</b></span>
            </div>
          </div>
        </section>

      </main>

      {/* AI Treatment Assistant Panel */}
      {isAssistantExpanded ? (
        <footer className="border-t border-slate-900 bg-[#0c1222]/98 shadow-[0_-8px_30px_rgba(0,0,0,0.5)] z-40 transition-all duration-300 w-full flex flex-col p-4">
          {/* Header */}
          <div className="flex justify-between items-center border-b border-slate-900 pb-2 mb-3">
            <div className="flex items-center gap-2">
              <span className="flex h-2 w-2 relative">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-teal-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2 w-2 bg-teal-500"></span>
              </span>
              <h4 className="text-xs font-bold text-teal-400 uppercase tracking-wide">🧠 AI Treatment Assistant & Clinical Copilot</h4>
              {riskAssessment && (
                <span className="text-[10px] text-slate-400 font-medium ml-4 hidden md:inline bg-slate-900/60 px-2 py-0.5 rounded border border-slate-800/80">
                  Patient: <b>{intake.name}</b> • Focus: <b>{riskAssessment.disease}</b> • Pathway: <b>{selectedPathId}</b> • Risk: <b className={riskAssessment.overall_risk_percent > 65 ? "text-red-400" : "text-emerald-400"}>{riskAssessment.overall_risk_percent}%</b>
                </span>
              )}
            </div>
            <button 
              onClick={() => setIsAssistantExpanded(false)}
              className="text-xs text-slate-500 hover:text-slate-300 font-bold px-2 py-0.5 rounded hover:bg-slate-900 transition"
            >
              Collapse [−]
            </button>
          </div>

          <div className="flex flex-col md:flex-row gap-4 flex-1 min-h-0">
            {/* Left: Chat history */}
            <div className="flex-1 flex flex-col bg-slate-950/80 border border-slate-800/80 rounded-lg overflow-hidden h-[180px]">
              <div className="flex-1 overflow-y-auto p-3 text-[11px] space-y-2.5 scrollbar-thin select-text">
                {chatHistory.map((msg, idx) => (
                  <div key={idx} className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
                    <div className={`max-w-[85%] rounded-lg p-2.5 leading-relaxed ${
                      msg.role === "user" 
                        ? "bg-teal-500/10 border border-teal-500/20 text-teal-300 rounded-tr-none" 
                        : "bg-slate-900/80 border border-slate-800 text-slate-300 rounded-tl-none font-sans"
                    }`}>
                      <span className="text-[8px] uppercase tracking-wider text-slate-500 block mb-0.5 font-bold">
                        {msg.role === "user" ? "You" : "AI Copilot"}
                      </span>
                      
                      {/* Hidden Reasoning Collapsible Box */}
                      {msg.role === "assistant" && msg.reasoning && (
                        <div className="mb-2 text-[10px] bg-slate-950/80 border border-slate-900 rounded-lg p-2 glow-indigo/10">
                          <button 
                            type="button"
                            onClick={() => toggleThinking(idx)}
                            className="flex items-center gap-1 text-teal-400 hover:text-teal-300 font-bold focus:outline-none transition cursor-pointer"
                          >
                            <span>🧠</span>
                            <span>{msg.showThinking ? "Hide Cognitive Plan" : "Show Copilot Thinking Process"}</span>
                            {msg.intent && (
                              <span className="text-[8px] bg-teal-500/10 text-teal-400 px-1.5 py-0.2 rounded font-mono font-bold ml-2 border border-teal-500/20">{msg.intent}</span>
                            )}
                          </button>
                          {msg.showThinking && (
                            <p className="mt-1.5 text-slate-400 font-mono text-[9px] leading-relaxed border-t border-slate-900 pt-1.5 whitespace-pre-line">
                              {msg.reasoning}
                            </p>
                          )}
                        </div>
                      )}

                      <div className="space-y-1">
                        {formatMessageText(msg.text)}
                      </div>
                    </div>
                  </div>
                ))}
                {ragLoading && (
                  <div className="flex justify-start">
                    <div className="bg-slate-900/40 border border-slate-850 p-2.5 rounded-lg rounded-tl-none text-[10px] text-slate-500 flex items-center gap-2">
                      <div className="w-3 h-3 border-2 border-teal-500 border-t-transparent rounded-full animate-spin"></div>
                      <span>Searching clinical guidelines and patient data...</span>
                    </div>
                  </div>
                )}
                <div ref={chatEndRef} />
              </div>
              
              {/* Input box */}
              <form onSubmit={handleRagSearch} className="flex border-t border-slate-900 bg-slate-900/40">
                <input
                  type="text"
                  value={ragQuery}
                  onChange={(e) => setRagQuery(e.target.value)}
                  placeholder={`Ask about ${intake.name || "patient"}'s care plan, diet, exercise, or WHO guidelines...`}
                  className="flex-1 bg-transparent px-3 py-2 text-xs text-slate-100 placeholder-slate-500 focus:outline-none"
                />
                <button
                  type="submit"
                  disabled={ragLoading || !ragQuery.trim()}
                  className="bg-teal-500 hover:bg-teal-400 disabled:opacity-40 disabled:hover:bg-teal-500 text-slate-950 font-bold px-5 py-2 text-xs transition flex items-center gap-1.5"
                >
                  Send ⚡
                </button>
              </form>
            </div>

            {/* Right: Quick Suggestion Chips */}
            <div className="w-full md:w-[260px] flex flex-col gap-2 bg-[#080d1a] border border-slate-900 rounded-lg p-3 overflow-y-auto max-h-[180px] scrollbar-thin">
              <span className="text-[9px] font-bold uppercase tracking-wider text-slate-500 mb-1 block">Quick Clinical Queries</span>
              
              <button 
                onClick={() => handleSuggestionClick(`Why was this treatment selected?`)}
                className="w-full text-left bg-slate-900/60 border border-slate-850 hover:border-teal-500/50 hover:bg-slate-900 p-2 rounded text-[10px] text-slate-300 font-medium transition-all"
              >
                ❓ Why was {selectedPathId} selected?
              </button>

              <button 
                onClick={() => handleSuggestionClick(`What diet should this patient follow?`)}
                className="w-full text-left bg-slate-900/60 border border-slate-850 hover:border-teal-500/50 hover:bg-slate-900 p-2 rounded text-[10px] text-slate-300 font-medium transition-all"
              >
                🥗 Generate Custom Diet Plan
              </button>

              <button 
                onClick={() => handleSuggestionClick(`What exercises are recommended?`)}
                className="w-full text-left bg-slate-900/60 border border-slate-850 hover:border-teal-500/50 hover:bg-slate-900 p-2 rounded text-[10px] text-slate-300 font-medium transition-all"
              >
                🏃 Recommended Exercise Routine
              </button>

              <button 
                onClick={() => handleSuggestionClick(`What side effects should be monitored?`)}
                className="w-full text-left bg-slate-900/60 border border-slate-850 hover:border-teal-500/50 hover:bg-slate-900 p-2 rounded text-[10px] text-slate-300 font-medium transition-all"
              >
                ⚠️ Medication Side Effects
              </button>

              <button 
                onClick={() => handleSuggestionClick(`How can projected risk be reduced?`)}
                className="w-full text-left bg-slate-900/60 border border-slate-850 hover:border-teal-500/50 hover:bg-slate-900 p-2 rounded text-[10px] text-slate-300 font-medium transition-all"
              >
                🎯 How to reduce risk below 30%?
              </button>

              <button 
                onClick={() => handleSuggestionClick(`Explain ${riskAssessment?.disease || "this disease"} like I'm 10 years old`)}
                className="w-full text-left bg-slate-900/60 border border-slate-850 hover:border-teal-500/50 hover:bg-slate-900 p-2 rounded text-[10px] text-slate-300 font-medium transition-all"
              >
                👶 Explain like I'm 10 years old
              </button>

              <button 
                onClick={() => handleSuggestionClick(`Show guidelines and supporting studies`)}
                className="w-full text-left bg-slate-900/60 border border-slate-850 hover:border-teal-500/50 hover:bg-slate-900 p-2 rounded text-[10px] text-slate-300 font-medium transition-all"
              >
                📚 Show WHO/ADA evidence
              </button>
            </div>
          </div>
        </footer>
      ) : (
        <footer 
          onClick={() => setIsAssistantExpanded(true)}
          className="border-t border-slate-900 bg-[#0c1222]/98 shadow-[0_-8px_30px_rgba(0,0,0,0.5)] z-40 transition-all duration-300 w-full flex items-center justify-between p-3 px-6 cursor-pointer hover:bg-[#0e1628]"
        >
          <div className="flex items-center gap-3">
            <span className="flex h-2 w-2 relative">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-teal-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-teal-500"></span>
            </span>
            <span className="text-xs font-bold text-teal-400 uppercase tracking-wide">🧠 AI Treatment Assistant & Copilot</span>
            {riskAssessment && (
              <span className="text-[10px] text-slate-400 font-medium ml-4 hidden md:inline">
                Active Context: <b>{intake.name}</b> ({riskAssessment.disease}) • Selected Path: <b>{selectedPathId}</b> • Click to expand
              </span>
            )}
          </div>
          <span className="text-xs text-teal-500 hover:text-teal-400 font-bold">Expand Assistant [+]</span>
        </footer>
      )}
    </div>
  );
}
