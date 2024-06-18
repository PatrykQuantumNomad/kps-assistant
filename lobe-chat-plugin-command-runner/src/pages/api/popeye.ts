/**
 * @file popeye.ts
 * @description Plugin API endpoint for handling popeye commands. Posts the command to a microservice and returns the execution results.
 * @version 1.0.0
 * @date 2024-06-04
 * @copyright 2024 Translucent Computing Inc
 */

import {
  PluginErrorType,
} from '@lobehub/chat-plugin-sdk';

import { NextApiRequest, NextApiResponse } from 'next';

import fetchResult from '../../services/utils';
import { RequestData, CommandType } from '../../type';

// Configuration for Next.js API route
export const config = {
  api: {
    bodyParser: true, // Enable body parsing
  },
};

export default async (req: NextApiRequest, res: NextApiResponse) => {
  // Only allow POST requests
  if (req.method !== 'POST') {
    return res.status(PluginErrorType.MethodNotAllowed).send({ body: 'Only allow POST method', errorType: PluginErrorType.PluginGatewayError});
  }

  try {
    // Parse the request body as a RequestData object
    const command = req.body as RequestData;

    // Execute the command using the runner function
    const result = await fetchResult(CommandType.popeye, command);

     // Return the result as a response
    res.status(200).setHeader('Content-Type', 'text/plain').send(result);
  } catch (error) {
    // Narrow down the type of error to Error
    if (error instanceof Error) {
      // Now TypeScript knows error is an Error, so it's safe to access.message
      res.status(PluginErrorType.InternalServerError).send({ body: error.message, errorType: PluginErrorType.PluginGatewayError });
    } else {
        // Handle cases where error is not an instance of Error
        res.status(PluginErrorType.InternalServerError).send({ body: 'An unexpected error occurred', errorType: PluginErrorType.PluginGatewayError });
    }
  }
};
