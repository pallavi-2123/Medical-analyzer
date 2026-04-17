"""Seed script to populate MongoDB with sample data for demo/hackathon."""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from database import connect_db, close_db
from middleware.auth import hash_password
from services.nlp_service import process_text
from services.anomaly_service import detect_anomalies, get_overall_status
from services.drug_interaction_service import detect_drug_interactions
from services.ocr_service import _get_sample_medical_text
from datetime import datetime, timedelta
import random


async def seed():
    db = await connect_db()

    # Clear existing data
    await db.users.delete_many({})
    await db.reports.delete_many({})
    print("[RESET] Cleared existing data")

    # Create sample users
    users = [
        {"name": "Rahul Sharma", "email": "patient@demo.com", "password": hash_password("demo123"), "role": "patient", "age": 45, "gender": "male"},
        {"name": "Priya Patel", "email": "patient2@demo.com", "password": hash_password("demo123"), "role": "patient", "age": 32, "gender": "female"},
        {"name": "Amit Singh", "email": "patient3@demo.com", "password": hash_password("demo123"), "role": "patient", "age": 58, "gender": "male"},
        {"name": "Dr. Aisha Khan", "email": "doctor@demo.com", "password": hash_password("demo123"), "role": "doctor", "age": 38, "gender": "female"},
    ]

    inserted_users = []
    for u in users:
        result = await db.users.insert_one(u)
        u["_id"] = result.inserted_id
        inserted_users.append(u)
        print(f"[USER] Created user: {u['name']} ({u['email']}) - password: demo123")

    # Create sample reports for each patient
    patients = [u for u in inserted_users if u["role"] == "patient"]

    for patient in patients:
        num_reports = random.randint(2, 4)
        for j in range(num_reports):
            days_ago = (num_reports - j) * 30 + random.randint(-5, 5)
            report_date = datetime.utcnow() - timedelta(days=days_ago)

            # Generate sample text
            sample_text = _get_sample_medical_text("sample.pdf")

            # Process with NLP
            structured_data = process_text(sample_text)
            structured_data["report_date"] = report_date.strftime("%Y-%m-%d")

            # Detect anomalies
            anomalies = detect_anomalies(structured_data.get("lab_values", []))
            drug_interactions = detect_drug_interactions(structured_data.get("medicines", []))
            overall_status = get_overall_status(anomalies)

            report_doc = {
                "user_id": str(patient["_id"]),
                "file_path": f"uploads/sample_report_{j+1}.pdf",
                "file_name": f"Medical_Report_{report_date.strftime('%b_%Y')}.pdf",
                "extracted_text": sample_text,
                "structured_data": structured_data,
                "anomalies": anomalies,
                "drug_interactions": drug_interactions,
                "overall_status": overall_status,
                "upload_date": report_date.isoformat(),
                "report_date": report_date.strftime("%Y-%m-%d"),
            }
            await db.reports.insert_one(report_doc)
            print(f"  [REPORT] {patient['name']}: {report_date.strftime('%b %Y')} - Status: {overall_status}")

    print("\n[OK] Seed complete!")
    print("\nLogin Credentials:")
    print("  Patient: patient@demo.com / demo123")
    print("  Patient: patient2@demo.com / demo123")
    print("  Patient: patient3@demo.com / demo123")
    print("  Doctor:  doctor@demo.com / demo123")

    await close_db()


if __name__ == "__main__":
    asyncio.run(seed())
