/**
 * @file kubectl.ts
 * @description Plugin API endpoint for handling kubectl commands. Posts the command to a microservice and returns the execution results.
 * @version 1.0.0
 * @date 2024-06-04
 * @copyright 2024 Translucent Computing Inc
 */

import {
  PluginErrorType,
  createErrorResponse,
} from '@lobehub/chat-plugin-sdk';

import runner from './utils';
import { RequestData, CommandType } from '../../type';

export const config = {
  runtime: 'edge',
};

export default async (req: Request) => {

  // Only allow POST requests
  if (req.method !== 'POST') {
    return createErrorResponse(PluginErrorType.MethodNotAllowed);
  }

  try {
    // Parse the request body as a RequestData object
    const command = (await req.json()) as RequestData;

    // Execute the command using the runner function
    const result = await runner(CommandType.kubectl, command);

    // Return the result as a response
    return new Response(result);
  } catch (error) {
    // Handle any errors that occur during command execution
    return createErrorResponse(PluginErrorType.PluginServerError, error as object);
  }
};
