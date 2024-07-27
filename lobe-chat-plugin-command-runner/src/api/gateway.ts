/**
 * @file gateway.ts
 * @description API gateway handler for routing the execution commands based on the request payload.
 * @version 1.0.0
 * @date 2024-06-15
 * @copyright 2024 Translucent Computing Inc
 */

import { Request, Response } from "express"
import logger from "../utils/logger.js"
import { API } from "../utils/type.js"
import { ApiError } from "../utils/errors.js"
import fetchResult from "./fetch.js"
import { validateAndDecodeToken } from "../utils/tokenUtils.js"
import {
    KEYCLOAK_ISSUER_URL,
    KEYCLOAK_CLIENT_ID,
    KEYCLOAK_PREFIX_ROLE,
    getApiUrl,
    SSO_ENABLED,
} from "../config.js"

/**
 * API gateway handler for executing commands based on the request payload.
 *
 * @param {Request} req - The Express request object.
 * @param {Response} res - The Express response object.
 */
export default async (req: Request, res: Response) => {
    try {
        // Retrieve the traceId for logging
        const traceId = req.headers["x-lobe-trace"] ?? ""
        // Get request id for logging
        const requestId = req.requestId

        // Log the incoming request
        logger.debug(`[RequestId: ${requestId}], [TraceId: ${traceId}]`)

        if (SSO_ENABLED) {
            // Retrieve the security header
            const authHeader = req.headers["x-lobe-chat-auth"] ?? ""
            if (!authHeader) {
                logger.error(
                    `[RequestId: ${requestId}], [TraceId: ${traceId}], Missing security header: x-lobe-chat-auth`
                )
                throw new ApiError(401, "Missing security header")
            }

            if (!KEYCLOAK_CLIENT_ID) {
                logger.error(
                    `[RequestId: ${requestId}], [TraceId: ${traceId}], Client Id Not provided.`
                )
                throw new ApiError(401, "Client Id not provided.")
            }

            if (!KEYCLOAK_ISSUER_URL) {
                logger.error(
                    `[RequestId: ${requestId}], [TraceId: ${traceId}], Token issuer Not provided.`
                )
                throw new ApiError(401, "Token issuer Not provided.")
            }

            if (!KEYCLOAK_PREFIX_ROLE) {
                logger.error(
                    `[RequestId: ${requestId}], [TraceId: ${traceId}], Role prefix Not provided.`
                )
                throw new ApiError(401, "Role prefix Not provided.")
            }

            // Validate and decode the token
            await validateAndDecodeToken(
                authHeader,
                KEYCLOAK_ISSUER_URL,
                KEYCLOAK_CLIENT_ID,
                KEYCLOAK_PREFIX_ROLE,
                requestId,
                traceId
            )
        }

        // Parse the request payload
        const { apiName, arguments: args } = req.body
        let parsedArgs
        try {
            parsedArgs = JSON.parse(args)
        } catch (error) {
            throw new ApiError(
                400,
                `[RequestId: ${requestId}], [TraceId: ${traceId}], Invalid JSON in arguments`
            )
        }

        // Check for empty parsed arguments
        if (!parsedArgs || Object.keys(parsedArgs).length === 0) {
            throw new ApiError(
                400,
                `[RequestId: ${requestId}], [TraceId: ${traceId}], Missing required command in arguments`
            )
        }

        const api = API[apiName as keyof typeof API]

        if (!api) {
            throw new ApiError(
                400,
                `[RequestId: ${requestId}], [TraceId: ${traceId}], Unsupported API name: ${apiName}`
            )
        }

        const apiURL = getApiUrl(apiName)

        if (!apiURL) {
            throw new Error(
                `[RequestId: ${requestId}], [TraceId: ${traceId}], Invalid API URL: ${apiURL}`
            )
        }

        // Pass the secure headers along with the command
        const secureHeaders = {
            "x-lobe-chat-auth": req.headers["x-lobe-chat-auth"] ?? "",
            "x-lobe-trace": traceId,
        }

        // Make the API request
        const apiResponse = await fetchResult(
            apiURL,
            parsedArgs,
            secureHeaders,
            requestId,
            traceId
        )

        // Return the API response with appropriate Content-Type header
        res.status(200).setHeader("Content-Type", "text/html; charset=utf-8")
        res.send(apiResponse)
    } catch (error) {
        if (error instanceof ApiError) {
            logger.error(
                `[RequestId: ${req.requestId}], API Error: ${error.message}`
            )
            res.status(error.status).send({
                body: error.message,
                errorType: error.status,
            })
        } else {
            logger.error(
                `[RequestId: ${req.requestId}], Internal Server Error:", ${error}`
            )
            res.status(500).send({
                body: "Internal Server Error",
                errorType: "PluginGatewayError",
            })
        }
    }
}
