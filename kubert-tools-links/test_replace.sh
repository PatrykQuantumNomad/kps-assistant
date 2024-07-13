#!/bin/sh

# Test script for the placeholder replacement script

# Set up test values
TEST_IMAGE="test-image:latest"
TEST_SHA="abc123"
TEST_PROM_LABEL_KEY="test-prom-label-key"
TEST_PROM_LABEL_VALUE="test-prom-label-value"
TEST_KEYCLOAK_DOMAIN="keycloak.example.com"
TEST_KEYCLOAK_OPS_REALM="ops-realm"
TEST_LOBE_CHAT_SECRET="secret-key"

# Run the placeholder replacement script in testing mode
./helm/replace_placeholders.sh --test \
  --image "$TEST_IMAGE" \
  --sha "$TEST_SHA" \
  --prom-label-key "$TEST_PROM_LABEL_KEY" \
  --prom-label-value "$TEST_PROM_LABEL_VALUE" \
  --keycloak-domain "$TEST_KEYCLOAK_DOMAIN" \
  --keycloak-ops-realm "$TEST_KEYCLOAK_OPS_REALM" \
  --lobe-chat-secret "$TEST_LOBE_CHAT_SECRET"