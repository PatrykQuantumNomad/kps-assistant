/**
 * @file utils.ts
 * @description Utility functions for interacting with the kubectl microservice.
 * @version 1.0.0
 * @date 2024-06-11
 * @copyright 2024 Translucent Computing Inc
 */

import { CommandType, RequestData, ResponseData } from "./type.js"

/**
 * Function to get an environment variable or throw an error if it is not set.
 * @param {string} varName - The name of the environment variable.
 * @returns {string} - The value of the environment variable.
 * @throws Will throw an error if the environment variable is not set.
 */
const getEnvVar = (varName: string): string => {
  const value = process.env[varName]
  if (!value) {
    throw new Error(`Environment variable ${varName} is not set`)
  }
  return value
}

// Define the base URLs using Kubernetes service names in a mapping object
// eslint-disable-next-line no-unused-vars
const BASE_URLS: { [_ in CommandType]: string } = {
  [CommandType.kubectl]: getEnvVar('BASE_URL_KUBECTL'),
  [CommandType.popeye]: getEnvVar('BASE_URL_POPEYE'),
  [CommandType.cost]: getEnvVar('BASE_URL_COST'),
  [CommandType.helm]: getEnvVar('BASE_URL_HELM')
}

/**
 * @function fetchResult
 * @description Posts the kubectl command to a microservice and returns the execution results.
 *
 * @param {CommandType} type - The type of command to be executed, either kubectl or popeye.
 * @param {RequestData} command - The command to be executed by the microservice.
 * @returns {Promise<string>} - A promise that resolves to the result of the command execution.
 *
 * @throws Will throw an error if the command type is unsupported, if the request fails, or if the response format is invalid.
 *
 * @example
 * const command: RequestData = { command: 'kubectl get pods' };
 * const result = await fetchResult(command);
 * console.log(result);
 */
const fetchResult = async (
  type: CommandType,
  command: RequestData
): Promise<string> => {
  
  // Determine the appropriate base URL based on the command type using the mapping object
  const baseUrl = BASE_URLS[type]
  if (!baseUrl) {
    // Throw an error if the command type is unsupported
    throw new Error(`Unsupported command type: ${type}`)
  }

  // Make the POST request to the microservice
  const response = await fetch(baseUrl, {
    body: JSON.stringify(command),
    headers: {
      "Content-Type": "application/json",
    },
    method: "POST",
  })

  // Check if the request was successful
  if (!response.ok) {
    throw new Error(`Kubectl request failed with status ${response.status}`)
  }

  // Parse the response JSON
  const data = await response.json() as ResponseData
  if (!data.result) {
    throw new Error('Invalid response format: "result" property is missing')
  }

  // Return the result from the response
  return data.result
}

export default fetchResult
