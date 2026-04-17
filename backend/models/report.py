"""Report and Analysis models."""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class LabValue(BaseModel):
    """Individual lab test value."""
    name: str
    value: float
    unit: str
    status: str = "normal"  # normal, warning, critical
    reference_range: Optional[str] = None


class DrugInteraction(BaseModel):
    """Drug interaction alert."""
    drug_a: str
    drug_b: str
    severity: str  # low, moderate, high, critical
    description: str


class Anomaly(BaseModel):
    """Detected anomaly in lab values."""
    parameter: str
    value: float
    unit: str
    status: str  # normal, warning, critical
    message: str


class ExtractedData(BaseModel):
    """Structured data extracted from medical report."""
    diseases: List[str] = []
    medicines: List[str] = []
    lab_values: List[Dict[str, Any]] = []
    report_date: Optional[str] = None
    doctor_name: Optional[str] = None
    patient_name: Optional[str] = None
    summary: Optional[str] = None


class ReportResponse(BaseModel):
    """Report response model."""
    id: str
    user_id: str
    file_path: str
    file_name: str
    extracted_text: str
    structured_data: Dict[str, Any]
    anomalies: List[Dict[str, Any]] = []
    drug_interactions: List[Dict[str, Any]] = []
    upload_date: str
    report_date: Optional[str] = None


class TimelineEntry(BaseModel):
    """Single entry in health timeline."""
    date: str
    report_id: str
    summary: str
    anomalies: List[Dict[str, Any]] = []
    lab_values: List[Dict[str, Any]] = []
    status: str = "normal"  # normal, warning, critical


class HealthTimeline(BaseModel):
    """Complete patient health timeline."""
    patient_id: str
    patient_name: str
    entries: List[TimelineEntry] = []
    trends: Dict[str, List[Dict[str, Any]]] = {}


class PatientSummary(BaseModel):
    """Patient summary for doctor view."""
    id: str
    name: str
    email: str
    age: Optional[int] = None
    gender: Optional[str] = None
    total_reports: int = 0
    latest_status: str = "normal"
    latest_report_date: Optional[str] = None
