/**
 * server.ts
 *
 * This is the main server file for the ExpressJS application.
 * It configures middleware, sets up API endpoints, and handles errors.
 *
 * @version 1.0.0
 * @date 2024-06-18
 * @copyright 2024 Translucent Computing Inc
 */

import express from "express"
import { setupMiddlewares } from "./middleware/middlewares.js"
import { setupRoutes } from "./routes/routes.js"
import { errorHandler } from "./utils/errorHandler.js"
import { createLightship, ConfigurationInput, Lightship } from "lightship"
import { PORT, PROBE_PORT, HOSTNAME, IS_KUBE } from "./config.js"
import path from "path"
import logger from "./utils/logger.js"
import client from "prom-client"
import dotenv from "dotenv"

// Load environment variables from .env file, where available
dotenv.config()

// Create a Registry to register the metrics
const register = new client.Registry()

// Add a default metrics collection
client.collectDefaultMetrics({ register })

// Create Express application
const app = express()

// Set up middlewares
setupMiddlewares(app, register)

// Serve static files from the public directory
const __dirname = new URL(".", import.meta.url).pathname
app.use(express.static(path.join(__dirname, "..", "public")))

// Set up routes
setupRoutes(app, register)

// Error handling middleware
app.use(errorHandler)

/**
 * Initializes and starts the Express server with Lightship for Kubernetes readiness and liveness probes.
 */
const initializeServer = async () => {
    // Lightship config
    const configuration: ConfigurationInput = {
        detectKubernetes: IS_KUBE,
        port: PROBE_PORT,
    }
    const lightship: Lightship = await createLightship(configuration)

    // Start the server
    const server = app.listen(PORT, HOSTNAME, () => {
        logger.info(
            `Server is listening on port: ${PORT} and hostname: ${HOSTNAME}`
        )
        // Lightship default state is "SERVER_IS_NOT_READY". Therefore, you must signal
        // that the server is now ready to accept connections.
        lightship.signalReady()

        logger.info(`Probes on  ${JSON.stringify(lightship.server.address())}`)
    })

    // Set server timeout to 5 minutes (300000 milliseconds)
    server.setTimeout(300000)

    // Handle server error and shutdown gracefully
    server.on("error", () => {
        lightship.shutdown()
    })

    lightship.registerShutdownHandler(() => {
        logger.info("Probe: Closing server.")
        server.close()
    })

    lightship.signalReady()

    await lightship.whenFirstReady()

    // Handle graceful shutdown
    const shutdown = () => {
        logger.info("Received kill signal, shutting down gracefully...")
        server.close(() => {
            logger.info("Closed out remaining connections.")
            process.exit(0)
        })

        // Force close server after 5 seconds
        setTimeout(() => {
            logger.error(
                "Could not close connections in time, forcefully shutting down"
            )
            process.exit(1)
        }, 5000)
    }

    process.on("SIGTERM", shutdown)
    process.on("SIGINT", shutdown)
}

initializeServer().catch((error) => {
    logger.error("Failed to initialize server:", error)
    process.exit(1)
})

export default app
