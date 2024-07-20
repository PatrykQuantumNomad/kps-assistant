"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.

Description: Integration test to test upload to GCS.
"""

import os
import uuid
from typing import Generator

import pytest
from dotenv import load_dotenv
from google.cloud.storage import Client
from google.cloud.storage.blob import Blob
from google.cloud.storage.bucket import Bucket

from config import Settings
from src.runner.exception.custom_exceptions import GoogleUplaodError
from src.runner.services.upload_to_gcs import GoogleCloudStorageService

# Constants
settings = Settings()

# Get the JSON from home dir
CREDENTIALS_PATH = os.path.expanduser(settings.sa_key_path)

TEST_BUCKET_NAME = settings.export_bucket_name
TEST_FILE_PATH = os.path.join(os.path.dirname(__file__), "data", "test_file.txt")
DESTINATION_BLOB_NAME = f"integration_test_uploads/{uuid.uuid4().hex}.txt"


@pytest.fixture
def cleanup_blob() -> Generator[None, None, None]:
    """Fixture to clean up the uploaded blob after the test."""

    yield

    storage_client: Client = Client.from_service_account_json(CREDENTIALS_PATH)
    bucket: Bucket = storage_client.bucket(TEST_BUCKET_NAME)
    blob: Blob = bucket.blob(DESTINATION_BLOB_NAME)
    if blob.exists():
        blob.delete()


def test_upload_blob_integration(cleanup_blob):
    """Test for the upload_blob method of GoogleCloudStorageService."""
    # Act
    public_url = GoogleCloudStorageService.upload_blob(
        TEST_BUCKET_NAME, TEST_FILE_PATH, DESTINATION_BLOB_NAME, CREDENTIALS_PATH
    )

    # Assert
    storage_client = Client.from_service_account_json(CREDENTIALS_PATH)
    bucket = storage_client.bucket(TEST_BUCKET_NAME)
    blob = bucket.blob(DESTINATION_BLOB_NAME)
    assert blob.exists(), "Blob was not uploaded successfully."
    assert (
        public_url == f"https://storage.googleapis.com/{TEST_BUCKET_NAME}/{DESTINATION_BLOB_NAME}"
    ), "Public URL is incorrect."


def test_upload_nonexistent_file():
    """Test uploading a nonexistent file to GCS should raise a GoogleUplaodError."""
    with pytest.raises(GoogleUplaodError) as exc_info:
        GoogleCloudStorageService.upload_blob(
            TEST_BUCKET_NAME, "nonexistent_path.txt", DESTINATION_BLOB_NAME, CREDENTIALS_PATH
        )
    assert "Failed to upload the file to GCS" in str(exc_info.value.description)


def test_upload_with_invalid_credentials():
    """Test uploading a file to GCS with an invalid credentials should raise a GoogleUplaodError."""
    with pytest.raises(GoogleUplaodError) as exc_info:
        GoogleCloudStorageService.upload_blob(
            TEST_BUCKET_NAME,
            TEST_FILE_PATH,
            DESTINATION_BLOB_NAME,
            "path_to_invalid_credentials.json",
        )
    assert "Failed to upload the file to GCS" in str(exc_info.value.description)


def test_upload_to_nonexistent_bucket():
    """Test uploading a file to a nonexistent bucket should raise a GoogleUplaodError."""
    with pytest.raises(GoogleUplaodError) as exc_info:
        GoogleCloudStorageService.upload_blob(
            "nonexistent_bucket_name", TEST_FILE_PATH, DESTINATION_BLOB_NAME, CREDENTIALS_PATH
        )
    assert "Failed to upload the file to GCS" in str(exc_info.value.description)


def test_upload_blob_content(cleanup_blob):
    """Test uploading a file and content to GCS."""
    GoogleCloudStorageService.upload_blob(
        TEST_BUCKET_NAME, TEST_FILE_PATH, DESTINATION_BLOB_NAME, CREDENTIALS_PATH
    )

    storage_client: Client = Client.from_service_account_json(CREDENTIALS_PATH)
    bucket: Bucket = storage_client.bucket(TEST_BUCKET_NAME)
    blob: Blob = bucket.blob(DESTINATION_BLOB_NAME)

    uploaded_content = blob.download_as_text()

    with open(TEST_FILE_PATH, "r") as f:
        original_content = f.read()

    assert (
        uploaded_content == original_content
    ), "Uploaded content does not match the original content."
