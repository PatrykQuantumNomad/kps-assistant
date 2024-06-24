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
    // Log the incoming request
    logger.debug(
      `[RequestID: ${req.requestId}]`
    )

    // Retrieve the security header
    const authHeader = req.headers["x-lobe-chat-auth"];
    if (!authHeader) {
      logger.error(`[RequestID: ${req.requestId}]: Missing security header: x-lobe-chat-auth`)
      throw new ApiError(401, "Missing security header");
    }

    // Validate and decode the token
    if (!process.env.KUBERT_KEYCLOAK_CLIENT) {
      logger.error(`[RequestID: ${req.requestId}]: Client Not provided.`)
      throw new ApiError(401, "Client Not provided.")
    }

    validateAndDecodeToken(authHeader as string, process.env.KUBERT_KEYCLOAK_CLIENT);

    // Parse the request payload
    const { apiName, arguments: args } = req.body
    let parsedArgs;
    try {
      parsedArgs = JSON.parse(args);
    } catch (error) {
      throw new ApiError(400, 'Invalid JSON in arguments');
    }

    // Check for empty parsed arguments
    if (!parsedArgs || Object.keys(parsedArgs).length === 0) {
      throw new ApiError(400, "Missing required command in arguments");
    }

    const { command } = parsedArgs;
    const api = API[apiName as keyof typeof API]

    if (!api) {
      throw new ApiError(400, `Unsupported API name: ${apiName}`)
    }

    const apiURL = process.env[api];

    if (!apiURL) {    
      throw new Error(`Invalid API URL: ${apiURL}`)
    }
  
    // Make the API request
    const apiResponse = await fetchResult(apiURL, {command})

    // Return the API response with appropriate Content-Type header
    res
      .status(200)
      .setHeader("Content-Type", "text/html; charset=utf-8")
    res.send(apiResponse)
  } catch (error) {
    if (error instanceof ApiError) {
      logger.error(`API Error: ${error.message}`)
      res.status(error.status).send({ body: error.message, errorType: error.status })
    } else {
      logger.error("Internal Server Error:", error)
      res.status(500).send({
        body: "Internal Server Error",
        errorType: "PluginGatewayError",
      })
    }
  }
}
