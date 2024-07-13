#!/bin/sh

# Script to replace placeholders in Helm values.yaml with actual values.
# Supports testing without overwriting the main files.

# Path to the Helm values.yaml file
VALUES_YAML_PATH="helm/values.yaml"

# Create temporary files for testing
TESTING=false
if [ "$1" = "--test" ]; then
  TESTING=true
  shift # Remove the --test argument
  cp "$VALUES_YAML_PATH" "${VALUES_YAML_PATH}.test"
  cp "$MANIFEST_JSON" "${MANIFEST_JSON}.test"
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
: "${_KEYCLOAK_DOMAIN:?Missing --keycloak-domain argument}"
: "${_KEYCLOAK_OPS_REALM:?Missing --keycloak-ops-realm argument}"
: "${_LOBE_CHAT_SECRET:?Missing --lobe-chat-secret argument}"

# Replace placeholders in the values.yaml file
replace_placeholder "$VALUES_YAML_PATH" "\${_IMAGE}" "$_IMAGE"
replace_placeholder "$VALUES_YAML_PATH" "\${SHORT_SHA}" "$SHORT_SHA"
replace_placeholder "$VALUES_YAML_PATH" "\${_PROM_LABEL_KEY}" "$_PROM_LABEL_KEY"
replace_placeholder "$VALUES_YAML_PATH" "\${_PROM_LABEL_VALUE}" "$_PROM_LABEL_VALUE"
replace_placeholder "$VALUES_YAML_PATH" "\${_KEYCLOAK_DOMAIN}" "$_KEYCLOAK_DOMAIN"
replace_placeholder "$VALUES_YAML_PATH" "\${_KEYCLOAK_OPS_REALM}" "$_KEYCLOAK_OPS_REALM"
replace_placeholder "$VALUES_YAML_PATH" "\${_LOBE_CHAT_SECRET}" "$_LOBE_CHAT_SECRET"

# Clean up temporary files after testing
if [ "$TESTING" = true ]; then
  echo "Testing mode: Cleaning up temporary files"
  rm "${VALUES_YAML_PATH}"
fi