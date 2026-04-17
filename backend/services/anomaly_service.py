"""Anomaly detection service for medical lab values."""

from typing import Dict, List, Any


# ─── Anomaly Rules ───
# Each rule: parameter_name → list of (condition_fn, status, message)
ANOMALY_RULES = {
    "Fasting Blood Sugar": [
        (lambda v: v > 200, "critical", "Critically high fasting blood sugar ({value} mg/dL). Immediate medical attention advised."),
        (lambda v: v > 140, "critical", "High fasting blood sugar ({value} mg/dL). Indicates uncontrolled diabetes."),
        (lambda v: v > 110, "warning", "Elevated fasting blood sugar ({value} mg/dL). Pre-diabetic range."),
        (lambda v: v < 70, "warning", "Low fasting blood sugar ({value} mg/dL). Risk of hypoglycemia."),
        (lambda v: v < 54, "critical", "Critically low blood sugar ({value} mg/dL). Immediate attention needed."),
    ],
    "Post Prandial Sugar": [
        (lambda v: v > 250, "critical", "Critically high post-prandial sugar ({value} mg/dL)."),
        (lambda v: v > 140, "warning", "Elevated post-prandial sugar ({value} mg/dL). Above normal range."),
        (lambda v: v > 200, "critical", "High post-prandial sugar ({value} mg/dL). Indicates diabetes."),
    ],
    "Hba1C": [
        (lambda v: v > 9.0, "critical", "Very high HbA1c ({value}%). Poor glycemic control over 3 months."),
        (lambda v: v > 6.5, "critical", "High HbA1c ({value}%). Indicates diabetes."),
        (lambda v: v > 5.7, "warning", "Elevated HbA1c ({value}%). Pre-diabetic range."),
    ],
    "Systolic Bp": [
        (lambda v: v > 180, "critical", "Hypertensive crisis ({value} mmHg). Seek emergency care."),
        (lambda v: v > 140, "critical", "High blood pressure Stage 2 ({value} mmHg)."),
        (lambda v: v > 130, "warning", "Elevated blood pressure Stage 1 ({value} mmHg)."),
        (lambda v: v > 120, "warning", "Slightly elevated blood pressure ({value} mmHg)."),
        (lambda v: v < 90, "warning", "Low blood pressure ({value} mmHg). May cause dizziness."),
    ],
    "Diastolic Bp": [
        (lambda v: v > 120, "critical", "Hypertensive crisis - diastolic ({value} mmHg)."),
        (lambda v: v > 90, "critical", "High diastolic blood pressure ({value} mmHg)."),
        (lambda v: v > 80, "warning", "Elevated diastolic blood pressure ({value} mmHg)."),
        (lambda v: v < 60, "warning", "Low diastolic blood pressure ({value} mmHg)."),
    ],
    "Hemoglobin": [
        (lambda v: v < 7, "critical", "Severely low hemoglobin ({value} g/dL). Possible severe anemia. Transfusion may be needed."),
        (lambda v: v < 10, "warning", "Low hemoglobin ({value} g/dL). Moderate anemia detected."),
        (lambda v: v < 12, "warning", "Slightly low hemoglobin ({value} g/dL). Mild anemia."),
        (lambda v: v > 17.5, "warning", "Elevated hemoglobin ({value} g/dL). May indicate polycythemia."),
    ],
    "Total Cholesterol": [
        (lambda v: v > 240, "critical", "Very high cholesterol ({value} mg/dL). High cardiovascular risk."),
        (lambda v: v > 200, "warning", "Elevated cholesterol ({value} mg/dL). Borderline high."),
    ],
    "Ldl Cholesterol": [
        (lambda v: v > 190, "critical", "Very high LDL ({value} mg/dL). High risk for heart disease."),
        (lambda v: v > 130, "warning", "Elevated LDL ({value} mg/dL). Above optimal range."),
        (lambda v: v > 100, "warning", "Borderline high LDL ({value} mg/dL)."),
    ],
    "Hdl Cholesterol": [
        (lambda v: v < 35, "critical", "Very low HDL ({value} mg/dL). Significant cardiovascular risk."),
        (lambda v: v < 40, "warning", "Low HDL cholesterol ({value} mg/dL). Increased heart disease risk."),
    ],
    "Triglycerides": [
        (lambda v: v > 500, "critical", "Very high triglycerides ({value} mg/dL). Risk of pancreatitis."),
        (lambda v: v > 200, "warning", "High triglycerides ({value} mg/dL). Above normal range."),
        (lambda v: v > 150, "warning", "Borderline high triglycerides ({value} mg/dL)."),
    ],
    "Serum Creatinine": [
        (lambda v: v > 2.0, "critical", "High creatinine ({value} mg/dL). Possible kidney dysfunction."),
        (lambda v: v > 1.3, "warning", "Elevated creatinine ({value} mg/dL). Monitor kidney function."),
    ],
    "Tsh": [
        (lambda v: v > 10, "critical", "Very high TSH ({value} mIU/L). Severe hypothyroidism likely."),
        (lambda v: v > 4.0, "warning", "Elevated TSH ({value} mIU/L). Possible hypothyroidism."),
        (lambda v: v < 0.4, "warning", "Low TSH ({value} mIU/L). Possible hyperthyroidism."),
    ],
    "Sgot": [
        (lambda v: v > 80, "critical", "Very high SGOT/AST ({value} U/L). Possible liver damage."),
        (lambda v: v > 40, "warning", "Elevated SGOT/AST ({value} U/L). Monitor liver function."),
    ],
    "Sgpt": [
        (lambda v: v > 100, "critical", "Very high SGPT/ALT ({value} U/L). Liver damage suspected."),
        (lambda v: v > 56, "warning", "Elevated SGPT/ALT ({value} U/L). Monitor liver function."),
    ],
    "Total Bilirubin": [
        (lambda v: v > 3.0, "critical", "High bilirubin ({value} mg/dL). Jaundice likely."),
        (lambda v: v > 1.2, "warning", "Elevated bilirubin ({value} mg/dL). Monitor liver function."),
    ],
    "Wbc Count": [
        (lambda v: v > 11000, "warning", "Elevated WBC ({value} /cumm). Possible infection or inflammation."),
        (lambda v: v < 4000, "warning", "Low WBC ({value} /cumm). Weakened immune system."),
        (lambda v: v < 2000, "critical", "Critically low WBC ({value} /cumm). Severe immunodeficiency."),
    ],
    "Platelet Count": [
        (lambda v: v < 50000, "critical", "Critically low platelets ({value} /cumm). Risk of bleeding."),
        (lambda v: v < 150000, "warning", "Low platelet count ({value} /cumm). Thrombocytopenia."),
        (lambda v: v > 410000, "warning", "Elevated platelet count ({value} /cumm). Thrombocytosis."),
    ],
}


def detect_anomalies(lab_values: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Detect anomalies in lab values using predefined rules."""
    anomalies = []

    for lab in lab_values:
        name = lab.get("name", "")
        value = lab.get("value")
        unit = lab.get("unit", "")

        if value is None:
            continue

        rules = ANOMALY_RULES.get(name, [])
        detected = False

        for condition_fn, status, message_template in rules:
            try:
                if condition_fn(value):
                    anomalies.append({
                        "parameter": name,
                        "value": value,
                        "unit": unit,
                        "status": status,
                        "message": message_template.format(value=value),
                    })
                    detected = True
                    break  # Use the first matching (most severe) rule
            except Exception:
                continue

        # If no anomaly detected, mark as normal
        if not detected:
            anomalies.append({
                "parameter": name,
                "value": value,
                "unit": unit,
                "status": "normal",
                "message": f"{name} is within normal range ({value} {unit}).",
            })

    return anomalies


def get_overall_status(anomalies: List[Dict[str, Any]]) -> str:
    """Get the overall health status based on anomalies."""
    statuses = [a.get("status", "normal") for a in anomalies]

    if "critical" in statuses:
        return "critical"
    elif "warning" in statuses:
        return "warning"
    return "normal"
