"""End-to-end REST API integration tests covering uploads, analyses, dashboard, comparison, and report downloads."""

from __future__ import annotations

from tests.sample_generators import (
    create_sample_docx_bytes,
    create_sample_pdf_bytes,
    create_scanned_pdf_bytes,
)

JD_TEXT = """
Full Stack Developer
Requirements:
- Bachelor's degree in Computer Science
- 1+ years of experience in Python, FastAPI, React, JavaScript, SQL, and MySQL
- Familiarity with Docker, Git, and REST APIs
Preferred:
- Kubernetes and Terraform experience
"""


def test_full_end_to_end_application_workflow(client):
    # 1. Register user
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "EndToEnd User",
            "email": "e2e@example.com",
            "password": "Password123!",
        },
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Reject invalid file upload (.txt)
    bad_upload = client.post(
        "/api/resumes/upload",
        headers=headers,
        files={"file": ("notes.txt", b"plain text", "text/plain")},
    )
    assert bad_upload.status_code == 400

    # 3. Reject disguised fake PDF (bad magic bytes)
    fake_pdf = client.post(
        "/api/resumes/upload",
        headers=headers,
        files={"file": ("fake.pdf", b"not actually a pdf", "application/pdf")},
    )
    assert fake_pdf.status_code == 400

    # 4. Upload scanned PDF -> succeeds with ocr_required status, then analysis is blocked cleanly
    scanned_res = client.post(
        "/api/resumes/upload",
        headers=headers,
        files={"file": ("scanned.pdf", create_scanned_pdf_bytes(), "application/pdf")},
    )
    assert scanned_res.status_code == 201
    scanned_id = scanned_res.json()["id"]
    assert scanned_res.json()["extraction_status"] == "ocr_required"

    blocked_analysis = client.post(
        "/api/analyses",
        headers=headers,
        json={
            "resume_id": scanned_id,
            "job_title": "Python Developer",
            "job_description_text": JD_TEXT,
        },
    )
    assert blocked_analysis.status_code == 400
    assert "ocr" in blocked_analysis.json()["detail"].lower()

    # 5. Upload real PDF and real DOCX resumes
    pdf_up = client.post(
        "/api/resumes/upload",
        headers=headers,
        files={"file": ("priya.pdf", create_sample_pdf_bytes(), "application/pdf")},
    )
    assert pdf_up.status_code == 201, pdf_up.text
    pdf_id = pdf_up.json()["id"]
    assert pdf_up.json()["extraction_status"] == "success"

    docx_up = client.post(
        "/api/resumes/upload",
        headers=headers,
        files={
            "file": (
                "rohan.docx",
                create_sample_docx_bytes(),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert docx_up.status_code == 201, docx_up.text
    docx_id = docx_up.json()["id"]

    # 6. Run two analyses
    a1 = client.post(
        "/api/analyses",
        headers=headers,
        json={
            "resume_id": pdf_id,
            "job_title": "Full Stack Developer",
            "company": "Acme Corp",
            "job_description_text": JD_TEXT,
        },
    )
    assert a1.status_code == 201, a1.text
    a1_data = a1.json()
    assert a1_data["overall_score"] > 0
    assert len(a1_data["resume_improvements"]) > 0
    assert len(a1_data["job_role_recommendations"]) > 0
    assert len(a1_data["career_roadmap"]) > 0

    a2 = client.post(
        "/api/analyses",
        headers=headers,
        json={
            "resume_id": docx_id,
            "job_title": "Full Stack Developer",
            "company": "Acme Corp",
            "job_description_text": JD_TEXT,
        },
    )
    assert a2.status_code == 201
    a2_id = a2.json()["id"]

    # 7. Dashboard aggregation
    dash = client.get("/api/dashboard", headers=headers)
    assert dash.status_code == 200
    dash_data = dash.json()
    assert dash_data["total_resumes"] == 3
    assert dash_data["total_analyses"] == 2
    assert dash_data["highest_score"] >= dash_data["average_score"] > 0

    # 8. Compare analyses
    cmp_res = client.get(f"/api/analyses/compare?ids={a1_data['id']},{a2_id}", headers=headers)
    assert cmp_res.status_code == 200
    assert len(cmp_res.json()["analyses"]) == 2

    # 9. Download PDF & JSON reports
    pdf_rep = client.get(f"/api/analyses/{a1_data['id']}/report?format=pdf", headers=headers)
    assert pdf_rep.status_code == 200
    assert pdf_rep.content.startswith(b"%PDF-")

    json_rep = client.get(f"/api/analyses/{a1_data['id']}/report?format=json", headers=headers)
    assert json_rep.status_code == 200
    assert json_rep.json()["id"] == a1_data["id"]

    # 10. Delete analysis & resume
    del_a = client.delete(f"/api/analyses/{a2_id}", headers=headers)
    assert del_a.status_code == 204
    del_r = client.delete(f"/api/resumes/{scanned_id}", headers=headers)
    assert del_r.status_code == 204
