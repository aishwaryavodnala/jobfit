import io

from reportlab.pdfgen import canvas


def make_pdf(text: str) -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    y = 800
    for line in text.splitlines():
        c.drawString(40, y, line)
        y -= 14
    c.save()
    return buf.getvalue()


def test_home_page(client):
    assert client.get("/").status_code == 200


def test_api_match_and_history(client, sample_texts):
    resume, job = sample_texts
    res = client.post("/api/match", json={"resume": resume, "job": job, "job_title": "SWE Intern"})
    assert res.status_code == 200
    body = res.get_json()
    assert "score" in body and body["id"] == 1

    page = client.get("/history")
    assert b"SWE Intern" in page.data


def test_api_rejects_missing_fields(client):
    res = client.post("/api/match", json={"resume": "only a resume"})
    assert res.status_code == 400


def test_pdf_upload_flow(client, sample_texts):
    resume, job = sample_texts
    data = {
        "job_title": "PDF test",
        "job_text": job,
        "resume_file": (io.BytesIO(make_pdf(resume)), "resume.pdf"),
    }
    res = client.post("/match", data=data, content_type="multipart/form-data")
    assert res.status_code == 302
    page = client.get(res.headers["Location"])
    assert page.status_code == 200
    assert b"Flask" in page.data and b"PostgreSQL" in page.data


def test_unknown_match_is_404(client):
    assert client.get("/match/999").status_code == 404
