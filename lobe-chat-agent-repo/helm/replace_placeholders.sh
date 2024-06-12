#!/bin/sh

# Perform substitutions for ingress class name, hostname, and cluster issuer
sed -i "s|\${_INGRESS_CLASS_NAME}|${_INGRESS_CLASS_NAME}|g" helm/values.yaml
sed -i "s|\${_INGRESS_HOSTNAME}|${_INGRESS_HOSTNAME}|g" helm/values.yaml
sed -i "s|\${_CLUSTER_ISSUER}|${_CLUSTER_ISSUER}|g" helm/values.yaml

# Load the JSON content as a raw string
echo "Reading raw JSON content from public/index.json"
RAW_JSON=$(cat public/index.json | jq -Rs .)

# Use yq to replace the placeholder in values.yaml with the JSON content
echo "Updating index.json"
yq eval ".extraDeploy[0].data.\"index.json\" = $RAW_JSON" -i helm/values.yaml
