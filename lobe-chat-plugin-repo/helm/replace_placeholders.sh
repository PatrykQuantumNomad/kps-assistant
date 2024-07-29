#!/bin/sh

# Script to replace placeholders in Helm values.yaml file and specified JSON files with actual values.
# Supports testing without overwriting the main files.

set -e

# Path to the Helm values.yaml file
VALUES_YAML_PATH="helm/values.yaml"
PLUGIN_JSON_PATH="src/*.json"

# Create temporary files for testing
TESTING=false
if [ "$1" = "--test" ]; then
  TESTING=true
  shift # Remove the --test argument
  cp "$VALUES_YAML_PATH" "${VALUES_YAML_PATH}.test"
  VALUES_YAML_PATH="${VALUES_YAML_PATH}.test"
  echo "Testing mode: Using temporary files ${VALUES_YAML_PATH}"

  for json_file in $PLUGIN_JSON_PATH; do
    cp "$json_file" "${json_file}.test"
  done
  PLUGIN_JSON_PATH="src/*.json.test"
  echo "Testing mode: Using temporary files ${PLUGIN_JSON_PATH}"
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
    --lobechat-hostname)
      _LOBECHAT_HOSTNAME=$2
      shift 2
      ;;
    --gateway-hostname)
      _GATEWAY_HOSTNAME=$2
      shift 2
      ;;
    --gateway-schema)
      _GATEWAY_SCHEMA=$2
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
  : "${_LOBECHAT_HOSTNAME:?Missing --lobechat-hostname argument}"
  : "${_GATEWAY_HOSTNAME:?Missing --gateway-hostname argument}"
  : "${_GATEWAY_SCHEMA:?Missing --gateway-schema argument}"
  : "${_INGRESS_SCHEMA:?Missing --ingress-schema argument}"
elif [ "$MODE" = "partial" ]; then
  : "${_INGRESS_HOSTNAME:?Missing --ingress-hostname argument}"
  : "${_GATEWAY_HOSTNAME:?Missing --gateway-hostname argument}"
  : "${_GATEWAY_SCHEMA:?Missing --gateway-schema argument}"
  : "${_INGRESS_SCHEMA:?Missing --ingress-schema argument}"
else
  echo "Unknown or missing mode. Use --mode full or --mode partial."
  exit 1
fi

# Replace placeholders in the values.yaml file
if [ "$MODE" = "full" ]; then
  replace_placeholder "$VALUES_YAML_PATH" "\${_IMAGE}" "$_IMAGE"
  replace_placeholder "$VALUES_YAML_PATH" "\${SHORT_SHA}" "$SHORT_SHA"
  replace_placeholder "$VALUES_YAML_PATH" "\${_INGRESS_CLASS_NAME}" "$_INGRESS_CLASS_NAME"
  replace_placeholder "$VALUES_YAML_PATH" "\${_INGRESS_HOSTNAME}" "$_INGRESS_HOSTNAME"
  replace_placeholder "$VALUES_YAML_PATH" "\${_CLUSTER_ISSUER}" "$_CLUSTER_ISSUER"
  replace_placeholder "$VALUES_YAML_PATH" "\${_LOBECHAT_HOSTNAME}" "$_LOBECHAT_HOSTNAME"
fi

# Replace placeholders in the JSON files
for json_file in $PLUGIN_JSON_PATH; do
  replace_placeholder "$json_file" "\${_GATEWAY_HOSTNAME}" "$_GATEWAY_HOSTNAME"
  replace_placeholder "$json_file" "\${_INGRESS_HOSTNAME}" "$_INGRESS_HOSTNAME"
  replace_placeholder "$json_file" "\${_GATEWAY_SCHEMA}" "$_GATEWAY_SCHEMA"
  replace_placeholder "$json_file" "\${_INGRESS_SCHEMA}" "$_INGRESS_SCHEMA"
done

# Clean up temporary files after testing
if [ "$TESTING" = true ]; then
  echo "Testing mode: Cleaning up temporary files"
  rm "${VALUES_YAML_PATH}"
  for json_file in $PLUGIN_JSON_PATH; do
    rm "$json_file"
  done
fi