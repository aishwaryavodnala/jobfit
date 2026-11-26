import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from app import create_app  # noqa: E402


@pytest.fixture
def sample_texts():
    with open(os.path.join(ROOT, "samples", "resume_sample.txt")) as f:
        resume = f.read()
    with open(os.path.join(ROOT, "samples", "job_swe_intern.txt")) as f:
        job = f.read()
    return resume, job


@pytest.fixture
def client(tmp_path):
    app = create_app(str(tmp_path / "test.db"))
    app.config["TESTING"] = True
    return app.test_client()
