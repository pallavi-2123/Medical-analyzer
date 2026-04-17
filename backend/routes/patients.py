"""Patient and doctor-specific routes."""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from middleware.auth import get_current_user, require_doctor
from database import get_db
from services.timeline_service import build_timeline
from services.pdf_generator import generate_patient_summary_pdf

router = APIRouter(prefix="/api", tags=["Patients"])


def _to_oid(id_str):
    try:
        from bson import ObjectId
        return ObjectId(id_str)
    except Exception:
        return id_str


@router.get("/timeline")
async def get_my_timeline(user: dict = Depends(get_current_user)):
    db = get_db()
    cursor = db.reports.find({"user_id": user["id"]}).sort("upload_date", -1)
    reports = []
    async for r in cursor:
        r["_id"] = str(r["_id"])
        reports.append(r)
    timeline = build_timeline(reports)
    timeline["patient_id"] = user["id"]
    timeline["patient_name"] = user["name"]
    return timeline


@router.get("/patients")
async def get_patients(user: dict = Depends(require_doctor)):
    db = get_db()
    cursor = db.users.find({"role": "patient"})
    patients = []
    async for p in cursor:
        pid = str(p["_id"])
        report_count = await db.reports.count_documents({"user_id": pid})
        latest = await db.reports.find_one({"user_id": pid}, sort=[("upload_date", -1)])
        patients.append({
            "id": pid,
            "name": p["name"],
            "email": p["email"],
            "age": p.get("age"),
            "gender": p.get("gender"),
            "total_reports": report_count,
            "latest_status": latest.get("overall_status", "normal") if latest else "normal",
            "latest_report_date": latest.get("upload_date", "") if latest else None,
        })
    return {"patients": patients}


@router.get("/patient/{patient_id}")
async def get_patient_detail(patient_id: str, user: dict = Depends(require_doctor)):
    db = get_db()
    patient = await db.users.find_one({"_id": _to_oid(patient_id), "role": "patient"})
    if not patient:
        patient = await db.users.find_one({"_id": patient_id, "role": "patient"})
    if not patient:
        raise HTTPException(404, "Patient not found")

    cursor = db.reports.find({"user_id": patient_id}).sort("upload_date", -1)
    reports = []
    async for r in cursor:
        r["_id"] = str(r["_id"])
        reports.append(r)

    timeline = build_timeline(reports)

    return {
        "patient": {
            "id": patient_id,
            "name": patient["name"],
            "email": patient["email"],
            "age": patient.get("age"),
            "gender": patient.get("gender"),
        },
        "reports": [{
            "id": r.get("_id", ""),
            "file_name": r.get("file_name", ""),
            "upload_date": r.get("upload_date", ""),
            "overall_status": r.get("overall_status", "normal"),
            "summary": r.get("structured_data", {}).get("summary", ""),
        } for r in reports],
        "timeline": timeline,
    }


@router.get("/patient/{patient_id}/summary-pdf")
async def download_patient_summary(patient_id: str, user: dict = Depends(require_doctor)):
    db = get_db()
    patient = await db.users.find_one({"_id": _to_oid(patient_id)})
    if not patient:
        patient = await db.users.find_one({"_id": patient_id})
    if not patient:
        raise HTTPException(404, "Patient not found")

    cursor = db.reports.find({"user_id": patient_id}).sort("upload_date", -1)
    reports = []
    async for r in cursor:
        r["_id"] = str(r["_id"])
        reports.append(r)

    timeline = build_timeline(reports)
    pdf_buffer = generate_patient_summary_pdf(patient, reports, timeline)

    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=patient_{patient_id}_summary.pdf"}
    )
