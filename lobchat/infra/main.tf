/**
 * Main resources for Lobchat deployment.
 *
 * Copyright 2024 Translucent Computing Inc.
 */

locals {
  namespace = data.terraform_remote_state.gke_man.outputs.kubert_assistant_namespace

  ingress_annotations = <<EOF
ingress:
  className: "${data.terraform_remote_state.ingress.outputs.ingress_class_name}"
  annotations:
    external-dns.alpha.kubernetes.io/hostname: ${var.lobchat_url}.
    cert-manager.io/cluster-issuer: ${data.terraform_remote_state.certs.outputs.letsencrypt_cluster_issuer_prod}
    nginx.ingress.kubernetes.io/enable-cors: "true"
    nginx.ingress.kubernetes.io/cors-allow-methods: "*"
    nginx.ingress.kubernetes.io/cors-allow-origin: "https://${var.lobchat_url}"
    nginx.ingress.kubernetes.io/cors-allow-credentials: "true"
    nginx.ingress.kubernetes.io/configuration-snippet: |
      more_clear_headers "Server";
      more_clear_headers "X-Powered-By";
      more_set_headers "X-Frame-Options SAMEORIGIN";
      more_set_headers "X-Xss-Protection: 1; mode=block";
      more_set_headers "X-Content-Type-Options: nosniff";
      more_set_headers "X-Permitted-Cross-Domain-Policies: none";
      more_set_headers "Referrer-Policy: no-referrer";
  hosts:
    - host: ${var.lobchat_url}
      paths:
        - path: /
          pathType: Prefix
  tls:
    - secretName: lobchat-general-tls
      hosts:
        - ${var.lobchat_url}
EOF

  env = <<EOF
env:
  - name: PLUGIN_SETTINGS
    value: "search-engine:SERPAPI_API_KEY=36b1dacee6c8d0d6423d1d457682d55365b9f018"
  - name: DEFAULT_AGENT_CONFIG
    value: 'model=gpt-4o;tts.sttLocale=en-US;plugins=search-engine,lobe-image-designer;inputTemplate="Hello; I am a Kubert assistant;"'
  - name: "KEYCLOAK_ISSUER"
    value: "https://${data.terraform_remote_state.kc.outputs.keycloak_domain}/realms/${data.terraform_remote_state.kc_man.outputs.keycloak_ops_realm}"
  - name: "NEXTAUTH_URL"
    value: "https://${var.lobchat_url}/api/auth"
  - name: "NEXT_AUTH_SECRET"
    value: "${random_password.cookie_secret.result}"
  - name: "NEXT_AUTH_SSO_PROVIDERS"
    value: "keycloak"
  - name: "NEXT_PUBLIC_DEVELOPER_DEBUG"
    value: "1"
EOF

  annotations = <<EOF
annotations:
  "secret.reloader.stakater.com/reload": ${data.terraform_remote_state.es_man.outputs.lobchat_secret_name}
EOF
}

resource "random_password" "cookie_secret" {
  length           = 32
  override_special = "-_"
}

# Deploy Lobchat
resource "helm_release" "lobchat" {
  chart      = "${path.module}/chart"
  name       = var.chart_release_name
  version    = var.chart_version
  namespace  = local.namespace

  values = [
    "${file("values.yaml")}",
    yamlencode({resources=var.resources}),
    local.ingress_annotations,
    local.env,
    local.annotations
  ]

  set {
    name = "envFromSecret"
    value = data.terraform_remote_state.es_man.outputs.lobchat_secret_name
  }
}
