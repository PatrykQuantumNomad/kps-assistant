/**
 * @file fetch.ts
 * @description Provides a function to post a kubectl command to a microservice and return the execution results.
 * @version 1.0.0
 * @date 2024-06-11
 * @copyright 2024 Translucent Computing Inc
 */

import { RequestData, ResponseData } from "../utils/type.js"
import { ApiError } from "../utils/errors.js"
import logger from "../utils/logger.js"

/**
 * @function fetchResult
 * @description Posts the command to a microservice and returns the execution results.
 *
 * @param {string} apiURL - The endpoint used to execute the command.
 * @param {RequestData} command - The command to be executed by the microservice.
 * @param {Record<string, string>} headers - The headers to include in the request.
 * @param {string} [requestId] - An optional unique ID for the request for tracking purposes.
 * @param {string} [traceId] - An optional trace ID for the request for debugging purposes.
 * @returns {Promise<string>} - A promise that resolves to the result of the command execution.
 *
 * @throws {ApiError} Will throw an error if the command type is unsupported, if the request fails, or if the response format is invalid.
 */
const fetchResult = async (
  apiURL: string,
  command: RequestData,
  headers: Record<string, string>,
  requestId?: string, traceId?: string
): Promise<string> => {
  
  if (!apiURL) {    
    logger.error(`[RequestID: ${requestId}], [TraceID: ${traceId}], Invalid API URL: ${apiURL}`)
    throw new ApiError(400,`Invalid API URL: ${apiURL}`)
  }

  // Make the POST request to the microservice
  const response = await fetch(apiURL, {
    body: JSON.stringify(command),
    headers: {
      ...headers,
      "Content-Type": "application/json",
    },
    method: "POST",
  })

  // Check if the request was successful
  if (!response.ok) {
    logger.error(`[RequestID: ${requestId}], [TraceID: ${traceId}], Command request failed with status ${response.status}`)
    throw new ApiError(400,`Command request failed with status ${response.status}`)
  }

  // Parse the response JSON
  const data = await response.json() as ResponseData
  if (!data.result) {
    logger.error(`[RequestID: ${requestId}], [TraceID: ${traceId}], Invalid response format: "result" property is missing`)
    throw new ApiError(400,'Invalid response format: "result" property is missing')
  }

  // Return the result from the response
  return data.result
}

export default fetchResult
