#!/bin/sh

# Script to replace placeholders in Helm values.yaml and manifest.json files with actual values.
# Supports testing without overwriting the main files.

set -e

# Path to the Helm values.yaml file
VALUES_YAML_PATH="helm/values.yaml"
# Directory containing the manifest.json files
MANIFEST_JSON_DIR="public"

# Create temporary files for testing
TESTING=false
if [ "$1" = "--test" ]; then
  TESTING=true
  shift # Remove the --test argument
  cp "$VALUES_YAML_PATH" "${VALUES_YAML_PATH}.test"
  for file in "$MANIFEST_JSON_DIR"/*.json; do
    cp "$file" "${file}.test"
  done
  VALUES_YAML_PATH="${VALUES_YAML_PATH}.test"
  MANIFEST_JSON_DIR="${MANIFEST_JSON_DIR}.test"
  echo "Testing mode: Using temporary files ${VALUES_YAML_PATH} and files in ${MANIFEST_JSON_DIR}"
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
    --ingress-class-name)
      _INGRESS_CLASS_NAME=$2
      shift 2
      ;;
    --ingress-hostname)
      _INGRESS_HOSTNAME=$2
      shift 2
      ;;
    --cluster-issuer)
      _CLUSTER_ISSUER=$2
      shift 2
      ;;
    --command-runner-hostname)
      _COMMAND_RUNNER_HOSTNAME=$2
      shift 2
      ;;
    --mssql-command-runner-hostname)
      _MSSQL_COMMAND_RUNNER_HOSTNAME=$2
      shift 2
      ;;
    --lobechat-hostname)
      _LOBECHAT_HOSTNAME=$2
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
    --keycloak-domain)
      _KEYCLOAK_DOMAIN=$2
      shift 2
      ;;
    --keycloak-ops-realm)
      _KEYCLOAK_OPS_REALM=$2
      shift 2
      ;;
    --lobe-chat-secret)
      _LOBE_CHAT_SECRET=$2
      shift 2
      ;;
    --ingress-schema)
      _INGRESS_SCHEMA=$2
      shift 2
      ;;
    --mode)
      MODE=$2
      shift 2
      ;;
    *)
      echo "Unknown argument: $1"
      exit 1
      ;;
  esac
done

# Ensure all required variables are set based on the mode
if [ "$MODE" = "full" ]; then
  : "${_IMAGE:?Missing --image argument}"
  : "${SHORT_SHA:?Missing --sha argument}"
  : "${_INGRESS_CLASS_NAME:?Missing --ingress-class-name argument}"
  : "${_INGRESS_HOSTNAME:?Missing --ingress-hostname argument}"
  : "${_CLUSTER_ISSUER:?Missing --cluster-issuer argument}"
  : "${_COMMAND_RUNNER_HOSTNAME:?Missing --command-runner-hostname argument}"
  : "${_MSSQL_COMMAND_RUNNER_HOSTNAME:?Missing --mssql-command-runner-hostname argument}"
  : "${_LOBECHAT_HOSTNAME:?Missing --lobechat-hostname argument}"
  : "${_PROM_LABEL_KEY:?Missing --prom-label-key argument}"
  : "${_PROM_LABEL_VALUE:?Missing --prom-label-value argument}"
  : "${_KEYCLOAK_DOMAIN:?Missing --keycloak-domain argument}"
  : "${_KEYCLOAK_OPS_REALM:?Missing --keycloak-ops-realm argument}"
  : "${_LOBE_CHAT_SECRET:?Missing --lobe-chat-secret argument}"
  : "${_INGRESS_SCHEMA:?Missing --ingress-schema argument}"
elif [ "$MODE" = "partial" ]; then
  : "${_INGRESS_HOSTNAME:?Missing --ingress-hostname argument}"
  : "${_INGRESS_SCHEMA:?Missing --ingress-schema argument}"
else
  echo "Unknown or missing mode. Use --mode full or --mode partial."
  exit 1
fi

# Replace placeholders in the values.yaml file
replace_placeholder "$VALUES_YAML_PATH" "\${_IMAGE}" "$_IMAGE"
replace_placeholder "$VALUES_YAML_PATH" "\${SHORT_SHA}" "$SHORT_SHA"
replace_placeholder "$VALUES_YAML_PATH" "\${_INGRESS_CLASS_NAME}" "$_INGRESS_CLASS_NAME"
replace_placeholder "$VALUES_YAML_PATH" "\${_INGRESS_HOSTNAME}" "$_INGRESS_HOSTNAME"
replace_placeholder "$VALUES_YAML_PATH" "\${_CLUSTER_ISSUER}" "$_CLUSTER_ISSUER"
replace_placeholder "$VALUES_YAML_PATH" "\${_COMMAND_RUNNER_HOSTNAME}" "$_COMMAND_RUNNER_HOSTNAME"
replace_placeholder "$VALUES_YAML_PATH" "\${_MSSQL_COMMAND_RUNNER_HOSTNAME}" "$_MSSQL_COMMAND_RUNNER_HOSTNAME"
replace_placeholder "$VALUES_YAML_PATH" "\${_LOBECHAT_HOSTNAME}" "$_LOBECHAT_HOSTNAME"
replace_placeholder "$VALUES_YAML_PATH" "\${_PROM_LABEL_KEY}" "$_PROM_LABEL_KEY"
replace_placeholder "$VALUES_YAML_PATH" "\${_PROM_LABEL_VALUE}" "$_PROM_LABEL_VALUE"
replace_placeholder "$VALUES_YAML_PATH" "\${_KEYCLOAK_DOMAIN}" "$_KEYCLOAK_DOMAIN"
replace_placeholder "$VALUES_YAML_PATH" "\${_KEYCLOAK_OPS_REALM}" "$_KEYCLOAK_OPS_REALM"
replace_placeholder "$VALUES_YAML_PATH" "\${_LOBE_CHAT_SECRET}" "$_LOBE_CHAT_SECRET"

# Replace placeholders in each manifest.json file
for file in "$MANIFEST_JSON_DIR"/*.json; do
  replace_placeholder "$file" "\${_INGRESS_HOSTNAME}" "$_INGRESS_HOSTNAME"
  replace_placeholder "$file" "\${_INGRESS_SCHEMA}" "$_INGRESS_SCHEMA"
done

# Clean up temporary files after testing
if [ "$TESTING" = true ]; then
  echo "Testing mode: Cleaning up temporary files"
  rm "${VALUES_YAML_PATH}"
  for file in "$MANIFEST_JSON_DIR"/*.test; do
    rm "$file"
  done
fi