# A2 completed.
"""
Quillnexa REST API.

Supports TXT, PDF and DOCX uploads with
individual or combined text analysis.
"""

import json
import tempfile
from pathlib import Path
import uuid
import os

from flask import Flask, jsonify, request
from werkzeug.utils import secure_filename

from pypdf import PdfReader
from docx import Document
from tika import parser

from storage_service import (
    upload_bytes,
    download_bytes,
    upload_json,
    download_json,
    file_exists,
    get_storage_client
)
from text_analysis import (
    extract_words,
    split_sentences,
    get_top_words,
    get_sentence_starts,
    get_sentence_statistics
)

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

AVAILABLE_ANALYSES = {
    "word_frequency": get_top_words,
    "sentence_starts": get_sentence_starts,
    "sentence_statistics": get_sentence_statistics
}

SUPPORTED_EXTENSIONS = {".txt", ".pdf", ".docx", ".doc"}


def extract_text_from_file(file_path):
    """Extract text from supported document formats."""

    extension = file_path.suffix.lower()

    if extension == ".txt":
        return file_path.read_text(encoding="utf-8")

    if extension == ".pdf":
        reader = PdfReader(str(file_path))

        if reader.is_encrypted:
            raise ValueError("Password-protected PDFs are not supported.")

        return "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    if extension == ".docx":
        document = Document(str(file_path))

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
        ]
        
        return "\n".join(paragraphs)
        
    if extension == ".doc":
        parsed = parser.from_file(str(file_path))
        return parsed.get("content") or ""

    raise ValueError("Unsupported file format.")


@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "Quillnexa Text Intelligence API"
    }), 200


@app.route("/analyse", methods=["POST"])
def analyse_file():

    if "file" not in request.files:
        return jsonify({"error": "No file was uploaded."}), 400

    uploaded_file = request.files["file"]

    if not uploaded_file.filename:
        return jsonify({"error": "No filename was provided."}), 400

    filename = secure_filename(uploaded_file.filename)
    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        return jsonify({
            "error": "Unsupported file format.",
            "supported_formats": sorted(SUPPORTED_EXTENSIONS)
        }), 400

    # If no operations are selected, run all analyses.
    analyses_data = request.form.get("analyses", "").strip()

    if not analyses_data:
        selected_analyses = list(AVAILABLE_ANALYSES.keys())
    else:
        try:
            selected_analyses = json.loads(analyses_data)
        except json.JSONDecodeError:
            return jsonify({
                "error": "Invalid analyses format. Provide a JSON array."
            }), 400

        if not isinstance(selected_analyses, list):
            return jsonify({
                "error": "Analyses must be provided as a JSON array."
            }), 400

        # An empty selection also means all analyses.
        if not selected_analyses:
            selected_analyses = list(AVAILABLE_ANALYSES.keys())

    if not all(isinstance(item, str) for item in selected_analyses):
        return jsonify({
            "error": "Analysis names must be strings."
        }), 400

    if len(selected_analyses) != len(set(selected_analyses)):
        return jsonify({
            "error": "Duplicate analysis selections are not allowed."
        }), 400

    invalid_analyses = [
        item for item in selected_analyses
        if item not in AVAILABLE_ANALYSES
    ]

    if invalid_analyses:
        return jsonify({
            "error": "Unsupported analysis operation.",
            "invalid_analyses": invalid_analyses,
            "available_analyses": list(AVAILABLE_ANALYSES.keys())
        }), 400

    try:
        with tempfile.TemporaryDirectory() as temp_dir:

            temp_file = Path(temp_dir) / filename
            uploaded_file.save(temp_file)

            extracted_text = extract_text_from_file(temp_file)

            if not extracted_text.strip():
                return jsonify({
                    "error": "No readable text was found in the document."
                }), 400

            # The existing A1 functions accept filenames.
            # Save extracted text temporarily as a UTF-8 file.
            text_file = Path(temp_dir) / "extracted_content.txt"
            text_file.write_text(extracted_text, encoding="utf-8")

            results = {}

            for analysis in selected_analyses:
                analysis_function = AVAILABLE_ANALYSES[analysis]
                results[analysis] = analysis_function(text_file)

        return jsonify({
            "status": "success",
            "filename": filename,
            "selected_analyses": selected_analyses,
            "results": results
        }), 200

    except UnicodeDecodeError:
        return jsonify({
            "error": "The uploaded text file must contain valid UTF-8."
        }), 400

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    except Exception:
        app.logger.exception("Document analysis failed")
        return jsonify({
            "error": "An unexpected error occurred during analysis."
        }), 500

@app.route("/submit", methods=["POST"])
def submit_file():
    """Submit a document for asynchronous Cloud Storage processing."""

    if "file" not in request.files:
        return jsonify({"error": "No file was uploaded."}), 400

    uploaded_file = request.files["file"]

    if not uploaded_file.filename:
        return jsonify({"error": "No filename was provided."}), 400

    filename = secure_filename(uploaded_file.filename)
    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        return jsonify({
            "error": "Unsupported file format.",
            "supported_formats": sorted(SUPPORTED_EXTENSIONS)
        }), 400

    analyses_data = request.form.get("analyses", "").strip()

    if not analyses_data:
        selected_analyses = list(AVAILABLE_ANALYSES.keys())
    else:
        try:
            selected_analyses = json.loads(analyses_data)
        except json.JSONDecodeError:
            return jsonify({
                "error": "Invalid analyses format. Provide a JSON array."
            }), 400

        if not isinstance(selected_analyses, list):
            return jsonify({
                "error": "Analyses must be provided as a JSON array."
            }), 400

        if not selected_analyses:
            selected_analyses = list(AVAILABLE_ANALYSES.keys())

    if not all(isinstance(item, str) for item in selected_analyses):
        return jsonify({
            "error": "Analysis names must be strings."
        }), 400

    if len(selected_analyses) != len(set(selected_analyses)):
        return jsonify({
            "error": "Duplicate analysis selections are not allowed."
        }), 400

    invalid_analyses = [
        item for item in selected_analyses
        if item not in AVAILABLE_ANALYSES
    ]

    if invalid_analyses:
        return jsonify({
            "error": "Unsupported analysis operation.",
            "invalid_analyses": invalid_analyses,
            "available_analyses": list(AVAILABLE_ANALYSES.keys())
        }), 400

    file_bytes = uploaded_file.read()

    if not file_bytes:
        return jsonify({"error": "The uploaded file is empty."}), 400

    job_id = uuid.uuid4().hex
    blob_name = f"uploads/{job_id}/{filename}"

    metadata = {
        "job_id": job_id,
        "original_filename": filename,
        "analyses": json.dumps(selected_analyses)
    }

    try:
        storage_uri = upload_bytes(
            file_bytes=file_bytes,
            destination_blob_name=blob_name,
            content_type=(
                uploaded_file.content_type
                or "application/octet-stream"
            ),
            metadata=metadata
        )

        return jsonify({
            "status": "pending",
            "message": "File uploaded and queued for processing.",
            "job_id": job_id,
            "filename": filename,
            "selected_analyses": selected_analyses,
            "storage_uri": storage_uri,
            "results_url": f"/results/{job_id}"
        }), 202

    except Exception:
        app.logger.exception("Document submission failed")
        return jsonify({
            "error": "Could not submit the document for processing."
        }), 500

@app.route("/events/storage", methods=["POST"])
def process_storage_event():
    """Process a document after Cloud Storage finalises its upload."""

    event_data = request.get_json(silent=True) or {}

    bucket_name = event_data.get("bucket")
    blob_name = event_data.get("name")

    if not bucket_name or not blob_name:
        return jsonify({"error": "Invalid Cloud Storage event."}), 400

    if bucket_name != os.getenv(
        "GCS_BUCKET_NAME",
        "quillnexa-document-storage-2026"
    ):
        return jsonify({"error": "Unexpected storage bucket."}), 400

    try:
        # Read metadata attached to the uploaded document.
        bucket = get_storage_client().bucket(bucket_name)
        blob = bucket.blob(blob_name)
        blob.reload()

        metadata = blob.metadata or {}
        job_id = metadata.get("job_id")
        filename = metadata.get("original_filename")

        if not job_id or not filename:
            return jsonify({"error": "Required job metadata is missing."}), 400

        selected_analyses = json.loads(metadata.get("analyses", "[]"))

        if not selected_analyses or any(
            item not in AVAILABLE_ANALYSES
            for item in selected_analyses
        ):
            return jsonify({"error": "Invalid analysis selection."}), 400

        # Download the original document.
        file_bytes = download_bytes(blob_name)

        with tempfile.TemporaryDirectory() as temp_dir:
            document_path = Path(temp_dir) / filename
            document_path.write_bytes(file_bytes)

            extracted_text = extract_text_from_file(document_path)

            if not extracted_text.strip():
                raise ValueError("No readable text was found in the document.")

            text_path = Path(temp_dir) / "extracted_content.txt"
            text_path.write_text(extracted_text, encoding="utf-8")

            results = {}

            for analysis in selected_analyses:
                results[analysis] = AVAILABLE_ANALYSES[analysis](text_path)

        result_data = {
            "status": "success",
            "job_id": job_id,
            "filename": filename,
            "selected_analyses": selected_analyses,
            "results": results
        }

        upload_json(result_data, f"results/{job_id}.json")

        return "", 204

    except Exception:
        app.logger.exception("Event-driven document processing failed")
        raise
    
@app.route("/results/<job_id>", methods=["GET"])
def get_job_results(job_id):
    """Retrieve the results of an asynchronous analysis job."""

    if not job_id.isalnum():
        return jsonify({"error": "Invalid job ID."}), 400

    result_blob = f"results/{job_id}.json"

    try:
        if not file_exists(result_blob):
            return jsonify({
                "status": "pending",
                "job_id": job_id,
                "message": "Analysis is still processing."
            }), 202

        return jsonify(download_json(result_blob)), 200

    except Exception:
        app.logger.exception("Could not retrieve analysis results")
        return jsonify({
            "error": "Could not retrieve analysis results."
        }), 500

@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "error": "File is too large. Maximum allowed size is 5 MB."
    }), 413


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
