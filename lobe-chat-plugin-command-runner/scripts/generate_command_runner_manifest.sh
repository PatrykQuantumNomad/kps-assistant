#!/bin/sh

# Function to generate manifest.json
generate_manifest() {
    apis="$1"
    base_manifest='{
    "$schema": "../node_modules/@lobehub/chat-plugin-sdk/schema.json",
    "api": [],
    "author": "Patryk Golabek",
    "createdAt": "2024-06-04",
    "homepage": "",
    "identifier": "kubert-command-runner",
    "gateway": "${_INGRESS_SCHEMA}://${_INGRESS_HOSTNAME}/api/gateway",
    "meta": {
        "avatar": "🚀",
        "tags": ["Kubert", "DevOps", "Kubernetes"],
        "title": "Kubert Command Runner",
        "description": "This is a Kubert plugin to execute commands in kubernetes cluster."
    },
    "version": "1",
    "type": "markdown"
}'

    # Define the API templates
    api_templates='{
        "executeKubectl": {
            "url": "https://notusedforsecurityreasons.com",
            "name": "executeKubectl",
            "description": "Executes Kubernetes kubectl commands.",
            "parameters": {
                "properties": {
                    "command": {
                        "description": "Full Kubectl command to execute.",
                        "type": "string"
                    }
                },
                "required": ["command"],
                "type": "object"
            }
        },
        "executePopeye": {
            "url": "https://notusedforsecurityreasons.com",
            "name": "executePopeye",
            "description": "Executes Kubernetes popeye commands.",
            "parameters": {
                "properties": {
                    "command": {
                        "description": "Full popeye command to execute.",
                        "type": "string"
                    }
                },
                "required": ["command"],
                "type": "object"
            }
        },
        "executeCost": {
            "url": "https://notusedforsecurityreasons.com",
            "name": "executeCost",
            "description": "Executes Kubernetes cost commands.",
            "parameters": {
                "properties": {
                    "command": {
                        "description": "Full Cost command to execute.",
                        "type": "string"
                    }
                },
                "required": ["command"],
                "type": "object"
            }
        },
        "executeHelm": {
            "url": "https://notusedforsecurityreasons.com",
            "name": "executeHelm",
            "description": "Executes Kubernetes Helm commands.",
            "parameters": {
                "properties": {
                    "command": {
                        "description": "Full Helm command to execute.",
                        "type": "string"
                    }
                },
                "required": ["command"],
                "type": "object"
            }
        }
    }'

    # Convert the API templates to individual variables
    executeKubectl=$(echo "$api_templates" | jq -c '.executeKubectl')
    executePopeye=$(echo "$api_templates" | jq -c '.executePopeye')
    executeCost=$(echo "$api_templates" | jq -c '.executeCost')
    executeHelm=$(echo "$api_templates" | jq -c '.executeHelm')

    # Initialize API array
    api_array="[]"

    # Add selected APIs to the array
    for api in $apis; do
        case "$api" in
            executeKubectl)
                api_array=$(echo "$api_array" | jq '. += ['"$executeKubectl"']')
                ;;
            executePopeye)
                api_array=$(echo "$api_array" | jq '. += ['"$executePopeye"']')
                ;;
            executeCost)
                api_array=$(echo "$api_array" | jq '. += ['"$executeCost"']')
                ;;
            executeHelm)
                api_array=$(echo "$api_array" | jq '. += ['"$executeHelm"']')
                ;;
        esac
    done

    # Construct the final manifest
    manifest=$(echo "$base_manifest" | jq --argjson api "$api_array" '.api = $api')

    # Write the manifest to the public folder
    echo "$manifest" > public/manifest.json
}
