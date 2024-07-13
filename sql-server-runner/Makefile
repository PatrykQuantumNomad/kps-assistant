# Makefile provide commands for local testing of the image build.
#
# Copyright 2024 Translucent Computing Inc.

# Default Configurations
SHELL := /usr/bin/env bash
IMAGE_NAME ?= sql-runner-test
IMAGE_TAG ?= latest
BUILD_IMAGE = ${IMAGE_NAME}:${IMAGE_TAG}
ARCH ?= amd64

# Cloud SQL Proxy Configurations
INSTANCE_CONNECTION_NAME ?= tcinc-dev:northamerica-northeast2:northwind-813faeb8 # to find the instance use `gcloud sql instances list`
LOCAL_PORT ?= 1433

# Help target to display available commands
.PHONY: help
help:
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

# Build the image for the specified architecture
.PHONY: build_image
build_image: ## Build the image
	@echo "Building image $(BUILD_IMAGE) for platform linux/$(ARCH)..."
	docker build \
		--build-arg ARCH=$(ARCH) \
		--platform linux/$(ARCH) \
		-t $(BUILD_IMAGE) .

# Clean up Docker images
.PHONY: clean
clean: ## Remove Docker images
	@echo "Cleaning up Docker images..."
	docker rmi -f $(BUILD_IMAGE)

# Start SSH Tunnel/Proxy
.PHONY: start_proxy
start_proxy: ## Start SSH Tunnel/Proxy
	@./scripts/start_ssh_tunnel.sh

# Stop SSH Tunnel/Proxy
.PHONY: stop_proxy
stop_proxy: ## Stop SSH Tunnel/Proxy
	@./scripts/stop_ssh_tunnel.sh

# Update Bastion Host with Cloud SQL Proxy
.PHONY: update_bastion_host
update_bastion_host: ## Update Bastion Host with Cloud SQL Proxy
	@./scripts/update_cloud_sql_proxy.sh $(INSTANCE_CONNECTION_NAME)

# Start Cloud SQL Proxy
.PHONY: start_db_proxy
start_db_proxy: ## Start Cloud SQL Proxy
	@./scripts/start_cloud_sql_proxy.sh $(INSTANCE_CONNECTION_NAME) $(LOCAL_PORT)

# Stop Cloud SQL Proxy
.PHONY: stop_db_proxy
stop_db_proxy: ## Stop Cloud SQL Proxy
	@./scripts/stop_cloud_sql_proxy.sh $(LOCAL_PORT)

# Test Endpoint
.PHONY: test_endpoint
test_endpoint: ## Test endpoint
	@./scripts/jwt_test.sh