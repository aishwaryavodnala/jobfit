"""JobFit: see how well your resume matches a job, and why.

Run:  python app.py   then open http://127.0.0.1:5000
"""

import os

from flask import Flask, abort, g, jsonify, redirect, render_template, request, url_for

import db
from matcher import match
from parsing import clean_text, pdf_to_text

MAX_UPLOAD_MB = 5


def create_app(database_path: str | None = None) -> Flask:
    app = Flask(__name__)
    app.config["DATABASE"] = database_path or os.environ.get("JOBFIT_DB", "jobfit.db")
    app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_MB * 1024 * 1024

    def get_db():
        if "db" not in g:
            g.db = db.connect(app.config["DATABASE"])
        return g.db

    @app.teardown_appcontext
    def close_db(_exc):
        conn = g.pop("db", None)
        if conn is not None:
            conn.close()

    def read_resume() -> str:
        """Resume text from an uploaded PDF/TXT, or from the text box."""
        upload = request.files.get("resume_file")
        if upload and upload.filename:
            data = upload.read()
            if upload.filename.lower().endswith(".pdf"):
                return pdf_to_text(data)
            return clean_text(data.decode("utf-8", errors="ignore"))
        return clean_text(request.form.get("resume_text", ""))

    @app.get("/")
    def index():
        return render_template("index.html", error=None)

    @app.post("/match")
    def match_page():
        resume_text = read_resume()
        job_text = clean_text(request.form.get("job_text", ""))
        job_title = request.form.get("job_title", "").strip() or "Untitled job"

        if not resume_text or not job_text:
            return render_template("index.html", error="Add both a resume and a job description."), 400

        result = match(resume_text, job_text).to_dict()
        match_id = db.save_match(get_db(), job_title, result)
        return redirect(url_for("result_page", match_id=match_id))

    @app.get("/match/<int:match_id>")
    def result_page(match_id):
        record = db.get_match(get_db(), match_id)
        if record is None:
            abort(404)
        return render_template("result.html", record=record, r=record["result"])

    @app.get("/history")
    def history():
        return render_template("history.html", matches=db.list_matches(get_db()))

    @app.post("/api/match")
    def api_match():
        """JSON API: {"resume": "...", "job": "...", "job_title": "..."} -> match result."""
        body = request.get_json(silent=True) or {}
        resume_text = clean_text(body.get("resume", ""))
        job_text = clean_text(body.get("job", ""))
        if not resume_text or not job_text:
            return jsonify(error="Both 'resume' and 'job' are required."), 400

        result = match(resume_text, job_text).to_dict()
        result["id"] = db.save_match(get_db(), body.get("job_title") or "Untitled job", result)
        return jsonify(result)

    @app.errorhandler(413)
    def too_large(_e):
        return render_template("index.html", error=f"File is over {MAX_UPLOAD_MB} MB."), 413

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
