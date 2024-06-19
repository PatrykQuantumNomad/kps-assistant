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

import express, { Request, Response, NextFunction } from "express"
import "dotenv/config"
import cors, { CorsOptions } from "cors"
import path from "path"
import { fileURLToPath } from "url"
import compression from "compression"
import {
  createLightship, ConfigurationInput, Lightship
} from 'lightship';

import gatewayHandler from "./api/gateway.js"
import kubectlHandler from "./api/kubectl.js"
import popeyeHandler from "./api/popeye.js"
import costHandler from "./api/cost.js"
import helmHandler from "./api/helm.js"

import logger from './api/logger.js';

// Configuration variables
const PORT = Number(process.env.PORT?? 3000)
const PROBE_PORT = Number(process.env.PROBE_PORT?? 3200)
const HOSTNAME = String(process.env.HOSTNAME?? "localhost")

// This is to support local container testing
// docker run --rm -e IS_KUBE=false -p 3000:3000 -p 3200:3200 expressjs-test
// for predictable probe port
const IS_KUBE = process.env.IS_KUBE ? process.env.IS_KUBE === 'true' : true;

// Lightship config
const configuration: ConfigurationInput = {
  detectKubernetes: IS_KUBE,
  port: PROBE_PORT
};
const lightship: Lightship = await createLightship(configuration);

// Create Express application
const app = express()

// CORS configuration
const corsOptions: CorsOptions = {
  origin: "*",
  methods: "GET,POST,OPTIONS",
  allowedHeaders:
    "Content-Type, X-Lobe-Chat-Auth, X-Lobe-Plugin-Settings,X-Lobe-Trace",
}

// Middleware setup
app.use(compression()) // compress all responses
app.use(cors(corsOptions)) // Enable CORS with the specified options

// Middleware to handle different content types
app.use((req, res, next) => {
  const contentType = req.headers['content-type'] || '';
  if (contentType.includes('application/json')) {
    express.json()(req, res, next);
  } else if (contentType.includes('text/plain')) {
    express.text()(req, res, (err) => {
      if (err) {
        next(err);
      } else {
        try {
          req.body = JSON.parse(req.body);
          next();
        } catch (parseError) {
          res.status(400).send('Invalid JSON payload');
        }
      }
    });
  } else {
    next();
  }
});
app.use(express.urlencoded({ extended: true })) // Parse URL-encoded request bodies

// Middleware to handle timeouts
app.use((req, res, next) => {
  res.setTimeout(300000, () => {
    logger.error('Request has timed out.');
    res.status(504).send('Request timed out.');
  });
  next();
});

// Welcome endpoint for the root route
app.get("/", (req: Request, res: Response) => {
  res.send("Welcome to the Kubert plugin command runner gateway application!")
})

// Resolve __dirname in ES module
const __filename = fileURLToPath(import.meta.url)
const __dirname = path.dirname(__filename)

// Serve static files from the public directory
app.use(express.static(path.join(__dirname, "..", "public")))

// API endpoints
app.post("/api/gateway", gatewayHandler)
app.post("/api/kubectl", kubectlHandler)
app.post("/api/popeye", popeyeHandler)
app.post("/api/cost", costHandler)
app.post("/api/helm", helmHandler)

// Error handling middleware
app.use((err: Error, req: Request, res: Response, next: NextFunction) => {
  if (process.env.NODE_ENV === "development") {
    logger.error(err)
  }
  res.status(500).send({
    message: err.message,
    stack: process.env.NODE_ENV === "development" ? err.stack : undefined,
  })
})

// Start the server
const server = app.listen(PORT, HOSTNAME, () => {
  logger.info(`Server is listening on port: ${PORT} and hostname: ${HOSTNAME}`);
  // Lightship default state is "SERVER_IS_NOT_READY". Therefore, you must signal
  // that the server is now ready to accept connections.
  lightship.signalReady();

  logger.info(`Probes on  ${JSON.stringify(lightship.server.address())}`)
});

// Set server timeout to 5 minutes (300000 milliseconds)
server.setTimeout(300000);

// Handle server error and shutdown gracefully
server.on('error', () => {
  lightship.shutdown();
});

lightship.registerShutdownHandler(() => {
  logger.info('Probe: Closing server.');
  server.close();  
});

lightship.signalReady();

(async () => {
  // `whenFirstReady` returns a promise that is resolved the first time that
  // the service goes from `SERVER_IS_NOT_READY` to `SERVER_IS_READY` state.
  await lightship.whenFirstReady();
})();

// Handle graceful shutdown
const shutdown = () => {
  logger.info('Received kill signal, shutting down gracefully...');
  server.close(() => {
    logger.info('Closed out remaining connections.');
    process.exit(0);
  });

  // Force close server after 5 seconds
  setTimeout(() => {
    logger.error('Could not close connections in time, forcefully shutting down');
    process.exit(1);
  }, 5000);
};

process.on('SIGTERM', shutdown);
process.on('SIGINT', shutdown);