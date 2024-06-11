#!/bin/sh

sed -i "s|\${_IMAGE}|${_IMAGE}|g" values.yaml
sed -i "s|\${SHORT_SHA}|${SHORT_SHA}|g" values.yaml
sed -i "s|\${_INGRESS_CLASS_NAME}|${_INGRESS_CLASS_NAME}|g" values.yaml
sed -i "s|\${_INGRESS_URL}|${_INGRESS_URL}|g" values.yaml
sed -i "s|\${_CLUSTER_ISSUER}|${_CLUSTER_ISSUER}|g" values.yaml
sed -i "s|\${_COMMAND_RUNNER_URL}|${_COMMAND_RUNNER_URL}|g" values.yaml

sed -i "s|\${_INGRESS_URL}|${_INGRESS_URL}|g" ../public/mainfest.json
