#!/bin/sh

VALUES_YAML_PATH="helm/values.yaml"

# Perform substitutions for ingress class name, hostname, and cluster issuer
sed -i "s|\${_IMAGE}|${_IMAGE}|g" "$VALUES_YAML_PATH"
sed -i "s|\${SHORT_SHA}|${SHORT_SHA}|g" "$VALUES_YAML_PATH"
sed -i "s|\${_INGRESS_CLASS_NAME}|${_INGRESS_CLASS_NAME}|g" "$VALUES_YAML_PATH"
sed -i "s|\${_INGRESS_HOSTNAME}|${_INGRESS_HOSTNAME}|g" "$VALUES_YAML_PATH"
sed -i "s|\${_CLUSTER_ISSUER}|${_CLUSTER_ISSUER}|g" "$VALUES_YAML_PATH"
