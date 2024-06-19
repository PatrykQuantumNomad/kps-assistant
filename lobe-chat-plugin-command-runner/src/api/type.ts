/**
 * @file type.ts
 * @description Defines TypeScript interfaces for handling request data and kubectl command results.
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

export enum CommandType {
  kubectl,
  popeye,
  cost,
  helm
}
