/**
 * @file utils.ts
 * @description Utility functions for interacting with the kubectl microservice.
 * @version 1.0.0
 * @date 2024-06-04
 * @copyright 2024 Translucent Computing Inc
 */

import { CommandType, RequestData } from '../../type';

const BASE_URL_KUBECTL = 'http://localhost:3000/kubectl';
const BASE_URL_POPEYE = 'http://localhost:3000/popeye';

/**
 * @function fetchResult
 * @description Posts the kubectl command to a microservice and returns the execution results.
 *
 * @param {RequestData} command - The command to be executed by the microservice.
 * @returns {Promise<string>} - A promise that resolves to the result of the command execution.
 *
 * @example
 * const command: RequestData = { command: 'kubectl get pods' };
 * const result = await fetchResult(command);
 * console.log(result);
 */
const fetchResult = async (type: CommandType ,command: RequestData): Promise<string> => {

  let base_url = BASE_URL_KUBECTL;

  if (type === CommandType.popeye) {
    base_url= BASE_URL_POPEYE;
  }

  const res = await fetch(base_url, {
    body: JSON.stringify(command),
    headers: {
      'Content-Type': 'application/json'
    },
    method: 'POST',
  });

  const data = await res.json();
  return data["result"];
};

export default fetchResult;
