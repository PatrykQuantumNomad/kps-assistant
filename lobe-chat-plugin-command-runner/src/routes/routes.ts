/**
 * routes.ts
 *
 * This file defines the routes for the ExpressJS application.
 * It includes a welcome endpoint, middleware to handle non-POST requests,
 * and an API endpoint for handling gateway requests.
 *
 * @version 1.0.0
 * @date 2024-06-18
 * @copyright 2024 Translucent Computing Inc
 */
import express, { Request, Response, NextFunction } from "express"
import { body } from "express-validator"
import gatewayHandler from "../api/gateway.js"
import { validate } from "../utils/validate.js"
import { Registry } from "prom-client"

/**
 * Sets up the routes for the Express application.
 *
 * @param {express.Application} app - The Express application instance.
 * @param {Registry} registry - The Prometheus client registry
 */
export const setupRoutes = (app: express.Application, registry: Registry) => {
    // Welcome endpoint for the root route
    app.get("/", (req: Request, res: Response) => {
        res.send(
            "Welcome to the Kubert plugin command runner gateway application!"
        )
    })

    // Middleware to handle non-POST requests for /api/gateway
    app.all(
        "/api/gateway",
        (req: Request, res: Response, next: NextFunction) => {
            if (req.method !== "POST") {
                res.status(405).send({
                    body: "[gateway] only allow POST method",
                    errorType: "PluginGatewayError",
                })
            } else {
                next()
            }
        }
    )

    // API endpoint for handling gateway requests
    app.post(
        "/api/gateway",
        validate([
            body("apiName").isString().withMessage("API name must be a string"),
            body("arguments")
                .isString()
                .withMessage("Arguments must be a valid JSON string"),
        ]),
        gatewayHandler
    )

    // Metrics endpoint
    app.get("/metrics", async (req, res) => {
        res.set("Content-Type", registry.contentType)
        res.end(await registry.metrics())
    })
}
