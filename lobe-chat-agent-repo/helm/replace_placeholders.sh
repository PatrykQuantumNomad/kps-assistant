#!/bin/sh

# Perform substitutions for ingress class name, hostname, and cluster issuer
sed -i "s|\${_INGRESS_CLASS_NAME}|${_INGRESS_CLASS_NAME}|g" helm/values.yaml
sed -i "s|\${_INGRESS_HOSTNAME}|${_INGRESS_HOSTNAME}|g" helm/values.yaml
sed -i "s|\${_CLUSTER_ISSUER}|${_CLUSTER_ISSUER}|g" helm/values.yaml

# Read the raw JSON content
echo "Reading raw JSON content from public/index.json"
INDEX_JSON=$(cat public/index.json | jq -c .)

# Escape special characters for sed
echo "Escaping special characters in JSON content"
INDEX_JSON_ESCAPED=$(printf '%s\n' "$INDEX_JSON" | sed -e 's/\\/\\\\/g' -e 's/&/\\&/g' -e 's/\//\\\//g' -e 's/`/\\`/g' -e 's/\$/\\$/g')

# Output the escaped JSON for debugging
echo "Escaped JSON content: $INDEX_JSON_ESCAPED"

# Use the escaped JSON in the substitution
echo "Substituting _INDEX_JSON with escaped JSON content"
sed -i "s|\${_INDEX_JSON}|$INDEX_JSON_ESCAPED|g" helm/values.yaml