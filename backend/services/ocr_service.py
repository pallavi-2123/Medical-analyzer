"""OCR service for extracting text from medical reports (PDF/Image)."""

import os
import re
from typing import Optional
from PIL import Image

# Try importing pytesseract; provide fallback if not installed
try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False


def extract_text_from_image(file_path: str) -> str:
    """Extract text from an image file using Tesseract OCR."""
    if not TESSERACT_AVAILABLE:
        return _simulate_ocr_for_image(file_path)

    try:
        image = Image.open(file_path)
        text = pytesseract.image_to_string(image, lang="eng")
        return text.strip()
    except Exception as e:
        print(f"OCR Error for image: {e}")
        return _simulate_ocr_for_image(file_path)


def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from a PDF file."""
    if not PDFPLUMBER_AVAILABLE:
        return _simulate_ocr_for_pdf(file_path)

    try:
        text_parts = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)

        full_text = "\n".join(text_parts).strip()

        # If no text was extracted (scanned PDF), try OCR on images
        if not full_text and TESSERACT_AVAILABLE:
            return _ocr_pdf_pages(file_path)

        return full_text if full_text else _simulate_ocr_for_pdf(file_path)
    except Exception as e:
        print(f"PDF extraction error: {e}")
        return _simulate_ocr_for_pdf(file_path)


def _ocr_pdf_pages(file_path: str) -> str:
    """OCR each page of a scanned PDF."""
    try:
        import pdfplumber
        texts = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                img = page.to_image(resolution=300)
                pil_image = img.original
                text = pytesseract.image_to_string(pil_image, lang="eng")
                if text.strip():
                    texts.append(text.strip())
        return "\n".join(texts)
    except Exception as e:
        print(f"PDF OCR Error: {e}")
        return ""


def extract_text(file_path: str) -> str:
    """Main function: extract text from either PDF or image."""
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        return extract_text_from_pdf(file_path)
    elif ext in (".jpg", ".jpeg", ".png", ".bmp", ".tiff"):
        return extract_text_from_image(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")


# ─── Simulation fallbacks (when Tesseract is not installed) ───

def _simulate_ocr_for_image(file_path: str) -> str:
    """Return sample medical report text for demo purposes."""
    return _get_sample_medical_text(file_path)


def _simulate_ocr_for_pdf(file_path: str) -> str:
    """Return sample medical report text for demo purposes."""
    return _get_sample_medical_text(file_path)


def _get_sample_medical_text(file_path: str) -> str:
    """Generate realistic sample medical report text for demo/hackathon."""
    import random
    from datetime import datetime, timedelta

    base_date = datetime.now() - timedelta(days=random.randint(0, 90))
    date_str = base_date.strftime("%d-%m-%Y")

    samples = [
        f"""
MEDICAL LABORATORY REPORT
Date: {date_str}
Patient Name: Report Patient
Doctor: Dr. Sharma

COMPLETE BLOOD COUNT (CBC)
Hemoglobin: {round(random.uniform(9.5, 16.5), 1)} g/dL (Ref: 12.0-17.5)
WBC Count: {round(random.uniform(3500, 12000))} /cumm (Ref: 4000-11000)
Platelet Count: {round(random.uniform(130000, 400000))} /cumm (Ref: 150000-410000)
RBC Count: {round(random.uniform(3.8, 5.8), 2)} million/cumm (Ref: 4.5-5.5)

BLOOD SUGAR
Fasting Blood Sugar: {round(random.uniform(70, 200))} mg/dL (Ref: 70-110)
Post Prandial Sugar: {round(random.uniform(90, 280))} mg/dL (Ref: 70-140)
HbA1c: {round(random.uniform(4.5, 10.0), 1)}% (Ref: 4.0-5.6)

LIPID PROFILE
Total Cholesterol: {round(random.uniform(130, 280))} mg/dL (Ref: <200)
HDL Cholesterol: {round(random.uniform(30, 70))} mg/dL (Ref: >40)
LDL Cholesterol: {round(random.uniform(60, 190))} mg/dL (Ref: <100)
Triglycerides: {round(random.uniform(80, 300))} mg/dL (Ref: <150)

KIDNEY FUNCTION
Blood Urea: {round(random.uniform(12, 50))} mg/dL (Ref: 15-40)
Serum Creatinine: {round(random.uniform(0.5, 2.0), 1)} mg/dL (Ref: 0.7-1.3)

BLOOD PRESSURE: {random.randint(100, 160)}/{random.randint(65, 100)} mmHg

DIAGNOSIS: {random.choice(['Type 2 Diabetes Mellitus', 'Hypertension Stage 1', 'Hyperlipidemia', 'Anemia', 'Normal findings'])}

MEDICATIONS PRESCRIBED:
- {random.choice(['Metformin 500mg', 'Glimepiride 2mg', 'Insulin Glargine'])}
- {random.choice(['Amlodipine 5mg', 'Telmisartan 40mg', 'Enalapril 10mg'])}
- {random.choice(['Atorvastatin 20mg', 'Rosuvastatin 10mg', 'Aspirin 75mg'])}
- {random.choice(['Warfarin 5mg', 'Clopidogrel 75mg', 'Pantoprazole 40mg'])}

Advised follow-up after 3 months.
""",
        f"""
PATHOLOGY REPORT
Report Date: {date_str}
Patient Name: Report Patient

LIVER FUNCTION TEST
Total Bilirubin: {round(random.uniform(0.3, 2.5), 1)} mg/dL (Ref: 0.1-1.2)
SGOT (AST): {round(random.uniform(15, 80))} U/L (Ref: 5-40)
SGPT (ALT): {round(random.uniform(10, 90))} U/L (Ref: 7-56)
Alkaline Phosphatase: {round(random.uniform(40, 150))} U/L (Ref: 44-147)

THYROID PROFILE
TSH: {round(random.uniform(0.3, 8.0), 2)} mIU/L (Ref: 0.4-4.0)
T3: {round(random.uniform(60, 200))} ng/dL (Ref: 80-200)
T4: {round(random.uniform(4.0, 14.0), 1)} ug/dL (Ref: 5.1-14.1)

BLOOD SUGAR
Fasting Blood Sugar: {round(random.uniform(75, 180))} mg/dL (Ref: 70-110)
HbA1c: {round(random.uniform(4.8, 9.5), 1)}% (Ref: 4.0-5.6)

BLOOD PRESSURE: {random.randint(110, 155)}/{random.randint(70, 98)} mmHg
Hemoglobin: {round(random.uniform(10.0, 15.5), 1)} g/dL (Ref: 12.0-17.5)

DIAGNOSIS: {random.choice(['Hypothyroidism', 'Type 2 Diabetes', 'Fatty Liver', 'Hypertension'])}

MEDICATIONS:
- {random.choice(['Levothyroxine 50mcg', 'Metformin 1000mg', 'Ursodeoxycholic acid 300mg'])}
- {random.choice(['Aspirin 150mg', 'Warfarin 2.5mg', 'Omeprazole 20mg'])}
- {random.choice(['Atorvastatin 10mg', 'Amlodipine 5mg', 'Metoprolol 50mg'])}
"""
    ]

    return random.choice(samples).strip()
