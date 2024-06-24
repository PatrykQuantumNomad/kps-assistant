/**
 * @file gateway.ts
 * @description API gateway handler for routing the execution commands based on the request payload.
 * @version 1.0.0
 * @date 2024-06-15
 * @copyright 2024 Translucent Computing Inc
 */

import { Request, Response, } from "express"
import logger from "../utils/logger.js"
import { API } from "../utils/type.js"
import { ApiError } from "../utils/errors.js"
import fetchResult from "./fetch.js"
import { validateAndDecodeToken } from '../utils/tokenUtils.js';

/**
 * API gateway handler for executing commands based on the request payload.
 *
 * @param {Request} req - The Express request object.
 * @param {Response} res - The Express response object.
 */
export default async (req: Request, res: Response) => {
  try {
    // Retrieve the trace header
    const traceHeader = req.headers["x-lobe-trace"];

    // Log the incoming request
    logger.debug(
      `[RequestID: ${req.requestId}], [TraceID]: ${traceHeader}`
    )

    // Retrieve the security header
    const authHeader = req.headers["x-lobe-chat-auth"];
    if (!authHeader) {
      logger.error(`[RequestID: ${req.requestId}],[TraceID]: ${traceHeader}, Missing security header: x-lobe-chat-auth`)
      throw new ApiError(401, "Missing security header");
    }

    // Validate and decode the token
    if (!process.env.KUBERT_KEYCLOAK_CLIENT) {
      logger.error(`[RequestID: ${req.requestId}],[TraceID]: ${traceHeader}, Client Not provided.`)
      throw new ApiError(401, "Client Not provided.")
    }

    validateAndDecodeToken(authHeader as string, process.env.KUBERT_KEYCLOAK_CLIENT);

    // Parse the request payload
    const { apiName, arguments: args } = req.body
    let parsedArgs;
    try {
      parsedArgs = JSON.parse(args);
    } catch (error) {
      throw new ApiError(400, '[RequestID: ${req.requestId}],[TraceID]: ${traceHeader}, Invalid JSON in arguments');
    }

    // Check for empty parsed arguments
    if (!parsedArgs || Object.keys(parsedArgs).length === 0) {
      throw new ApiError(400, "[RequestID: ${req.requestId}],[TraceID]: ${traceHeader}, Missing required command in arguments");
    }

    const { command } = parsedArgs;
    const api = API[apiName as keyof typeof API]

    if (!api) {
      throw new ApiError(400, `[RequestID: ${req.requestId}],[TraceID]: ${traceHeader}, Unsupported API name: ${apiName}`)
    }

    const apiURL = process.env[api];

    if (!apiURL) {    
      throw new Error(`[RequestID: ${req.requestId}],[TraceID]: ${traceHeader}, Invalid API URL: ${apiURL}`)
    }
  
    // Pass the secure headers along with the command
    const secureHeaders = {
      "x-lobe-chat-auth": authHeader,
      "x-lobe-trace": traceHeader
    };

    // Make the API request
    const apiResponse = await fetchResult(apiURL, {command}, secureHeaders)

    // Return the API response with appropriate Content-Type header
    res
      .status(200)
      .setHeader("Content-Type", "text/html; charset=utf-8")
    res.send(apiResponse)
  } catch (error) {
    if (error instanceof ApiError) {
      logger.error(`[RequestID: ${req.requestId}], API Error: ${error.message}`)
      res.status(error.status).send({ body: error.message, errorType: error.status })
    } else {
      logger.error("[RequestID: ${req.requestId}], Internal Server Error:", error)
      res.status(500).send({
        body: "Internal Server Error",
        errorType: "PluginGatewayError",
      })
    }
  }
}
