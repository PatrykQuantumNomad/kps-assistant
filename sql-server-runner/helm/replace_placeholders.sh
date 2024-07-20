#!/bin/sh

# Script to replace placeholders in Helm values.yaml file with actual values.
# Supports testing without overwriting the main files.

set -e

# Path to the Helm values.yaml file
VALUES_YAML_PATH="helm/values.yaml"

# Create temporary files for testing
TESTING=false
if [ "$1" = "--test" ]; then
  TESTING=true
  shift # Remove the --test argument
  cp "$VALUES_YAML_PATH" "${VALUES_YAML_PATH}.test"
  VALUES_YAML_PATH="${VALUES_YAML_PATH}.test"
  echo "Testing mode: Using temporary files ${VALUES_YAML_PATH}"
fi

# Function to replace placeholders in a file
replace_placeholder() {
  file=$1
  placeholder=$2
  value=$3

  # Detect OS and set sed command accordingly
  if [ "$(uname)" = "Darwin" ]; then
    sed -i '' "s|${placeholder}|${value}|g" "$file"
  else
    sed -i "s|${placeholder}|${value}|g" "$file"
  fi
}

# Parse command-line arguments for replacement values
while [ $# -gt 0 ]; do
  case $1 in
    --image)
      _IMAGE=$2
      shift 2
      ;;
    --sha)
      SHORT_SHA=$2
      shift 2
      ;;
    --prom-label-key)
      _PROM_LABEL_KEY=$2
      shift 2
      ;;
    --prom-label-value)
      _PROM_LABEL_VALUE=$2
      shift 2
      ;;
    --lobe-chat-secret)
      _LOBE_CHAT_SECRET=$2
      shift 2
      ;;
    --database-secret)
      _DATABASE_SECRET=$2
      shift 2
      ;;
    --import-database-instance-name)
      _IMPORT_DATABASE_INSTANCE_NAME=$2
      shift 2
      ;;
    --import-database-instance-project)
      _IMPORT_DATABASE_INSTANCE_PROJECT=$2
      shift 2
      ;;
    --import-database-instance-region)
      _IMPORT_DATABASE_INSTANCE_REGION=$2
      shift 2
      ;;
    --import-database-name)
      _IMPORT_DATABASE_NAME=$2
      shift 2
      ;;
    --export-bucket)
       _EXPORT_BUCKET=$2
      shift 2
      ;;
    *)
      echo "Unknown argument: $1"
      exit 1
      ;;
  esac
done

# Ensure all required variables are set
: "${_IMAGE:?Missing --image argument}"
: "${SHORT_SHA:?Missing --sha argument}"
: "${_PROM_LABEL_KEY:?Missing --prom-label-key argument}"
: "${_PROM_LABEL_VALUE:?Missing --prom-label-value argument}"
: "${_LOBE_CHAT_SECRET:?Missing --lobe-chat-secret argument}"
: "${_DATABASE_SECRET:?Missing --database-secret argument}"
: "${_IMPORT_DATABASE_INSTANCE_NAME:?Missing --import-database-instance-name argument}"
: "${_IMPORT_DATABASE_INSTANCE_PROJECT:?Missing --import-database-instance-project argument}"
: "${_IMPORT_DATABASE_INSTANCE_REGION:?Missing --import-database-instance-region argument}"
: "${_IMPORT_DATABASE_NAME:?Missing --import-database-name argument}"
: "${_EXPORT_BUCKET:?Missing --export-bucket argument}"

# Replace placeholders in the values.yaml file
replace_placeholder "$VALUES_YAML_PATH" "\${_IMAGE}" "$_IMAGE"
replace_placeholder "$VALUES_YAML_PATH" "\${SHORT_SHA}" "$SHORT_SHA"
replace_placeholder "$VALUES_YAML_PATH" "\${_PROM_LABEL_KEY}" "$_PROM_LABEL_KEY"
replace_placeholder "$VALUES_YAML_PATH" "\${_PROM_LABEL_VALUE}" "$_PROM_LABEL_VALUE"
replace_placeholder "$VALUES_YAML_PATH" "\${_LOBE_CHAT_SECRET}" "$_LOBE_CHAT_SECRET"
replace_placeholder "$VALUES_YAML_PATH" "\${_DATABASE_SECRET}" "$_DATABASE_SECRET"
replace_placeholder "$VALUES_YAML_PATH" "\${_IMPORT_DATABASE_INSTANCE_NAME}" "$_IMPORT_DATABASE_INSTANCE_NAME"
replace_placeholder "$VALUES_YAML_PATH" "\${_IMPORT_DATABASE_INSTANCE_PROJECT}" "$_IMPORT_DATABASE_INSTANCE_PROJECT"
replace_placeholder "$VALUES_YAML_PATH" "\${_IMPORT_DATABASE_INSTANCE_REGION}" "$_IMPORT_DATABASE_INSTANCE_REGION"
replace_placeholder "$VALUES_YAML_PATH" "\${_IMPORT_DATABASE_NAME}" "$_IMPORT_DATABASE_NAME"
replace_placeholder "$VALUES_YAML_PATH" "\${_EXPORT_BUCKET}" "$_EXPORT_BUCKET"

# Clean up temporary files after testing
if [ "$TESTING" = true ]; then
  echo "Testing mode: Cleaning up temporary files"
  rm "${VALUES_YAML_PATH}"
fi