"""
Google Cloud Storage Uploader

This module provides a utility class to upload files to
Google Cloud Storage (GCS) buckets.
"""

from google.cloud.storage import Client
from google.cloud.storage.blob import Blob
from google.cloud.storage.bucket import Bucket
from google.oauth2.service_account import Credentials

from ..exception.custom_exceptions import GoogleUplaodError
from ..util.logger import AppLogger


class GoogleCloudStorageService:
    """
    Service class for operations related to Google Cloud Storage.
    """

    @classmethod
    def load_credentials(cls, credentials_path: str) -> Credentials:
        """
        Load the credentials from the service account json file.

        Args:
            credentials_path (str): The path to the service account credentials JSON file.

        Returns:
            Credentials: Loaded credentials object.
        """
        return Credentials.from_service_account_file(credentials_path)  # type: ignore

    @classmethod
    def get_storage_client(cls, credentials: Credentials) -> Client:
        """
        Get the storage client using the provided credentials.

        Args:
            credentials (Credentials): Loaded credentials object.

        Returns:
            Client: Google Cloud Storage client.
        """
        return Client(credentials=credentials)

    @classmethod
    def upload_to_bucket(
        cls,
        storage_client: Client,
        bucket_name: str,
        source_file_name: str,
        destination_blob_name: str,
    ) -> str:
        """
         Uploads a file to the specified Google Cloud Storage bucket and returns the public URL.

        Args:
            storage_client (Client): Google Cloud Storage client.
            bucket_name (str): The name of the GCS bucket.
            source_file_name (str): The path to the file to be uploaded.
            destination_blob_name (str): The destination path within the GCS bucket.

        Returns:
            str: Public URL of the uploaded file.
        """
        AppLogger.info(
            f"Uploading {source_file_name} to bucket {bucket_name} at {destination_blob_name}"
        )

        try:
            bucket: Bucket = storage_client.bucket(bucket_name)  # type: ignore
            blob: Blob = bucket.blob(destination_blob_name)  # type: ignore
            blob.upload_from_filename(source_file_name)  # type: ignore
            AppLogger.info(
                f"File {source_file_name} uploaded to {destination_blob_name} in bucket {bucket_name}."
            )
            public_url = f"https://storage.googleapis.com/{bucket_name}/{destination_blob_name}"
            return public_url
        except Exception as exc:
            AppLogger.error(
                f"Failed to upload file {source_file_name} to bucket {bucket_name}: {str(exc)}"
            )
            raise GoogleUplaodError(
                description=f"Failed to upload the file to GCS: {str(exc)}"
            ) from exc

    @classmethod
    def upload_blob(
        cls,
        bucket_name: str,
        source_file_name: str,
        destination_blob_name: str,
        credentials_path: str,
    ) -> str:
        """
        Uploads a file to the specified Google Cloud Storage bucket and returns the public URL.

        Args:
            bucket_name (str): The name of the GCS bucket.
            source_file_name (str): The path to the file to be uploaded.
            destination_blob_name (str): The destination path within the GCS bucket.
            credentials_path (str): The path to the service account credentials JSON file.

        Returns:
            str: Public URL of the uploaded file.

        Raises:
            GoogleUplaodError: If there's an error during the upload process.
        """

        AppLogger.info(
            f"Starting upload_blob with bucket_name={bucket_name}, "
            f"source_file_name={source_file_name}, destination_blob_name={destination_blob_name}, "
            f"credentials_path={credentials_path}"
        )

        try:
            credentials = cls.load_credentials(credentials_path)
            storage_client = cls.get_storage_client(credentials)
            public_url = cls.upload_to_bucket(
                storage_client, bucket_name, source_file_name, destination_blob_name
            )
            return public_url
        except Exception as exc:
            AppLogger.error(f"Upload to bucket failed: {str(exc)}")
            raise GoogleUplaodError(
                description=f"Failed to upload the file to GCS: {str(exc)}"
            ) from exc
