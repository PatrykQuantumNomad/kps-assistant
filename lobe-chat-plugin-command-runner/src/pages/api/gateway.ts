/**
 * @file gateway.ts
 * @description API gateway handler for executing kubectl and popeye commands based on the request payload.
 * @version 1.0.0
 * @date 2024-06-15
 * @copyright 2024 Translucent Computing Inc
 *
 * This file provides a handler for the API gateway that routes requests to the appropriate internal API based on the
 * provided apiName. It supports development mode handling and robust error handling, including custom error responses.
 */

import { NextApiRequest, NextApiResponse } from 'next';
import {
  PluginErrorType,
  getPluginErrorStatus,
} from '@lobehub/chat-plugin-sdk';
import logger from "../../services/logger";

// Custom error class for handling API errors
class ApiError extends Error {
  status: number;
  success: boolean;

  constructor(status: number, message: string, success: boolean = false) {
    super(message);
    this.status = status;
    this.success = success;
  }
}

export const config = {
  api: {
    bodyParser: true, // Enable body parsing
  },
};

export default async (req: NextApiRequest, res: NextApiResponse) => {
  // Handle preflight request
  if (req.method === 'OPTIONS') {
    // Set CORS headers
    res.setHeader('Access-Control-Allow-Origin', '*'); // This would be set on the ingress
    res.setHeader('Access-Control-Allow-Methods', 'GET,POST,OPTIONS');
    res.setHeader('Access-Control-Allow-Headers', 'Content-Type, X-Lobe-Chat-Auth, X-Lobe-Plugin-Settings,X-Lobe-Trace');

    res.setHeader('Content-Length', '0').status(200).end();
    return;
  }

  try {
    // Log the incoming request
    logger.debug(`Incoming ${req.method} request to ${req.url} with header: ${JSON.stringify(req.headers)}, body: ${JSON.stringify(req.body)}`);

    // Only allow POST requests
    if (req.method !== 'POST') {
      logger.warn(`[gateway] only allow POST method`);
      return res.status(PluginErrorType.MethodNotAllowed).send({ body: '[gateway] only allow POST method', errorType: PluginErrorType.PluginGatewayError});
    }


    // Ensure the body is parsed correctly, whether it's a string or an object
    const requestBody = typeof req.body === 'string' ? JSON.parse(req.body) : req.body;

    // Parse the request payload
    const { apiName, arguments: args, manifest } = requestBody;
    const { command } = JSON.parse(args);

    // Determine the API endpoint based on apiName from the manifest
    const apiConfig = manifest.api.find((api: { name: string }) => api.name === apiName);
    if (!apiConfig) {
      logger.error(`Invalid apiName: ${apiName}`);
      res.status(getPluginErrorStatus(PluginErrorType.PluginManifestInvalid)).send({ body: 'Invalid apiName' });
    }

    const apiUrl = apiConfig.url; // Use the full URL directly from the manifest

    // Make the API request
    const apiResponse = await fetch(apiUrl, {
      body: JSON.stringify({ command }),
      headers: { 'Content-Type': 'application/json' },
      method: 'POST',
    });

    // Check if the API response is ok (status in the range 200-299)
    if (!apiResponse.ok) {
      const errorMessage = await apiResponse.text();
      logger.error(`API request failed with status ${apiResponse.status}: ${errorMessage}`);
      throw new ApiError(apiResponse.status, errorMessage);
    }

    // Handle different response types based on the Content-Type header
    const contentType = apiResponse.headers.get('Content-Type');
    let responseBody;

    if (contentType?.includes('application/json')) {
      responseBody = await apiResponse.json();
    } else if (contentType?.includes('text')) {
      responseBody = await apiResponse.text();
    } else {
      responseBody = await apiResponse.arrayBuffer();
    }

    // Return the API response with appropriate Content-Type header
    res.status(apiResponse.status).setHeader('Content-Type', contentType ?? 'application/octet-stream');
    res.send(responseBody);

  } catch (error) {
    if (error instanceof ApiError) {
      logger.error(`API Error: ${error.message}`);
      res.status(error.status).send({ body: error.message, errorType: PluginErrorType.InternalServerError });
    } else {
      logger.error('Internal Server Error:', error);
      res.status(PluginErrorType.InternalServerError).send({ body: 'Internal Server Error', errorType: PluginErrorType.PluginGatewayError });
    }
  }
};
