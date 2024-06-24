# Info

System to index and search billing code from published PDF files.

## Logging into Google Cloud

Before performing GCP-related operations, you need to authenticate with Google Cloud.
Run the following command to start the authentication process:

```
gcloud auth login --update-adc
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
HTTPS_PROXY=localhost:8888 python run.py
```
