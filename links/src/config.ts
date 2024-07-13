/**
 * config.ts
 *
 * This file is responsible for loading and configuring environment variables.
 * It defines application constants used throughout the application.
 *
 * @version 1.0.0
 * @date 2024-06-18
 * @copyright 2024 Translucent Computing Inc
 */

/**
 * The port on which the application server listens.
 * Default is 3000 if not specified in the environment variables.
 */
export const PORT = Number(process.env.PORT ?? 3000)

/**
 * The port on which the probe server listens.
 * Default is 3200 if not specified in the environment variables.
 */
export const PROBE_PORT = Number(process.env.PROBE_PORT ?? 3200)

/**
 * The hostname for the application server.
 * Default is "localhost" if not specified in the environment variables.
 */
export const HOSTNAME = String(process.env.HOSTNAME ?? "localhost")

/**
 * Determines whether the application is running in a Kubernetes environment.
 * This is to support local container testing.
 * Use: docker run --rm -e IS_KUBE=false -p 3000:3000 -p 3200:3200 expressjs-test
 * for predictable probe port.
 * Default is true if not specified in the environment variables.
 */
export const IS_KUBE = process.env.IS_KUBE
    ? process.env.IS_KUBE === "true"
    : true

/**
 * The Keycloak Issuer URL with domain and realm
 */
export const KEYCLOAK_ISSUER_URL = process.env.KEYCLOAK_ISSUER_URL

/**
 * The keycloak client id
 */
export const KEYCLOAK_CLIENT_ID = process.env.KEYCLOAK_CLIENT_ID

/**
 * The keycloak prefix role
 */
export const KEYCLOAK_PREFIX_ROLE = process.env.KEYCLOAK_PREFIX_ROLE
