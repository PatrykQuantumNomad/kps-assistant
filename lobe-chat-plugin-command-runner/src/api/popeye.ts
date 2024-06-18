/**
 * @file popeye.ts
 * @description Plugin API endpoint for handling popeye commands. Posts the command to a microservice and returns the execution results.
 * @version 1.0.0
 * @date 2024-06-04
 * @copyright 2024 Translucent Computing Inc
 */

import { Request, Response } from "express"

import fetchResult from "./fetch.js"
import { RequestData, CommandType } from "./type.js"

export default async (req: Request, res: Response) => {
  // Only allow POST requests
  if (req.method !== "POST") {
    return res
      .status(405)
      .send({ body: "Only allow POST method", errorType: "PluginGatewayError" })
  }

  try {
    // Parse the request body as a RequestData object
    const command = req.body as RequestData

    // Execute the command using the runner function
    const result = await fetchResult(CommandType.popeye, command)

    // Return the result as a response
    res.status(200).setHeader("Content-Type", "text/plain").send(result)
  } catch (error) {
    // Narrow down the type of error to Error
    if (error instanceof Error) {
      // Now TypeScript knows error is an Error, so it's safe to access.message
      res
        .status(500)
        .send({ body: error.message, errorType: "PluginGatewayError" })
    } else {
      // Handle cases where error is not an instance of Error
      res.status(500).send({
        body: "An unexpected error occurred",
        errorType: "PluginGatewayError",
      })
    }
  }
}
