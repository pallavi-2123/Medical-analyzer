"""Timeline service for building chronological health timelines."""
from typing import Dict, List, Any
from datetime import datetime


def build_timeline(reports: List[Dict[str, Any]]) -> Dict[str, Any]:
    entries = []
    for report in reports:
        structured = report.get("structured_data", {})
        anomalies = report.get("anomalies", [])
        report_date = structured.get("report_date") or report.get("upload_date", "")
        if isinstance(report_date, datetime):
            report_date = report_date.strftime("%Y-%m-%d")
        elif isinstance(report_date, str) and "T" in report_date:
            report_date = report_date.split("T")[0]

        statuses = [a.get("status", "normal") for a in anomalies]
        status = "critical" if "critical" in statuses else ("warning" if "warning" in statuses else "normal")

        entries.append({
            "date": report_date,
            "report_id": str(report.get("_id", "")),
            "summary": structured.get("summary", "Medical report"),
            "diseases": structured.get("diseases", []),
            "medicines": structured.get("medicines", []),
            "lab_values": structured.get("lab_values", []),
            "anomalies": anomalies,
            "status": status,
        })

    entries.sort(key=lambda e: e.get("date", ""), reverse=True)
    trends = _build_trends(entries)
    return {"entries": entries, "trends": trends}


def _build_trends(entries: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    tracked = [
        "Fasting Blood Sugar", "Post Prandial Sugar", "Hba1C",
        "Systolic Bp", "Diastolic Bp", "Hemoglobin",
        "Total Cholesterol", "Serum Creatinine", "Tsh",
    ]
    trends = {}
    sorted_entries = sorted(entries, key=lambda e: e.get("date", ""))
    for param in tracked:
        param_data = []
        for entry in sorted_entries:
            for lab in entry.get("lab_values", []):
                if lab.get("name") == param:
                    param_data.append({"date": entry.get("date", ""), "value": lab.get("value"), "unit": lab.get("unit", "")})
                    break
        if param_data:
            trends[param] = param_data
    return trends
