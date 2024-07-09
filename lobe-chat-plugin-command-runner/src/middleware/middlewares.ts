/**
 * middlewares.ts
 *
 * This file sets up and configures middlewares for the ExpressJS application.
 * It includes configurations for CORS, compression, security headers, content type handling,
 * request timeouts, and request ID assignment.
 *
 * @version 1.0.0
 * @date 2024-06-18
 * @copyright 2024 Translucent Computing Inc
 */
import express from "express"
import cors, { CorsOptions } from "cors"
import compression from "compression"
import helmet from "helmet"
import { v4 as uuidv4 } from "uuid"
import logger from "../utils/logger.js"
import client, { Registry } from "prom-client"

/**
 * Sets up middlewares for the Express application.
 *
 * @param {express.Application} app - The Express application instance.
 * @param {Registry} registry - The Prometheus client registry
 */
export const setupMiddlewares = (
    app: express.Application,
    registry: Registry
) => {
    // CORS configuration
    const corsOptions: CorsOptions = {
        origin: "*",
        methods: "GET,POST,OPTIONS",
        allowedHeaders:
            "Content-Type, X-Lobe-Chat-Auth, X-Lobe-Plugin-Settings,X-Lobe-Trace",
    }

    // Define custom metrics
    const httpRequestDurationSeconds = new client.Histogram({
        name: "http_request_duration_seconds",
        help: "Duration of HTTP requests in seconds",
        labelNames: ["method", "route", "code"],
        buckets: [0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10],
    })

    registry.registerMetric(httpRequestDurationSeconds)

    const requestCount = new client.Counter({
        name: "http_requests_total",
        help: "Total number of HTTP requests",
        labelNames: ["method", "route", "code"],
    })
    registry.registerMetric(requestCount)

    const errorCount = new client.Counter({
        name: "http_errors_total",
        help: "Total number of HTTP errors",
        labelNames: ["method", "route", "code"],
    })
    registry.registerMetric(errorCount)

    const requestSizeHistogram = new client.Histogram({
        name: "http_request_size_bytes",
        help: "Size of HTTP requests in bytes",
        labelNames: ["method", "route"],
        buckets: [50, 100, 500, 1000, 2000, 5000, 10000],
    })
    registry.registerMetric(requestSizeHistogram)

    const responseSizeHistogram = new client.Histogram({
        name: "http_response_size_bytes",
        help: "Size of HTTP responses in bytes",
        labelNames: ["method", "route"],
        buckets: [50, 100, 500, 1000, 2000, 5000, 10000],
    })
    registry.registerMetric(responseSizeHistogram)

    // Middleware setup
    app.use(compression()) // compress all responses
    app.use(helmet()) // set security-related HTTP headers
    app.use(cors(corsOptions)) // Enable CORS with the specified options

    app.use((req, res, next) => {
        const end = httpRequestDurationSeconds.startTimer()

        // Determine the route or fallback to path
        const route = req.route ? req.route.path : req.path

        // Request count
        requestCount.inc({
            method: req.method,
            route: route,
            code: res.statusCode,
        })

        // Measure request size
        const requestSize = parseInt(req.headers["content-length"] ?? "0", 10)
        requestSizeHistogram.observe(
            { method: req.method, route: route },
            requestSize
        )

        res.on("finish", () => {
            // Request time
            end({ method: req.method, route: route, code: res.statusCode })

            // Error count
            if (res.statusCode >= 400) {
                errorCount.inc({
                    method: req.method,
                    route: route,
                    code: res.statusCode,
                })
            }
            // Measure response size
            const contentLength = res.getHeader("content-length")
            const responseSize = parseInt(
                contentLength === undefined || Array.isArray(contentLength)
                    ? "0"
                    : String(contentLength),
                10
            )
            responseSizeHistogram.observe(
                { method: req.method, route: route },
                responseSize
            )
        })

        next()
    })

    // Middleware to handle different content types
    app.use((req, res, next) => {
        const contentType = req.headers["content-type"] || ""
        if (contentType.includes("application/json")) {
            express.json()(req, res, next)
        } else if (contentType.includes("text/plain")) {
            express.text()(req, res, (err) => {
                if (err) {
                    next(err)
                } else {
                    try {
                        req.body = JSON.parse(req.body)
                        next()
                    } catch (parseError) {
                        res.status(400).send("Invalid JSON payload")
                    }
                }
            })
        } else {
            next()
        }
    })

    app.use(express.urlencoded({ extended: true })) // Parse URL-encoded request bodies

    // Middleware to handle timeouts
    app.use((req, res, next) => {
        res.setTimeout(300000, () => {
            logger.error("Request has timed out.")
            res.status(504).send("Request timed out.")
        })
        next()
    })

    // Middleware to assign a unique request ID
    app.use((req, res, next) => {
        req.requestId = uuidv4()
        res.setHeader("X-Request-Id", req.requestId)
        next()
    })
}
