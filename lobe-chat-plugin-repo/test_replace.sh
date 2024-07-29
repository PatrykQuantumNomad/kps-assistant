#!/bin/sh

# Test script for the placeholder replacement script

# Set up test values
TEST_IMAGE="test-image:latest"
TEST_SHA="abc123"
TEST_INGRESS_CLASS_NAME="test-ingress"
TEST_INGRESS_HOSTNAME="test.example.com"
TEST_CLUSTER_ISSUER="letsencrypt-prod"
TEST_LOBECHAT_HOSTNAME="lobechat.example.com"
TEST_GATEWY_HOSTNAME="gateway.example.com"

# Run the placeholder replacement script in testing mode
./helm/replace_placeholders.sh --test --mode full \
  --image "$TEST_IMAGE" \
  --sha "$TEST_SHA" \
  --ingress-class-name "$TEST_INGRESS_CLASS_NAME" \
  --ingress-hostname "$TEST_INGRESS_HOSTNAME" \
  --cluster-issuer "$TEST_CLUSTER_ISSUER" \
  --lobechat-hostname "$TEST_LOBECHAT_HOSTNAME" \
  --gateway-hostname "$TEST_GATEWY_HOSTNAME" \
  --gateway-schema "http" \
  --ingress-schema "http"