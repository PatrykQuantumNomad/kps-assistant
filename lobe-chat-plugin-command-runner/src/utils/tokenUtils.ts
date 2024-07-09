/**
 * @file tokenUtils.ts
 * @description Utility functions for validating and decoding JWT tokens.
 * @version 1.0.0
 * @date 2024-06-23
 * @copyright 2024 Translucent Computing Inc
 */

import jwt, { JwtHeader } from "jsonwebtoken"
import { ApiError } from "./errors.js"
import logger from "./logger.js"
import jwksClient, { JwksClient } from "jwks-rsa"

interface DecodedToken {
    accessToken?: string
    userId?: string
    exp?: number
    azp?: string
}

interface ResourceAccess {
    [key: string]: {
        roles: string[]
    }
}

interface DecodedAccessToken {
    exp: number
    azp: string
    sub: string
    realm_access: {
        roles: string[]
    }
    resource_access: ResourceAccess
}

interface KeycloakTokenResponse {
    access_token: string
}

/**
 * Retrieves the signing key for verifying JWT tokens.
 *
 * This function is used to retrieve the public signing key from the JWKS endpoint
 * based on the Key ID (kid) found in the JWT token header. It is used by the
 * jsonwebtoken library to verify the signature of the token.
 *
 * @param {JwtHeader} header - The decoded header of the JWT token.
 * @param {(error: Error | null, signingKey?: string) => void} callback - The callback function to pass the signing key.
 * @param {JwksClient} client - The JWKS client to use for retrieving the signing key.
 */
function getKey(
    header: JwtHeader,
    callback: (error: Error | null, signingKey?: string) => void,
    client: JwksClient
): void {
    // Retrieve the signing key from the JWKS endpoint using the Key ID (kid)
    client.getSigningKey(header.kid, function (err, key) {
        if (err) {
            return callback(err)
        }

        // Ensure the key is defined before calling getPublicKey()
        if (!key) {
            return callback(new Error("Signing key not found"))
        }

        // Get the public key from the key object
        const signingKey = key.getPublicKey()

        // Pass the signing key to the callback function
        callback(null, signingKey)
    })
}

/**
 * Validates and decodes a JWT token.
 *
 * This function decodes the provided JWT token, extracts and validates the `accessToken`
 * field, and ensures it is not expired and matches the expected client.
 *
 * @param {string} token - The JWT token to be validated and decoded.
 * @param {string} issuerUrl - The token issuer URL.
 * @param {string} clientId - Issuer client id.
 * @param {string} requiredRolesPrefix - The prefix required roles to access the resource.
 * @param {string} [requestId] - An optional unique ID for the request for tracking purposes.
 * @param {string} [traceId] - An optional trace ID for the request for debugging purposes.
 * @returns {Promise<DecodedAccessToken>} The decoded access token.
 * @throws {ApiError} If the token is invalid, missing required fields, expired, or has an invalid client.
 */
export const validateAndDecodeToken = async (
    token: string,
    issuerUrl: string,
    clientId: string,
    requiredRolesPrefix: string,
    requestId?: string,
    traceId?: string
): Promise<DecodedAccessToken> => {
    // Initialize the JWKS client with the Keycloak issuer URL
    const client = jwksClient({
        jwksUri: `${issuerUrl}/protocol/openid-connect/certs`,
    })

    // Decode the outer JWT token
    const decodedToken = jwt.decode(token) as DecodedToken
    if (!decodedToken) {
        logger.error(
            `[RequestId: ${requestId}], [TraceId: ${traceId}], Invalid JWT token`
        )
        throw new ApiError(401, "Invalid JWT token")
    }

    // Extract the accessToken field from the outer token
    const { accessToken } = decodedToken
    if (!accessToken) {
        logger.error(
            `[RequestId: ${requestId}], [TraceId: ${traceId}], Missing accessToken in JWT token`
        )
        throw new ApiError(401, "Missing accessToken in JWT token")
    }

    // Validate the inner accessToken using JWKS
    try {
        const decodedAccessToken = await new Promise<DecodedAccessToken>(
            (resolve, reject) => {
                jwt.verify(
                    accessToken,
                    (header, callback) => getKey(header, callback, client),
                    {
                        algorithms: ["RS256"],
                        issuer: issuerUrl,
                        maxAge: "1h",
                    },
                    (err, decoded) => {
                        if (err) {
                            return reject(
                                new ApiError(401, "Invalid Access Token")
                            )
                        }
                        resolve(decoded as DecodedAccessToken)
                    }
                )
            }
        )

        // Validate the client (azp) in the accessToken
        if (decodedAccessToken.azp !== clientId) {
            logger.error(
                `[RequestId: ${requestId}], [TraceId: ${traceId}], Invalid client in accessToken`
            )
            throw new ApiError(401, "Invalid client in accessToken")
        }

        // Role-Based Access Control
        const roles = decodedAccessToken.resource_access[clientId]?.roles || []
        if (!roles.some((role) => role.startsWith(requiredRolesPrefix))) {
            logger.error(
                `[RequestId: ${requestId}], [TraceId: ${traceId}], Insufficient permissions`
            )
            throw new ApiError(403, "Insufficient permissions")
        }

        return decodedAccessToken
    } catch (error) {
        if (error instanceof ApiError) {
            logger.error(
                `[RequestId: ${requestId}], [TraceId: ${traceId}], ${error.message}`
            )
        } else {
            logger.error(
                `[RequestId: ${requestId}], [TraceId: ${traceId}], ${error}`
            )
        }
        throw error
    }
}
