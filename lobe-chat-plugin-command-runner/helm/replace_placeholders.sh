#!/bin/sh

sed -i "s|\${_IMAGE}|${_IMAGE}|g" helm/values.yaml
sed -i "s|\${SHORT_SHA}|${SHORT_SHA}|g" helm/values.yaml
sed -i "s|\${_INGRESS_CLASS_NAME}|${_INGRESS_CLASS_NAME}|g" helm/values.yaml
sed -i "s|\${_INGRESS_HOSTNAME}|${_INGRESS_HOSTNAME}|g" helm/values.yaml
sed -i "s|\${_CLUSTER_ISSUER}|${_CLUSTER_ISSUER}|g" helm/values.yaml
sed -i "s|\${_COMMAND_RUNNER_HOSTNAME}|${_COMMAND_RUNNER_HOSTNAME}|g" helm/values.yaml

sed -i "s|\${_INGRESS_HOSTNAME}|${_INGRESS_HOSTNAME}|g" public/manifest.json
