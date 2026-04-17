"""Test script to upload sample report via API."""
import urllib.request
import json

# Login as John Smith
login_data = json.dumps({"email": "john@test.com", "password": "test123"}).encode()
req = urllib.request.Request(
    "http://localhost:8000/api/auth/login",
    data=login_data,
    headers={"Content-Type": "application/json"}
)
resp = urllib.request.urlopen(req)
token = json.loads(resp.read().decode())["access_token"]
print(f"Logged in successfully")

# Upload the PDF report
boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
file_path = r"c:\Users\Hp\OneDrive\Documents\Desktop\Medical analyzer\sample_report.pdf"
with open(file_path, "rb") as f:
    file_data = f.read()

body = b""
body += ("--" + boundary + "\r\n").encode()
body += b'Content-Disposition: form-data; name="file"; filename="blood_report_march2024.pdf"\r\n'
body += b"Content-Type: application/pdf\r\n\r\n"
body += file_data
body += ("\r\n--" + boundary + "--\r\n").encode()

req2 = urllib.request.Request(
    "http://localhost:8000/api/reports/upload",
    data=body,
    headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": f"multipart/form-data; boundary={boundary}"
    }
)
resp2 = urllib.request.urlopen(req2)
result = json.loads(resp2.read().decode())
print(f"Upload: {result['message']}")
print(f"Status: {result['report']['overall_status']}")
print(f"Anomalies: {len(result['report']['anomalies'])}")
print(f"Drug Interactions: {len(result['report']['drug_interactions'])}")
labs = result["report"]["structured_data"].get("lab_values", [])
print(f"Lab Values Found: {len(labs)}")
for lab in labs[:8]:
    print(f"  - {lab['name']}: {lab['value']} {lab.get('unit','')}")
diseases = result["report"]["structured_data"].get("diseases", [])
print(f"Diseases: {diseases}")
meds = result["report"]["structured_data"].get("medicines", [])
print(f"Medicines: {meds}")
