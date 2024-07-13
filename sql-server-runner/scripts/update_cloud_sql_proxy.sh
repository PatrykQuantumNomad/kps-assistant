#!/usr/bin/env bash

# This script is designed to SSH into the Bastion host to update the environment file,
# restart the Cloud SQL Proxy service.
#
# Copyright © 2024 Translucent Computing Inc.

# Bash safeties: exit on error, no unset variables, pipelines can't hide errors
set -o errexit
set -o nounset
set -o pipefail

# Set Variables
DB_INSTANCE_NAME=$1

if [ -z "$INSTANCE_CONNECTION_NAME" ]; then
    echo "Usage: $0 <INSTANCE_CONNECTION_NAME>"
    exit 1
fi


BUCKET_NAME="tc-tekstack-kps-terraform-state-bucket"
STATE_FILE_PATH="bastion/prod/default.tfstate"
OUTPUT_KEY="bastion_ssh"

# Function to check if a command exists
command_exists() {
    type "$1" &> /dev/null
}

# Check if required commands are installed
if ! command_exists gsutil || ! command_exists jq; then
    echo "Error: Required command(s) 'gsutil' and/or 'jq' are not installed." >&2
    exit 1
fi

# Check if required commands are installed
if ! command_exists gcloud; then
    echo "Error: Required command 'gcloud' is not installed." >&2
    exit 1
fi

echo "Updating Cloud SQL Proxy configuration on the bastion host..."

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

# SSH into the bastion host
bastion_ssh_command="${bastion_ssh_command} --command \"
    # Verify the environment file
    echo 'Verifying environment file...'
    cat /etc/default/cloud-sql-proxy

    # Update environment file with actual values
    echo 'Updating environment file with actual values...'
    sudo bash -c 'cat <<EOF > /etc/default/cloud-sql-proxy
DB_INSTANCE_NAME=${DB_INSTANCE_NAME}
EOF'

    # Restart the Cloud SQL Proxy service to apply changes
    echo 'Restarting Cloud SQL Proxy service...'
    sudo systemctl restart cloud-sql-proxy

    echo 'Cloud SQL Proxy configuration update completed.'
\""

echo "Executing ${bastion_ssh_command}"
eval "${bastion_ssh_command}"
echo "Cloud SQL Proxy setup is complete. You can now connect to the Cloud SQL instance through the SSH tunnel."