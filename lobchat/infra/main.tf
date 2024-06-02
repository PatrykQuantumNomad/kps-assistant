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
    - secretName: headlamp-general-tls
      hosts:
        - ${var.lobchat_url}
EOF

}

# Deploy Headlamp
resource "helm_release" "headlamp" {
  repository = "https://darox.github.io/helm-charts/"
  chart      = "lobe-chat"
  name       = var.chart_release_name
  version    = var.chart_version
  namespace  = local.namespace

  values = [
    "${file("values.yaml")}",
    yamlencode({resources=var.resources}),
    local.ingress_annotations
  ]

  set {
    name = "envFromSecret"
    value = data.terraform_remote_state.es_man.outputs.lobchat_secret_name
  }
}
