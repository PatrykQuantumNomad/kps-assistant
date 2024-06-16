# Makefile provide commands for local testing of the image build.
#
# Copyright 2024 Translucent Computing Inc.

# Default Configurations
SHELL := /usr/bin/env bash
IMAGE_NAME ?= runner-test
IMAGE_TAG ?= latest
BUILD_IMAGE = ${IMAGE_NAME}:${IMAGE_TAG}
KUBECTL_VERSION ?= v1.27.14
POPEYE_VERSION ?= v0.21.3
ARCH ?= amd64

# Help target to display available commands
.PHONY: help
help:
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

# Build the image for the specified architecture
.PHONY: build_image
build_image: ## Build the image
	@echo "Building image $(BUILD_IMAGE) for platform linux/$(ARCH)..."
	docker build \
		--build-arg KUBECTL_VERSION=$(KUBECTL_VERSION) \
		--build-arg POPEYE_VERSION=$(POPEYE_VERSION) \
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
