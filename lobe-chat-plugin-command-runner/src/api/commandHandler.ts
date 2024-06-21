/**
 * @file commandHandler.ts
 * @description A generic handler function for handling different types of command requests.
 * Posts the command to a microservice and returns the execution results.
 * @version 1.0.0
 * @date 2024-06-18
 * @copyright 2024
 */

import { Request, Response } from "express"
import fetchResult from "./fetch.js"
import { RequestData, CommandType } from "./type.js"

/**
 * A generic handler function to process different types of commands.
 * @param {CommandType} commandType - The type of command to process.
 * @returns {Function} Express handler function to process the request.
 */
const commandHandler = (commandType: CommandType) => {
  /**
  * Express handler function to process the request.
  * @param {Request} req - The Express request object.
  * @param {Response} res - The Express response object.
  */
  return async (req: Request, res: Response) => {
     // Only allow POST requests
    if (req.method !== "POST") {
      return res
        .status(405)
        .send({ body: "Only allow POST method", errorType: "PluginGatewayError" })
    }

    try {
      // Parse the request body as a RequestData object  
      const command = req.body as RequestData

      // Execute the command using the fetchResult function
      const result = await fetchResult(commandType, command)

      // Return the result as a response
      res.status(200).setHeader("Content-Type", "text/plain").send(result)
    } catch (error) {
      if (error instanceof Error) {
        res
          .status(500)
          .send({ body: error.message, errorType: "PluginGatewayError" })
      } else {
        res.status(500).send({
          body: "An unexpected error occurred",
          errorType: "PluginGatewayError",
        })
      }
    }
  }
}

export default commandHandler
