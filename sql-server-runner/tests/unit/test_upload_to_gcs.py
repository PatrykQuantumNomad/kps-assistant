"""
Tests for Google Cloud Storage Uploader Service

This module contains unit tests for the `GoogleCloudStorageService` class.
The tests validate the functionality of uploading files to Google Cloud Storage (GCS) buckets.
Each function tests a specific method of the service class, ensuring its correctness.
"""

from unittest.mock import MagicMock

import pytest
from google.cloud.storage import Client
from google.oauth2.service_account import Credentials
from pytest_mock.plugin import MockerFixture

from src.runner.exception.custom_exceptions import GoogleUplaodError
from src.runner.services.upload_to_gcs import GoogleCloudStorageService


@pytest.fixture
def mock_credentials(mocker: MockerFixture) -> MagicMock:
    """Fixture to mock GCS credentials."""
    return mocker.MagicMock(spec=Credentials)


@pytest.fixture
def mock_storage_client(mocker: MockerFixture) -> MagicMock:
    """Fixture to mock GCS client."""
    return mocker.MagicMock(spec=Client)


@pytest.fixture
def mock_bucket(mocker: MockerFixture) -> MagicMock:
    """Fixture to mock GCS bucket."""
    return mocker.MagicMock()


@pytest.fixture
def mock_blob(mocker: MockerFixture) -> MagicMock:
    """Fixture to mock GCS blob."""
    return mocker.MagicMock()


def test_load_credentials(mocker: MockerFixture, mock_credentials: MagicMock):
    """Test the load_credentials method of GoogleCloudStorageService."""
    # Arrange: Mock the method to load credentials
    mocker.patch.object(Credentials, "from_service_account_file", return_value=mock_credentials)

    # Act: Call the method
    result = GoogleCloudStorageService.load_credentials("dummy_path")

    # Assert: Check if the returned result matches the mock
    assert result == mock_credentials


def test_get_storage_client(mock_credentials: MagicMock, mocker: MockerFixture):
    """Test the get_storage_client method of GoogleCloudStorageService."""
    # Arrange: Mock the client initialization
    mocker.patch.object(Client, "__init__", return_value=None)

    # Act: Call the method
    client = GoogleCloudStorageService.get_storage_client(mock_credentials)

    # Assert: Check if the returned client is of the expected type
    assert isinstance(client, Client)


def test_upload_to_bucket(
    mocker: MockerFixture,
    mock_storage_client: MagicMock,
    mock_bucket: MagicMock,
    mock_blob: MagicMock,
):
    """Test the upload_to_bucket method of GoogleCloudStorageService."""
    # Arrange: Mock the bucket and blob methods
    mocker.patch.object(mock_storage_client, "bucket", return_value=mock_bucket)
    mocker.patch.object(mock_bucket, "blob", return_value=mock_blob)

    # Act: Call the method
    GoogleCloudStorageService.upload_to_bucket(
        mock_storage_client, "dummy_bucket", "dummy_source", "dummy_dest"
    )

    # Assert: Check if the methods were called with the correct arguments
    mock_storage_client.bucket.assert_called_once_with("dummy_bucket")
    mock_bucket.blob.assert_called_once_with("dummy_dest")
    mock_blob.upload_from_filename.assert_called_once_with("dummy_source")


def test_upload_blob_success(
    mocker: MockerFixture, mock_credentials: MagicMock, mock_storage_client: MagicMock
):
    """Test the upload_blob method of GoogleCloudStorageService for a successful scenario."""
    # Arrange: Mock the necessary methods
    mocker.patch.object(
        GoogleCloudStorageService, "load_credentials", return_value=mock_credentials
    )
    mocker.patch.object(
        GoogleCloudStorageService, "get_storage_client", return_value=mock_storage_client
    )
    mocker.patch.object(GoogleCloudStorageService, "upload_to_bucket", return_value="dummy_url")

    # Act: Call the method
    result = GoogleCloudStorageService.upload_blob(
        "dummy_bucket", "dummy_source", "dummy_dest", "dummy_credentials"
    )

    # Assert: Check if the methods were called with the correct arguments
    GoogleCloudStorageService.load_credentials.assert_called_once_with("dummy_credentials")
    GoogleCloudStorageService.get_storage_client.assert_called_once_with(mock_credentials)
    GoogleCloudStorageService.upload_to_bucket.assert_called_once_with(
        mock_storage_client, "dummy_bucket", "dummy_source", "dummy_dest"
    )

    # Check the result
    assert result == "dummy_url"


def test_upload_blob_failure(mocker: MockerFixture):
    """Test the upload_blob method of GoogleCloudStorageService for a failure scenario."""
    # Arrange: Mock the method to throw an exception
    mocker.patch.object(
        GoogleCloudStorageService,
        "load_credentials",
        side_effect=Exception("Failed to load credentials"),
    )

    # Act & Assert: Call the method and expect an exception
    with pytest.raises(GoogleUplaodError) as exc_info:
        GoogleCloudStorageService.upload_blob(
            "dummy_bucket", "dummy_source", "dummy_dest", "dummy_credentials"
        )

    # Check the description attribute of the raised exception
    assert "Failed to upload the file to GCS: Failed to load credentials" in str(
        exc_info.value.description
    )
