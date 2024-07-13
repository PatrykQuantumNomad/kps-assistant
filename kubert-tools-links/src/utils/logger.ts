/**
 * logger.ts
 *
 * This module configures and exports a Winston logger for the application.
 * The logger's level, format, and transport options are set up based on the environment and defaults.
 *
 * @version 1.0.0
 * @date 2024-06-18
 * @copyright 2024 Translucent Computing Inc
 */

import winston from "winston"

// Create and configure the Winston logger
const logger = winston.createLogger({
    // Set the logging level from the environment variable or default to "debug"
    level: process.env.LOG_LEVEL ?? "debug",

    // Format the log messages as JSON
    format: winston.format.combine(
        winston.format.timestamp(),
        winston.format.json()
    ),

    // Send logs to the console
    transports: [new winston.transports.Console()],
})

export default logger
