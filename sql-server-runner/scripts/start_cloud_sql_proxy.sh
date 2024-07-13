#!/usr/bin/env bash

# This script is designed to start the Cloud SQL Proxy on the Bastion host.
# It retrieves the necessary configuration from a Terraform state file stored in a GCS bucket.
# If the Cloud SQL Proxy is not already running, it starts a new one.
#
# Copyright © 2024 Translucent Computing Inc.

# Bash safeties: exit on error, no unset variables, pipelines can't hide errors
set -o errexit
set -o nounset
set -o pipefail

INSTANCE_CONNECTION_NAME=$1
LOCAL_PORT=$2

if [ -z "$INSTANCE_CONNECTION_NAME" ] || [ -z "$LOCAL_PORT" ]; then
  echo "Usage: $0 <INSTANCE_CONNECTION_NAME> <LOCAL_PORT>"
  exit 1
fi

# Set Variables
BUCKET_NAME="tc-tekstack-kps-terraform-state-bucket"
STATE_FILE_PATH="bastion/prod/default.tfstate"
OUTPUT_KEY="bastion_ssh"
TUNNEL_PORT="1433"

# Function to check if a command exists
command_exists() {
  type "$1" &> /dev/null
}

# Check if required commands are installed
if ! command_exists gsutil || ! command_exists jq; then
  echo "Error: Required command(s) 'gsutil' and/or 'jq' are not installed." >&2
  exit 1
fi

echo "Detecting SSH Bastion Tunnel/Proxy for Cloud SQL"

# Check if an SSH tunnel is already running
if [[ ! "$(pgrep -f L${LOCAL_PORT}:127.0.0.1:${TUNNEL_PORT})" ]]; then
  echo "Did not detect a running SSH tunnel. Opening a new one."

  # Try to retrieve the SSH command from the state file
  if ! bastion_ssh_command=$(gsutil cat gs://${BUCKET_NAME}/${STATE_FILE_PATH} | jq -r ".outputs.${OUTPUT_KEY}.value"); then
    echo "Error: Unable to retrieve SSH command from Terraform state." >&2
    exit 1
  fi

  # Safety check for SSH command structure
  if [[ ! $bastion_ssh_command == *"gcloud compute ssh"* ]]; then
    echo "Error: Retrieved command does not look like an SSH command." >&2
    exit 1
  fi

  # Modify the SSH command to establish the tunnel for Cloud SQL Proxy
  bastion_ssh_command="${bastion_ssh_command} -- -L${LOCAL_PORT}:127.0.0.1:${TUNNEL_PORT} -N -f"

  # Execute the command
  echo "Executing ${bastion_ssh_command}"
  eval "${bastion_ssh_command}"
  echo "SSH Tunnel/Proxy for Cloud SQL is now running."
else
  echo "Detected a running SSH tunnel. Skipping."
fi