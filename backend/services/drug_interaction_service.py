"""Drug interaction detection service."""

from typing import Dict, List, Any


# ─── Drug Interaction Database ───
# Each entry: (drug_a, drug_b) → { severity, description }
DRUG_INTERACTIONS = [
    {
        "drugs": ["warfarin", "aspirin"],
        "severity": "critical",
        "description": "Warfarin + Aspirin: Significantly increased risk of bleeding. Both are blood thinners and their combination can cause serious hemorrhage.",
    },
    {
        "drugs": ["warfarin", "ibuprofen"],
        "severity": "critical",
        "description": "Warfarin + Ibuprofen: NSAIDs increase the anticoagulant effect of warfarin and increase bleeding risk.",
    },
    {
        "drugs": ["warfarin", "clopidogrel"],
        "severity": "high",
        "description": "Warfarin + Clopidogrel: Dual antiplatelet/anticoagulant therapy increases bleeding risk significantly.",
    },
    {
        "drugs": ["metformin", "furosemide"],
        "severity": "moderate",
        "description": "Metformin + Furosemide: Loop diuretics may increase blood sugar, counteracting metformin's effect.",
    },
    {
        "drugs": ["metformin", "prednisone"],
        "severity": "high",
        "description": "Metformin + Prednisone: Corticosteroids can significantly raise blood sugar levels, reducing metformin effectiveness.",
    },
    {
        "drugs": ["metformin", "prednisolone"],
        "severity": "high",
        "description": "Metformin + Prednisolone: Corticosteroids raise blood sugar, counteracting diabetes medication.",
    },
    {
        "drugs": ["metformin", "dexamethasone"],
        "severity": "high",
        "description": "Metformin + Dexamethasone: Strong corticosteroid significantly increases blood sugar levels.",
    },
    {
        "drugs": ["amlodipine", "simvastatin"],
        "severity": "moderate",
        "description": "Amlodipine + Simvastatin: Amlodipine can increase simvastatin levels, raising risk of muscle damage (rhabdomyolysis).",
    },
    {
        "drugs": ["enalapril", "spironolactone"],
        "severity": "high",
        "description": "ACE inhibitor + Spironolactone: Risk of dangerous hyperkalemia (high potassium levels).",
    },
    {
        "drugs": ["ramipril", "spironolactone"],
        "severity": "high",
        "description": "ACE inhibitor + Spironolactone: Risk of dangerous hyperkalemia.",
    },
    {
        "drugs": ["losartan", "spironolactone"],
        "severity": "high",
        "description": "ARB + Spironolactone: Risk of dangerous hyperkalemia.",
    },
    {
        "drugs": ["metoprolol", "amlodipine"],
        "severity": "moderate",
        "description": "Metoprolol + Amlodipine: Both lower blood pressure; combination may cause excessive hypotension or bradycardia.",
    },
    {
        "drugs": ["omeprazole", "clopidogrel"],
        "severity": "high",
        "description": "Omeprazole + Clopidogrel: PPIs reduce the antiplatelet effect of clopidogrel, increasing clot risk.",
    },
    {
        "drugs": ["pantoprazole", "clopidogrel"],
        "severity": "moderate",
        "description": "Pantoprazole + Clopidogrel: May reduce clopidogrel's effectiveness, though less than omeprazole.",
    },
    {
        "drugs": ["aspirin", "ibuprofen"],
        "severity": "moderate",
        "description": "Aspirin + Ibuprofen: Ibuprofen can reduce the cardioprotective effect of aspirin.",
    },
    {
        "drugs": ["ciprofloxacin", "warfarin"],
        "severity": "high",
        "description": "Ciprofloxacin + Warfarin: Fluoroquinolones can increase warfarin levels, raising bleeding risk.",
    },
    {
        "drugs": ["sertraline", "warfarin"],
        "severity": "moderate",
        "description": "Sertraline + Warfarin: SSRIs increase bleeding risk when combined with anticoagulants.",
    },
    {
        "drugs": ["fluoxetine", "warfarin"],
        "severity": "moderate",
        "description": "Fluoxetine + Warfarin: SSRIs can increase warfarin's anticoagulant effect.",
    },
    {
        "drugs": ["levothyroxine", "calcium"],
        "severity": "moderate",
        "description": "Levothyroxine + Calcium: Calcium supplements reduce levothyroxine absorption. Take 4 hours apart.",
    },
    {
        "drugs": ["levothyroxine", "iron"],
        "severity": "moderate",
        "description": "Levothyroxine + Iron: Iron supplements reduce thyroid medication absorption. Take 4 hours apart.",
    },
    {
        "drugs": ["atenolol", "insulin"],
        "severity": "moderate",
        "description": "Atenolol + Insulin: Beta-blockers can mask hypoglycemia symptoms and prolong low blood sugar episodes.",
    },
    {
        "drugs": ["metoprolol", "insulin"],
        "severity": "moderate",
        "description": "Metoprolol + Insulin: Beta-blockers can mask hypoglycemia symptoms.",
    },
    {
        "drugs": ["gabapentin", "pregabalin"],
        "severity": "high",
        "description": "Gabapentin + Pregabalin: Both are gabapentinoids; combination increases CNS depression and sedation risk.",
    },
]


def detect_drug_interactions(medicines: List[str]) -> List[Dict[str, Any]]:
    """Detect potential drug interactions from a list of medicines."""
    if not medicines or len(medicines) < 2:
        return []

    # Normalize medicine names (lowercase, strip dosage info)
    normalized = []
    for med in medicines:
        # Remove dosage numbers and units
        import re
        name = re.sub(r'\d+\s*(?:mg|mcg|ml|iu|units?|gm|g)\b', '', med, flags=re.IGNORECASE).strip().lower()
        # Remove trailing whitespace and common suffixes
        name = name.strip(" -,.")
        normalized.append(name)

    interactions = []

    for interaction in DRUG_INTERACTIONS:
        drug_a, drug_b = interaction["drugs"]

        # Check if both drugs are present in the medicines list
        found_a = any(drug_a in norm for norm in normalized)
        found_b = any(drug_b in norm for norm in normalized)

        if found_a and found_b:
            interactions.append({
                "drug_a": drug_a.title(),
                "drug_b": drug_b.title(),
                "severity": interaction["severity"],
                "description": interaction["description"],
            })

    return interactions
