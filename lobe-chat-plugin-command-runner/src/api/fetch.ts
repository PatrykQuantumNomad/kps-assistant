/**
 * @file utils.ts
 * @description Utility functions for interacting with the kubectl microservice.
 * @version 1.0.0
 * @date 2024-06-11
 * @copyright 2024 Translucent Computing Inc
 */

import { CommandType, RequestData, ResponseData } from "./type.js"

const BASE_URL_KUBECTL =
  process.env.BASE_URL_KUBECTL ?? "http://localhost:3000/command/kubectl"
const BASE_URL_POPEYE =
  process.env.BASE_URL_POPEYE ?? "http://localhost:3000/command/popeye"
const BASE_URL_COST =
  process.env.BASE_URL_COST ?? "http://localhost:3000/command/cost"
  const BASE_URL_HELM =
  process.env.BASE_URL_HELM ?? "http://localhost:3000/command/helm"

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
  let baseUrl: string

  // Determine the appropriate base URL based on the command type
  switch (type) {
    case CommandType.popeye: {
      baseUrl = BASE_URL_POPEYE
      break
    }
    case CommandType.kubectl: {
      baseUrl = BASE_URL_KUBECTL
      break
    }
    case CommandType.cost: {
      baseUrl = BASE_URL_COST
      break
    }
    case CommandType.helm: {
      baseUrl = BASE_URL_HELM
      break
    }
    default: {
      // Throw an error if the command type is unsupported
      throw new Error(`Unsupported command type: ${type}`)
    }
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
