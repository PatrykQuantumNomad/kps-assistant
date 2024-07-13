/**
 * errorHandler.ts
 *
 * This file defines the error handling middleware for the ExpressJS application.
 * It logs errors and sends appropriate responses based on the environment.
 *
 * @version 1.0.0
 * @date 2024-06-18
 * @copyright 2024 Translucent Computing Inc
 */
import { Request, Response, NextFunction } from "express"
import logger from "./logger.js"

/**
 * Error handling middleware for the ExpressJS application.
 * Logs errors and sends appropriate responses based on the environment.
 *
 * @param {Error} err - The error object.
 * @param {Request} req - The Express request object.
 * @param {Response} res - The Express response object.
 * @param {NextFunction} next - The next middleware function.
 */
export const errorHandler = (
    err: Error,
    req: Request,
    res: Response,
    next: NextFunction
) => {
    // Log the error only in development environment
    if (process.env.NODE_ENV === "development") {
        logger.error(err)
    }
    // Determine the appropriate status code
    const statusCode = res.statusCode !== 200 ? res.statusCode : 500

    // Set the response status code and send the error response
    res.status(statusCode).send({
        message: err.message,
        stack: process.env.NODE_ENV === "development" ? err.stack : undefined,
    })
}
