/**
 * custom.d.ts
 *
 * This file extends the Express Request interface to include a custom property `requestId`.
 * This allows for a unique request ID to be attached to each request for tracking and logging purposes.
 *
 * @version 1.0.0
 * @date 2024-06-18
* @copyright 2024 Translucent Computing Inc
 */

import * as express from 'express';

declare global {
  namespace Express {
    interface Request {
      /**
       * A unique ID assigned to each request for tracking and logging purposes.
       */
      requestId?: string;
    }
  }
}
