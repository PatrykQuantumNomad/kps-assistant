#!/bin/sh

sed -i "s|\${_INGRESS_CLASS_NAME}|${_INGRESS_CLASS_NAME}|g" helm/values.yaml
sed -i "s|\${_INGRESS_HOSTNAME}|${_INGRESS_HOSTNAME}|g" helm/values.yaml
sed -i "s|\${_CLUSTER_ISSUER}|${_CLUSTER_ISSUER}|g" helm/values.yaml

INDEX_JSON=$(jq -Rs . < public/index.json)
sed -i "s|\${_INDEX_JSON}|$INDEX_JSON|g" helm/values.yaml
