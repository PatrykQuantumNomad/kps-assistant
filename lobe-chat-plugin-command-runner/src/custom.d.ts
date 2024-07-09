/**
 * custom.d.ts
 *
 * This file extends the Express Request interface to include a custom property `requestId`.
 * This allows for a unique request ID to be attached to each request for tracking and logging purposes.
 * Additionally, it augments the HTTP IncomingHttpHeaders interface to include custom headers `x-lobe-trace` and `x-lobe-chat-auth`.
 *
 * @version 1.0.0
 * @date 2024-06-18
 * @copyright 2024 Translucent Computing Inc
 */
import "http"

export {}

declare global {
    namespace Express {
        interface Request {
            /**
             * A unique ID assigned to each request for tracking and logging purposes.
             */
            requestId?: string
        }
    }
}

declare module "http" {
    interface IncomingHttpHeaders {
        /**
         * Custom header for trace ID.
         * @type {string | undefined}
         */
        "x-lobe-trace"?: string

        /**
         * Custom header for authentication token.
         * @type {string | undefined}
         */
        "x-lobe-chat-auth"?: string
    }
}
