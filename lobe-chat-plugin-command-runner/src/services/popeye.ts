/**
 * @file popeye.ts
 * @description Service function for interacting with the Popeye API to execute commands.
 * @version 1.0.0
 * @date 2024-06-13
 * @copyright 2024 Translucent Computing Inc
 */

import { RequestData } from '@/type';

/**
 * Sends a POST request to the Popeye API endpoint to execute a Popeye command.
 *
 * @param {RequestData} params - The request data containing Popeye command details.
 * @returns {Promise<string>} - The response text from the Popeye API.
 */
export const fetchPopeye = async (params: RequestData) => {
  // Send a POST request to the /api/popeye endpoint with the provided params.
  const res = await fetch('/api/popeye', {
    body: JSON.stringify(params),
    method: 'POST',
  });

  // Return the response text from the API.
  return res.text();
};
