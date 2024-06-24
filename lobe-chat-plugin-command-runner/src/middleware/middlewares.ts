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
import express from 'express';
import cors, { CorsOptions } from 'cors';
import compression from 'compression';
import helmet from 'helmet';
import { v4 as uuidv4 } from 'uuid';
import logger from '../utils/logger.js';

/**
 * Sets up middlewares for the Express application.
 *
 * @param {express.Application} app - The Express application instance.
 */
export const setupMiddlewares = (app: express.Application) => {
    // CORS configuration
    const corsOptions: CorsOptions = {
        origin: "*",
        methods: "GET,POST,OPTIONS",
        allowedHeaders:
        "Content-Type, X-Lobe-Chat-Auth, X-Lobe-Plugin-Settings,X-Lobe-Trace",
    }
    
    // Middleware setup
    app.use(compression()) // compress all responses
    app.use(helmet()); // set security-related HTTP headers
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
    
    // Middleware to assign a unique request ID
    app.use((req, res, next) => {
        req.requestId = uuidv4();
        res.setHeader('X-Request-Id', req.requestId);
        next();
    });
};