# Info

Kubert Assistant SQL Server Agent runner.

## Logging into Google Cloud

Before performing GCP-related operations, you need to authenticate with Google Cloud.
Run the following command to start the authentication process:

```bash
gcloud auth login
```

## Python Environment

```bash
pyenv install 3.9.12
```

Use pyenv to create new venv

```bash
pyenv virtualenv 3.9.12 kubert-tools
```

Activate the new venv

```bash
pyenv activate kubert-tools
```

Set the pyenv version as local for this directory

```bash
pyenv local kubert-tools
```

## Install libs

Install python libs

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt -r dev-requirements.txt
```

## Running server locally

```bash
python run.py
```

## Scripts Overview

`update_cloud_sql_proxy.sh`

This script updates the Cloud SQL Proxy configuration on the Bastion host by modifying the environment file and restarting the Cloud SQL Proxy service.

`start_cloud_sql_proxy.sh`

This script starts the Cloud SQL Proxy on the Bastion host by establishing an SSH tunnel. It retrieves the necessary configuration from a Terraform state file stored in a GCS bucket.

`stop_cloud_sql_proxy.sh`

This script stops an SSH tunnel/proxy to a Bastion host by terminating the running process. It checks for an existing SSH tunnel running on the specified local port and stops it gracefully.
