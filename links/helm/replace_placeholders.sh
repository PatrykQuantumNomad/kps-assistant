#!/bin/sh

# Script to replace placeholders in Helm values.yaml and manifest.json files with actual values.
# Supports testing without overwriting the main files.

# Path to the Helm values.yaml file
VALUES_YAML_PATH="helm/values.yaml"
# Path to the manifest.json file
MANIFEST_JSON="public/manifest.json"

# Create temporary files for testing
TESTING=false
if [ "$1" = "--test" ]; then
  TESTING=true
  shift # Remove the --test argument
  cp "$VALUES_YAML_PATH" "${VALUES_YAML_PATH}.test"
  cp "$MANIFEST_JSON" "${MANIFEST_JSON}.test"
  VALUES_YAML_PATH="${VALUES_YAML_PATH}.test"
  MANIFEST_JSON="${MANIFEST_JSON}.test"
  echo "Testing mode: Using temporary files ${VALUES_YAML_PATH} and ${MANIFEST_JSON}"
fi

# Function to replace placeholders in a file
replace_placeholder() {
  local file=$1
  local placeholder=$2
  local value=$3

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
    *)
      echo "Unknown argument: $1"
      exit 1
      ;;
  esac
done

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


# Replace placeholders in the manifest.json file
replace_placeholder "$MANIFEST_JSON" "\${_INGRESS_HOSTNAME}" "$_INGRESS_HOSTNAME"

# Clean up temporary files after testing
if [ "$TESTING" = true ]; then
  echo "Testing mode: Cleaning up temporary files"
  rm "${VALUES_YAML_PATH}"
  rm "${MANIFEST_JSON}"
fi
