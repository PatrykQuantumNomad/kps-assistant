#!/bin/sh

sed -i "s|\${_IMAGE}|${_IMAGE}|g" values.yaml
sed -i "s|\${SHORT_SHA}|${SHORT_SHA}|g" values.yaml
sed -i "s|\${_INGRESS_CLASS_NAME}|${_INGRESS_CLASS_NAME}|g" values.yaml
sed -i "s|\${_INGRESS_HOSTNAME}|${_INGRESS_HOSTNAME}|g" values.yaml
sed -i "s|\${_CLUSTER_ISSUER}|${_CLUSTER_ISSUER}|g" values.yaml
sed -i "s|\${_PROM_LABEL_KEY}|${_PROM_LABEL_KEY}|g" values.yaml
sed -i "s|\${_PROM_LABEL_VALUE}|${_PROM_LABEL_VALUE}|g" values.yaml