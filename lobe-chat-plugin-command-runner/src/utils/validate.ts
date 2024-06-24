/**
 * validate.ts
 *
 * This file defines a validation middleware for the ExpressJS application.
 * It uses express-validator to run validations and handle validation errors.
 *
 * @version 1.0.0
 * @date 2024-06-18
 * @copyright 2024 Translucent Computing Inc
 */
import { Request, Response, NextFunction } from 'express';
import { validationResult } from 'express-validator';

/**
 * Validation middleware for Express applications.
 * Runs the provided validations and sends a 400 response if there are validation errors.
 *
 * @param {Array} validations - An array of validation chains from express-validator.
 * @returns {Function} The middleware function.
 */
export const validate = (validations: any[]) => {
    return async (req: Request, res: Response, next: NextFunction) => {
        await Promise.all(validations.map((validation) => validation.run(req)));
        const errors = validationResult(req);
        if (errors.isEmpty()) {
            return next();
        }
        res.status(400).json({ errors: errors.array() });
    };
};