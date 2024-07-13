/**
 * @file links.ts
 * @description 
 * @version 1.0.0
 * @date 2024-07-13
 * @copyright 2024 Translucent Computing Inc
 */

import { Request, Response } from "express"
import logger from "../utils/logger.js"
import { ApiError } from "../utils/errors.js"
import { validateAndDecodeToken } from "../utils/tokenUtils.js"
import {
    KEYCLOAK_ISSUER_URL,
    KEYCLOAK_CLIENT_ID,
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

        // Validate and decode the token
        await validateAndDecodeToken(
            authHeader,
            KEYCLOAK_ISSUER_URL,
            KEYCLOAK_CLIENT_ID,
            "",
            requestId,
            traceId
        )

        // Return the API response with appropriate Content-Type header
        res.status(200).setHeader("Content-Type", "text/html; charset=utf-8")
        res.send("success")        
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
