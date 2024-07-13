#!/bin/bash

# Ensure the script fails on any error
set -e

# Check if jq and python are installed
if ! command -v jq &> /dev/null
then
    echo "jq is required but it's not installed."
    exit 1
fi

if ! command -v python3 &> /dev/null
then
    echo "Python3 is required but it's not installed."
    exit 1
fi

if ! python3 -c "import jwt" &> /dev/null
then
    echo "JWT is required but it's not installed. Install it with: pip install jwt"
    exit 1
fi

# Function to create a JWT token
create_jwt() {
    local payload=$1

    python3 - <<END
from jwt import (
    JWT,
    jwk_from_dict,
    jwk_from_pem,
)
from jwt.utils import get_int_from_datetime
from datetime import datetime, timedelta, timezone
import json

jwt_instance = JWT()

payload = {
  "iat": get_int_from_datetime(datetime.now(timezone.utc)),
  "exp": get_int_from_datetime(
        datetime.now(timezone.utc) + timedelta(hours=1)),
  "auth_time": 1719144397,
  "jti": "cdc4a111-6984-42b6-b617-c30840524b9d",
  "iss": "https://login.kubert.tekstackapps.com/realms/ops",
  "aud": [
    "realm-management",
    "opencost",
    "grafana",
    "broker",
    "alertmanager"
  ],
  "sub": "13f1c205-1d71-4c43-a7ac-c6eca676bb9e",
  "typ": "Bearer",
  "azp": "lobechat",
  "session_state": "470e155f-63e3-4d8c-9c9f-521c7f0d6a0f",
  "realm_access": {
    "roles": [
      "ops"
    ]
  },
  "resource_access": {
    "realm-management": {
      "roles": [
        "view-realm",
        "view-identity-providers",
        "manage-identity-providers",
        "impersonation",
        "realm-admin",
        "create-client",
        "manage-users",
        "query-realms",
        "view-authorization",
        "query-clients",
        "query-users",
        "manage-events",
        "manage-realm",
        "view-events",
        "view-users",
        "view-clients",
        "manage-authorization",
        "manage-clients",
        "query-groups"
      ]
    },
    "lobechat": {
      "roles": [
        "kubert-assistant-helm-view",
        "kubert-assistant-admin",
        "kubert-assistant-helm-admin",
        "kubert-assistant-kubectl-view",
        "kubert-assistant-kubectl-admin",
        "kubert-assistant-opencost",
        "kubert-assistant-popeye",
        "kubert-assistant-sql-server-view",
        "kubert-assistant-sql-server-admin",
      ]
    },
    "opencost": {
      "roles": [
        "Admin"
      ]
    },
    "grafana": {
      "roles": [
        "Viewer",
        "Editor",
        "Admin"
      ]
    },
    "broker": {
      "roles": [
        "read-token"
      ]
    },
    "alertmanager": {
      "roles": [
        "Admin"
      ]
    }
  },
  "scope": "openid groups profile email",
  "sid": "470e155f-63e3-4d8c-9c9f-521c7f0d6a0f",
  "email_verified": True,
  "preferred_username": "patryk@translucentcomputing.com",
  "email": "patryk@translucentcomputing.com"
}

key = jwk_from_dict({"kty": "oct", "k": "your-256-bit-secret"})

access_token = jwt_instance.encode(payload, key, alg="HS256")

message = {
  "accessCode": "",
  "accessToken": access_token,
  "userId": "13f1c205-1d71-4c43-a7ac-c6eca676bb9e",
  "iat": get_int_from_datetime(datetime.now(timezone.utc)),
  "exp": get_int_from_datetime(
        datetime.now(timezone.utc) + timedelta(hours=1))
}

token = jwt_instance.encode(message, key, alg="HS256")

print(token)
END
}

# Check if an exp time is provided as an argument
if [ -n "$1" ]; then
    exp_time=$1
    payload=$(echo $payload | jq --arg exp "$exp_time" '.exp = ($exp | tonumber)')
fi

# Create the JWT token
token=$(create_jwt "$payload" "$secret")

echo "$token"

# curl command using the generated JWT token
curl 'http://localhost:3001/command/sql' \
  -H "X-lobe-chat-auth: $token" \
  -H 'X-lobe-trace: eyJlbmFibGVkIjpmYWxzZX0=' \
  -H "Content-Type: application/json" \
  -d '{
           "command": "select * from orders",
           "is_export": false,
           "is_image": false
         }'
