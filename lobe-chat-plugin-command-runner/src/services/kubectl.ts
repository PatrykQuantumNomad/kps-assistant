/**
 * @file kubectl.ts
 * @description Service function for interacting with the kubectl API to execute commands.
 * @version 1.0.0
 * @date 2024-06-13
 * @copyright 2024 Translucent Computing Inc
 */

import { RequestData } from '@/type';

/**
 * Sends a POST request to the kubectl API endpoint to execute a kubectl command.
 *
 * @param {RequestData} params - The request data containing kubectl command details.
 * @returns {Promise<string>} - The response text from the kubectl API.
 */
export const fetchKubectl = async (params: RequestData) => {
  // Send a POST request to the /api/kubectl endpoint with the provided params.
  const res = await fetch('/api/kubectl', {
    body: JSON.stringify(params),
    method: 'POST',
  });

  // Return the response text from the API.
  return res.text();
};
