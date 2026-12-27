
"""
Tests for the Quillnexa Cloud Storage service.
"""

from storage_service import upload_file, file_exists


def test_upload_file():
    test_file = "storage_test.txt"
    blob_name = "test-uploads/storage_test.txt"

    with open(test_file, "w", encoding="utf-8") as file:
        file.write("Quillnexa Cloud Storage integration test.")

    try:
        result = upload_file(test_file, blob_name)

        assert result == (
            "gs://quillnexa-document-storage-2026/"
            "test-uploads/storage_test.txt"
        )
        assert file_exists(blob_name)

    finally:
        # Remove the local test file.
        import os
        if os.path.exists(test_file):
            os.remove(test_file)
