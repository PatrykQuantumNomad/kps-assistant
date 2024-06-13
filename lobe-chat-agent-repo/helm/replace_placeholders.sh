#!/bin/sh

JSON_FILE_PATH="public/index.json"
VALUES_YAML_PATH="helm/values.yaml"

# Perform substitutions for ingress class name, hostname, and cluster issuer
sed -i "s|\${_INGRESS_CLASS_NAME}|${_INGRESS_CLASS_NAME}|g" "$VALUES_YAML_PATH"
sed -i "s|\${_INGRESS_HOSTNAME}|${_INGRESS_HOSTNAME}|g" "$VALUES_YAML_PATH"
sed -i "s|\${_CLUSTER_ISSUER}|${_CLUSTER_ISSUER}|g" "$VALUES_YAML_PATH"


# Read the index.json file and escape it properly
INDEX_JSON=$(cat "$JSON_FILE_PATH")

# Generate checksum of the JSON content
CHECKSUM=$(echo "$INDEX_JSON" | md5sum | awk '{ print $1 }')
sed -i "s|\${_CHECKSUM}|${CHECKSUM}|g" "$VALUES_YAML_PATH"

# Escape special characters for safe insertion into the YAML file
ESCAPED_INDEX_JSON=$(printf '%s\n' "$INDEX_JSON" | sed 's/[&/\]/\\&/g')

# Use awk to replace the placeholder with the escaped JSON content
awk -v json="$ESCAPED_INDEX_JSON" '
{
  gsub("\\${_INDEX_JSON}", json);
  print
}
' "$VALUES_YAML_PATH" > "${VALUES_YAML_PATH}.tmp" && mv "${VALUES_YAML_PATH}.tmp" "$VALUES_YAML_PATH"
