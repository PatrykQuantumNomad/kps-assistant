#!/bin/sh

# Test script for the placeholder replacement script

# Run the placeholder replacement script in testing mode
./helm/replace_placeholders.sh --test \
  --image "your-image:latest" \
  --sha "1234567" \
  --prom-label-key "prometheus.io/scrape" \
  --prom-label-value "true" \
  --lobe-chat-secret "super-secret-key" \
  --database-secret "db-secret-key" \
  --import-database-instance-name "instance-name" \
  --import-database-instance-project "project-name" \
  --import-database-instance-region "us-central1" \
  --import-database-name "database-name"