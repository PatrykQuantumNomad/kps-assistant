#!/bin/sh

# Perform substitutions for ingress class name, hostname, and cluster issuer
sed -i "s|\${_INGRESS_CLASS_NAME}|${_INGRESS_CLASS_NAME}|g" helm/values.yaml
sed -i "s|\${_INGRESS_HOSTNAME}|${_INGRESS_HOSTNAME}|g" helm/values.yaml
sed -i "s|\${_CLUSTER_ISSUER}|${_CLUSTER_ISSUER}|g" helm/values.yaml

ls -l
ls -l public/
cat public/index.json

# Read the index.json file and escape it properly
INDEX_JSON=$(jq -Rs . < public/index.json)

# Use the escaped JSON in the substitution
sed -i "s|\${_INDEX_JSON}|$INDEX_JSON|g" helm/values.yaml