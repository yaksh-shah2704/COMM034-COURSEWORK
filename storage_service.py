
"""
Google Cloud Storage service for Quillnexa.
"""

import os
from google.cloud import storage
import json


BUCKET_NAME = os.getenv(
    "GCS_BUCKET_NAME",
    "quillnexa-document-storage-2026"
)


def get_storage_client():
    """Create a Google Cloud Storage client using ADC."""
    return storage.Client()


def upload_file(file_path, destination_blob_name):
    """
    Upload a local file to Google Cloud Storage.

    Args:
        file_path: Local path of the file.
        destination_blob_name: Name/path to use inside the bucket.

    Returns:
        The uploaded blob's Cloud Storage URI.
    """
    client = get_storage_client()
    bucket = client.bucket(BUCKET_NAME)
    blob = bucket.blob(destination_blob_name)

    blob.upload_from_filename(file_path)

    return f"gs://{BUCKET_NAME}/{destination_blob_name}"


def file_exists(blob_name):
    """Check whether an object exists in the bucket."""
    client = get_storage_client()
    bucket = client.bucket(BUCKET_NAME)
    blob = bucket.blob(blob_name)

    return blob.exists()


def upload_bytes(file_bytes, destination_blob_name, content_type, metadata=None):
    """Upload in-memory file data to Cloud Storage."""
    client = get_storage_client()
    bucket = client.bucket(BUCKET_NAME)
    blob = bucket.blob(destination_blob_name)

    if metadata:
        blob.metadata = metadata

    blob.upload_from_string(
        file_bytes,
        content_type=content_type
    )

    return f"gs://{BUCKET_NAME}/{destination_blob_name}"


def download_bytes(blob_name):
    """Download an object from Cloud Storage as bytes."""
    client = get_storage_client()
    bucket = client.bucket(BUCKET_NAME)
    blob = bucket.blob(blob_name)

    return blob.download_as_bytes()


def upload_json(data, destination_blob_name):
    """Save analysis results as JSON in Cloud Storage."""
    client = get_storage_client()
    bucket = client.bucket(BUCKET_NAME)
    blob = bucket.blob(destination_blob_name)

    blob.upload_from_string(
        json.dumps(data, indent=4),
        content_type="application/json"
    )

    return f"gs://{BUCKET_NAME}/{destination_blob_name}"


def download_json(blob_name):
    """Retrieve JSON analysis results from Cloud Storage."""
    content = download_bytes(blob_name)
    return json.loads(content.decode("utf-8"))
