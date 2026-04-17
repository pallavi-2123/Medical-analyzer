"""NLP service for extracting structured medical data from raw text."""

import re
from typing import Dict, List, Any, Optional
from datetime import datetime


# ─── Known Medical Entities ───

COMMON_DISEASES = [
    "diabetes", "diabetes mellitus", "type 2 diabetes", "type 1 diabetes",
    "hypertension", "high blood pressure", "hypotension",
    "anemia", "iron deficiency anemia",
    "hypothyroidism", "hyperthyroidism",
    "hyperlipidemia", "dyslipidemia",
    "fatty liver", "hepatitis",
    "chronic kidney disease", "renal failure",
    "coronary artery disease", "heart failure",
    "asthma", "copd", "pneumonia",
    "arthritis", "osteoporosis",
    "depression", "anxiety",
    "cancer", "tumor", "malignant", "benign",
    "obesity", "metabolic syndrome",
    "stroke", "cerebrovascular",
    "urinary tract infection", "uti",
]

COMMON_MEDICINES = [
    "metformin", "glimepiride", "insulin", "insulin glargine",
    "amlodipine", "telmisartan", "enalapril", "losartan", "ramipril",
    "atorvastatin", "rosuvastatin", "simvastatin",
    "aspirin", "clopidogrel", "warfarin", "heparin",
    "omeprazole", "pantoprazole", "ranitidine",
    "levothyroxine", "carbimazole",
    "metoprolol", "atenolol", "propranolol",
    "amoxicillin", "azithromycin", "ciprofloxacin", "ceftriaxone",
    "paracetamol", "ibuprofen", "diclofenac",
    "prednisone", "prednisolone", "dexamethasone",
    "furosemide", "hydrochlorothiazide", "spironolactone",
    "gabapentin", "pregabalin",
    "sertraline", "fluoxetine", "escitalopram",
    "ursodeoxycholic acid",
    "vitamin d", "calcium", "iron", "folic acid", "b12",
]

# Lab value extraction patterns:  name → (regex_pattern, unit, reference_range)
LAB_PATTERNS = {
    "hemoglobin": {
        "patterns": [
            r"(?:hemoglobin|hb|hgb)\s*[:\-]?\s*([\d.]+)\s*(?:g/dl|gm/dl|g%)",
        ],
        "unit": "g/dL",
        "ref_range": "12.0-17.5",
    },
    "fasting_blood_sugar": {
        "patterns": [
            r"(?:fasting\s+(?:blood\s+)?sugar|fbs|fasting\s+glucose)\s*[:\-]?\s*([\d.]+)\s*(?:mg/dl|mg%)",
        ],
        "unit": "mg/dL",
        "ref_range": "70-110",
    },
    "post_prandial_sugar": {
        "patterns": [
            r"(?:post\s+prandial\s+(?:blood\s+)?sugar|ppbs|pp\s+sugar|pp\s+glucose)\s*[:\-]?\s*([\d.]+)\s*(?:mg/dl|mg%)",
        ],
        "unit": "mg/dL",
        "ref_range": "70-140",
    },
    "hba1c": {
        "patterns": [
            r"(?:hba1c|hb\s*a1c|glycated\s+hemoglobin|a1c)\s*[:\-]?\s*([\d.]+)\s*%",
        ],
        "unit": "%",
        "ref_range": "4.0-5.6",
    },
    "total_cholesterol": {
        "patterns": [
            r"(?:total\s+cholesterol)\s*[:\-]?\s*([\d.]+)\s*(?:mg/dl|mg%)",
        ],
        "unit": "mg/dL",
        "ref_range": "<200",
    },
    "hdl_cholesterol": {
        "patterns": [
            r"(?:hdl\s+cholesterol|hdl)\s*[:\-]?\s*([\d.]+)\s*(?:mg/dl|mg%)",
        ],
        "unit": "mg/dL",
        "ref_range": ">40",
    },
    "ldl_cholesterol": {
        "patterns": [
            r"(?:ldl\s+cholesterol|ldl)\s*[:\-]?\s*([\d.]+)\s*(?:mg/dl|mg%)",
        ],
        "unit": "mg/dL",
        "ref_range": "<100",
    },
    "triglycerides": {
        "patterns": [
            r"(?:triglycerides?|tg)\s*[:\-]?\s*([\d.]+)\s*(?:mg/dl|mg%)",
        ],
        "unit": "mg/dL",
        "ref_range": "<150",
    },
    "blood_urea": {
        "patterns": [
            r"(?:blood\s+urea|bun|urea)\s*[:\-]?\s*([\d.]+)\s*(?:mg/dl|mg%)",
        ],
        "unit": "mg/dL",
        "ref_range": "15-40",
    },
    "serum_creatinine": {
        "patterns": [
            r"(?:serum\s+creatinine|creatinine|s\.?\s*creatinine)\s*[:\-]?\s*([\d.]+)\s*(?:mg/dl|mg%)",
        ],
        "unit": "mg/dL",
        "ref_range": "0.7-1.3",
    },
    "tsh": {
        "patterns": [
            r"(?:tsh|thyroid\s+stimulating\s+hormone)\s*[:\-]?\s*([\d.]+)\s*(?:miu/l|uiu/ml|miu/ml)",
        ],
        "unit": "mIU/L",
        "ref_range": "0.4-4.0",
    },
    "sgot": {
        "patterns": [
            r"(?:sgot|ast|aspartate\s+aminotransferase)\s*(?:\(ast\))?\s*[:\-]?\s*([\d.]+)\s*(?:u/l|iu/l)",
        ],
        "unit": "U/L",
        "ref_range": "5-40",
    },
    "sgpt": {
        "patterns": [
            r"(?:sgpt|alt|alanine\s+aminotransferase)\s*(?:\(alt\))?\s*[:\-]?\s*([\d.]+)\s*(?:u/l|iu/l)",
        ],
        "unit": "U/L",
        "ref_range": "7-56",
    },
    "wbc_count": {
        "patterns": [
            r"(?:wbc\s+count|wbc|white\s+blood\s+cell)\s*[:\-]?\s*([\d.]+)\s*(?:/cumm|cells/ul|/ul)",
        ],
        "unit": "/cumm",
        "ref_range": "4000-11000",
    },
    "platelet_count": {
        "patterns": [
            r"(?:platelet\s+count|platelets?)\s*[:\-]?\s*([\d.]+)\s*(?:/cumm|/ul|lakh)",
        ],
        "unit": "/cumm",
        "ref_range": "150000-410000",
    },
    "systolic_bp": {
        "patterns": [
            r"(?:blood\s+pressure|bp)\s*[:\-]?\s*([\d]+)\s*/\s*[\d]+\s*(?:mmhg|mm\s*hg)?",
        ],
        "unit": "mmHg",
        "ref_range": "<120",
    },
    "diastolic_bp": {
        "patterns": [
            r"(?:blood\s+pressure|bp)\s*[:\-]?\s*[\d]+\s*/\s*([\d]+)\s*(?:mmhg|mm\s*hg)?",
        ],
        "unit": "mmHg",
        "ref_range": "<80",
    },
    "total_bilirubin": {
        "patterns": [
            r"(?:total\s+bilirubin)\s*[:\-]?\s*([\d.]+)\s*(?:mg/dl|mg%)",
        ],
        "unit": "mg/dL",
        "ref_range": "0.1-1.2",
    },
}


def extract_diseases(text: str) -> List[str]:
    """Extract disease names from text."""
    text_lower = text.lower()
    found = []
    for disease in COMMON_DISEASES:
        if disease in text_lower:
            # Capitalize for display
            found.append(disease.title())
    return list(set(found))


def extract_medicines(text: str) -> List[str]:
    """Extract medicine names from text."""
    text_lower = text.lower()
    found = []
    for medicine in COMMON_MEDICINES:
        if medicine in text_lower:
            found.append(medicine.title())

    # Also try to find medicine lines with dosage
    med_pattern = r"[-•]\s*([A-Za-z\s]+\d+\s*(?:mg|mcg|ml|iu|units?))"
    matches = re.findall(med_pattern, text, re.IGNORECASE)
    for match in matches:
        name = match.strip()
        if name and len(name) > 3:
            found.append(name.title())

    return list(set(found))


def extract_lab_values(text: str) -> List[Dict[str, Any]]:
    """Extract lab test values from text using regex patterns."""
    text_lower = text.lower()
    results = []

    for lab_name, info in LAB_PATTERNS.items():
        for pattern in info["patterns"]:
            match = re.search(pattern, text_lower)
            if match:
                try:
                    value = float(match.group(1))
                    results.append({
                        "name": lab_name.replace("_", " ").title(),
                        "value": value,
                        "unit": info["unit"],
                        "reference_range": info["ref_range"],
                    })
                except (ValueError, IndexError):
                    continue
                break  # Found a match for this lab value, move to next

    return results


def extract_report_date(text: str) -> Optional[str]:
    """Try to extract the report date from text."""
    date_patterns = [
        r"(?:date|report\s+date|dated?)\s*[:\-]?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
        r"(\d{1,2}[-/]\d{1,2}[-/]\d{4})",
        r"(\d{4}[-/]\d{1,2}[-/]\d{1,2})",
    ]

    for pattern in date_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            date_str = match.group(1)
            # Try to parse and normalize
            for fmt in ["%d-%m-%Y", "%d/%m/%Y", "%Y-%m-%d", "%Y/%m/%d", "%m-%d-%Y", "%m/%d/%Y",
                        "%d-%m-%y", "%d/%m/%y"]:
                try:
                    dt = datetime.strptime(date_str, fmt)
                    return dt.strftime("%Y-%m-%d")
                except ValueError:
                    continue
            return date_str
    return None


def extract_doctor_name(text: str) -> Optional[str]:
    """Extract doctor's name from text."""
    patterns = [
        r"(?:doctor|dr\.?|physician)\s*[:\-]?\s*(?:dr\.?\s*)?([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return None


def extract_patient_name(text: str) -> Optional[str]:
    """Extract patient name from text."""
    patterns = [
        r"(?:patient\s+name|patient|name)\s*[:\-]?\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            name = match.group(1).strip()
            # Filter out common false positives
            if name.lower() not in ["report", "date", "test", "lab", "doctor"]:
                return name
    return None


def process_text(text: str) -> Dict[str, Any]:
    """Main NLP processing function. Extract all medical entities from text."""
    diseases = extract_diseases(text)
    medicines = extract_medicines(text)
    lab_values = extract_lab_values(text)
    report_date = extract_report_date(text)
    doctor_name = extract_doctor_name(text)
    patient_name = extract_patient_name(text)

    # Generate summary
    summary_parts = []
    if diseases:
        summary_parts.append(f"Conditions: {', '.join(diseases)}")
    if lab_values:
        summary_parts.append(f"{len(lab_values)} lab values extracted")
    if medicines:
        summary_parts.append(f"Medications: {', '.join(medicines[:3])}")

    summary = ". ".join(summary_parts) if summary_parts else "Medical report processed"

    return {
        "diseases": diseases,
        "medicines": medicines,
        "lab_values": lab_values,
        "report_date": report_date,
        "doctor_name": doctor_name,
        "patient_name": patient_name,
        "summary": summary,
    }
