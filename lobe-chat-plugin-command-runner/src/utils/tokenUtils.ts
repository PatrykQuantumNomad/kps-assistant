
/**
 * @file tokenUtils.ts
 * @description Utility functions for validating and decoding JWT tokens.
 * @version 1.0.0
 * @date 2024-06-23
 * @copyright 2024 Translucent Computing Inc
 */

import jwt from 'jsonwebtoken';
import { ApiError } from './errors.js';
import logger from "./logger.js"

interface DecodedToken {
  accessToken?: string;
  userId?: string;
  exp?: number;
  azp?: string;
}

interface DecodedAccessToken {
  exp?: number;
  azp?: string;
  sub?: string;
}

/**
 * Validates and decodes a JWT token.
 * 
 * This function decodes the provided JWT token, extracts and validates the `accessToken`
 * field, and ensures it is not expired and matches the expected client.
 * 
 * @param {string} token - The JWT token to be validated and decoded.
 * @param {string} expectedClient - The expected client ID (azp) to validate against.
 * @param {string} [requestId] - An optional unique ID for the request for tracking purposes.
 * @param {string} [traceId] - An optional trace ID for the request for debugging purposes.
 * @returns {DecodedAccessToken} The decoded access token. 
 * @throws {ApiError} If the token is invalid, missing required fields, expired, or has an invalid client.
 */
export const validateAndDecodeToken = (token: string, expectedClient: string, requestId?: string, traceId?: string): DecodedAccessToken => {

// Decode the outer JWT token
  const decodedToken = jwt.decode(token) as DecodedToken;
  if (!decodedToken) {
    logger.error(`[RequestID: ${requestId}], [TraceID: ${traceId}], Invalid JWT token`)
    throw new ApiError(401, 'Invalid JWT token');
  }

  // Extract the accessToken field from the outer token
  const { accessToken } = decodedToken;
  if (!accessToken) {
    logger.error(`[RequestID: ${requestId}], [TraceID: ${traceId}], Missing accessToken in JWT token`)
    throw new ApiError(401, 'Missing accessToken in JWT token');
  }

  // Decode the inner accessToken
  const decodedAccessToken = jwt.decode(accessToken) as DecodedAccessToken;
  if (!decodedAccessToken) {
    logger.error(`[RequestID: ${requestId}], [TraceID: ${traceId}], Invalid accessToken in JWT token`)
    throw new ApiError(401, 'Invalid accessToken in JWT token');
  }

  // Validate the expiration time of the accessToken
  if (decodedAccessToken.exp && decodedAccessToken.exp * 1000 < Date.now()) {
    logger.error(`[RequestID: ${requestId}], [TraceID: ${traceId}], Access token is expired`)
    throw new ApiError(401, 'Access token is expired');
  }

  // Validate the client (azp) in the accessToken
  if (decodedAccessToken.azp !== expectedClient) {
    logger.error(`[RequestID: ${requestId}], [TraceID: ${traceId}], Invalid client in accessToken`)
    throw new ApiError(401, 'Invalid client in accessToken');
  }

  return decodedAccessToken;
};
