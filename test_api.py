"""
Automated tests for the Quillnexa REST API.
"""

import io
import json

import pytest
from docx import Document

from api import app


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as test_client:
        yield test_client


def create_docx():
    """Create a DOCX document in memory for testing."""

    document = Document()
    document.add_paragraph(
        "Cloud computing provides scalable resources over the internet."
    )
    document.add_paragraph(
        "Python helps organisations analyse data and information."
    )

    file_stream = io.BytesIO()
    document.save(file_stream)
    file_stream.seek(0)

    return file_stream


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_txt_upload(client):
    response = client.post(
        "/analyse",
        data={
            "file": (
                io.BytesIO(b"Python is useful. Cloud computing is powerful."),
                "sample.txt"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert response.json["status"] == "success"
    assert len(response.json["results"]) == 3


def test_docx_upload(client):
    response = client.post(
        "/analyse",
        data={
            "file": (create_docx(), "sample.docx")
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert response.json["status"] == "success"
    assert len(response.json["results"]) == 3


def test_single_analysis_selection(client):
    response = client.post(
        "/analyse",
        data={
            "file": (
                io.BytesIO(b"Python is useful. Cloud computing is powerful."),
                "sample.txt"
            ),
            "analyses": json.dumps(["word_frequency"])
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert list(response.json["results"].keys()) == ["word_frequency"]


def test_multiple_analysis_selection(client):
    response = client.post(
        "/analyse",
        data={
            "file": (
                io.BytesIO(b"Python is useful. Cloud computing is powerful."),
                "sample.txt"
            ),
            "analyses": json.dumps([
                "word_frequency",
                "sentence_statistics"
            ])
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert set(response.json["results"].keys()) == {
        "word_frequency",
        "sentence_statistics"
    }


def test_empty_analysis_selection_runs_all(client):
    response = client.post(
        "/analyse",
        data={
            "file": (
                io.BytesIO(b"Python is useful. Cloud computing is powerful."),
                "sample.txt"
            ),
            "analyses": "[]"
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert len(response.json["results"]) == 3


def test_missing_file(client):
    response = client.post("/analyse")

    assert response.status_code == 400
    assert "error" in response.json


def test_unsupported_file_format(client):
    response = client.post(
        "/analyse",
        data={
            "file": (
                io.BytesIO(b"some content"),
                "sample.exe"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 400
    assert "Unsupported file format" in response.json["error"]


def test_invalid_analysis_json(client):
    response = client.post(
        "/analyse",
        data={
            "file": (
                io.BytesIO(b"Python is useful."),
                "sample.txt"
            ),
            "analyses": "not-valid-json"
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 400


def test_unknown_analysis_name(client):
    response = client.post(
        "/analyse",
        data={
            "file": (
                io.BytesIO(b"Python is useful."),
                "sample.txt"
            ),
            "analyses": json.dumps(["unknown_analysis"])
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 400


def test_duplicate_analysis_selection(client):
    response = client.post(
        "/analyse",
        data={
            "file": (
                io.BytesIO(b"Python is useful."),
                "sample.txt"
            ),
            "analyses": json.dumps([
                "word_frequency",
                "word_frequency"
            ])
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 400


def test_empty_document(client):
    response = client.post(
        "/analyse",
        data={
            "file": (
                io.BytesIO(b""),
                "empty.txt"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 400
    
def test_submit_file(client, monkeypatch):
    """A valid submission should upload to storage and return a job ID."""

    uploaded = {}

    def mock_upload_bytes(
        file_bytes,
        destination_blob_name,
        content_type,
        metadata=None
    ):
        uploaded["file_bytes"] = file_bytes
        uploaded["blob_name"] = destination_blob_name
        uploaded["content_type"] = content_type
        uploaded["metadata"] = metadata

        return f"gs://test-bucket/{destination_blob_name}"

    monkeypatch.setattr("api.upload_bytes", mock_upload_bytes)

    response = client.post(
        "/submit",
        data={
            "file": (
                io.BytesIO(b"Python is useful. Cloud computing is powerful."),
                "sample.txt"
            ),
            "analyses": json.dumps(["word_frequency"])
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 202
    assert response.json["status"] == "pending"
    assert response.json["selected_analyses"] == ["word_frequency"]
    assert response.json["job_id"]
    assert uploaded["file_bytes"] == (
        b"Python is useful. Cloud computing is powerful."
    )
    assert uploaded["metadata"]["job_id"] == response.json["job_id"]
    assert json.loads(uploaded["metadata"]["analyses"]) == [
        "word_frequency"
    ]
    
def test_results_pending(client, monkeypatch):
    monkeypatch.setattr("api.file_exists", lambda name: False)

    response = client.get("/results/abc123")

    assert response.status_code == 202
    assert response.json["status"] == "pending"
    assert response.json["job_id"] == "abc123"

def test_results_available(client, monkeypatch):
    expected = {
        "status": "success",
        "job_id": "abc123",
        "results": {"word_frequency": []}
    }

    monkeypatch.setattr("api.file_exists", lambda name: True)
    monkeypatch.setattr("api.download_json", lambda name: expected)

    response = client.get("/results/abc123")

    assert response.status_code == 200
    assert response.json == expected
    
def test_invalid_job_id(client):
    response = client.get("/results/invalid-job!")

    assert response.status_code == 400