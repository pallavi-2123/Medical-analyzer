"""Report upload and retrieval routes."""
import os
import uuid
from datetime import datetime
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from fastapi.responses import JSONResponse
from middleware.auth import get_current_user
from database import get_db
from config import UPLOAD_DIR, ALLOWED_EXTENSIONS, MAX_FILE_SIZE
from services.ocr_service import extract_text
from services.nlp_service import process_text
from services.anomaly_service import detect_anomalies, get_overall_status
from services.drug_interaction_service import detect_drug_interactions

router = APIRouter(prefix="/api/reports", tags=["Reports"])


def _to_oid(id_str):
    try:
        from bson import ObjectId
        return ObjectId(id_str)
    except Exception:
        return id_str


@router.post("/upload")
async def upload_report(file: UploadFile = File(...), user: dict = Depends(get_current_user)):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"File type {ext} not supported. Use PDF, JPG, or PNG.")

    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(400, "File too large. Maximum 10MB.")

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    unique_name = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_name)
    with open(file_path, "wb") as f:
        f.write(content)

    extracted_text = extract_text(file_path)
    if not extracted_text:
        extracted_text = "Unable to extract text from this document."

    structured_data = process_text(extracted_text)
    anomalies = detect_anomalies(structured_data.get("lab_values", []))
    drug_interactions = detect_drug_interactions(structured_data.get("medicines", []))
    overall_status = get_overall_status(anomalies)

    db = get_db()
    report_doc = {
        "user_id": user["id"],
        "file_path": file_path,
        "file_name": file.filename,
        "extracted_text": extracted_text,
        "structured_data": structured_data,
        "anomalies": anomalies,
        "drug_interactions": drug_interactions,
        "overall_status": overall_status,
        "upload_date": datetime.utcnow().isoformat(),
        "report_date": structured_data.get("report_date"),
    }
    result = await db.reports.insert_one(report_doc)
    report_doc["id"] = str(result.inserted_id)
    report_doc.pop("_id", None)

    return JSONResponse(status_code=201, content={
        "message": "Report uploaded and analyzed successfully",
        "report": report_doc,
    })


@router.get("/my-reports")
async def get_my_reports(user: dict = Depends(get_current_user)):
    db = get_db()
    cursor = db.reports.find({"user_id": user["id"]}).sort("upload_date", -1)
    reports = []
    async for report in cursor:
        report["id"] = str(report["_id"])
        report.pop("_id", None)
        reports.append(report)
    return {"reports": reports, "total": len(reports)}


@router.get("/{report_id}")
async def get_report(report_id: str, user: dict = Depends(get_current_user)):
    db = get_db()
    report = await db.reports.find_one({"_id": _to_oid(report_id)})
    if not report:
        report = await db.reports.find_one({"_id": report_id})
    if not report:
        raise HTTPException(404, "Report not found")
    if user["role"] == "patient" and report["user_id"] != user["id"]:
        raise HTTPException(403, "Access denied")
    report["id"] = str(report["_id"])
    report.pop("_id", None)
    return report


@router.delete("/{report_id}")
async def delete_report(report_id: str, user: dict = Depends(get_current_user)):
    db = get_db()
    report = await db.reports.find_one({"_id": _to_oid(report_id)})
    if not report:
        report = await db.reports.find_one({"_id": report_id})
    if not report:
        raise HTTPException(404, "Report not found")
    if report["user_id"] != user["id"]:
        raise HTTPException(403, "Access denied")
    if os.path.exists(report.get("file_path", "")):
        os.remove(report["file_path"])
    await db.reports.delete_one({"_id": report.get("_id", _to_oid(report_id))})
    return {"message": "Report deleted"}
