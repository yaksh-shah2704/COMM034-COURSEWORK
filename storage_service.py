
"""
Google Cloud Storage service for Quillnexa.
"""

import os
from google.cloud import storage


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
