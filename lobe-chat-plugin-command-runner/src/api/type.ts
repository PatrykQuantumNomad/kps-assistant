/**
 * @file type.ts
 * @description Defines TypeScript interfaces and enums for handling request data and kubectl command results.
 * @version 1.0.0
 * @date 2024-06-04
 * @copyright 2024 Translucent Computing Inc
 */

/**
 * @interface RequestData
 * @description Represents the structure of a request kubectl command.
 *
 * @property {string} command - A string representing the command to be executed.
 */
export interface RequestData {
  command: string
}

/**
 * @interface ResponseData
 * @description Represents the structure of the response data from a kubectl command execution.
 *
 * @property {string} result - A string containing the result of the command execution.
 */
export interface ResponseData {
  result: string;
}

/**
 * @interface KubectlResults
 * @description Represents the structure of the results from a kubectl command.
 *
 * @property {string} [content] - An optional string containing the command's output content.
 * @property {any} [error] - An optional field for any errors that occurred during command execution.
 * @property {string} [stderr] - An optional string for capturing standard error output.
 */
export interface KubectlResults {
  content?: string
  error?: any
  stderr?: string
}

/**
 * @enum API
 * @description Enumerates the different API endpoints for executing various commands.
 *
 * @property {string} executeKubectl - The base URL for executing kubectl commands.
 * @property {string} executePopeye - The base URL for executing Popeye commands.
 * @property {string} executeCost - The base URL for executing cost-related commands.
 * @property {string} executeHelm - The base URL for executing Helm commands.
 */
export enum API {
  executeKubectl = 'BASE_URL_KUBECTL',
  executePopeye  = 'BASE_URL_POPEYE',
  executeCost    = 'BASE_URL_COST',
  executeHelm    = 'BASE_URL_HELM'
}

/**
 * @class ApiError
 * @extends Error
 * @description Custom error class for handling API errors.
 *
 * @property {number} status - The HTTP status code associated with the error.
 * @property {boolean} success - A boolean indicating the success status of the API request.
 * @property {any} [details] - An optional field for any additional details about the error.
 */
export class ApiError extends Error {
  status: number
  success: boolean
  details?: any;

  constructor(status: number, message: string, success: boolean = false,  details?: any) {
    super(message)
    this.status = status
    this.success = success
    this.details = details;
  }
}
