/**
 * @file errors.ts
 * @description Custom error classes for handling API errors.
 * @version 1.0.0
 * @date 2024-06-18
 * @copyright 2024 Translucent Computing Inc
 */

/**
 * @class ApiError
 * @extends Error
 * @description Custom error class for handling API errors.
 *
 * @property {number} status - The HTTP status code associated with the error.
 * @property {boolean} success - A boolean indicating the success status of the API request.
 * @property {any} [details] - An optional field for any additional details about the error.
 */
export class ApiError extends Error {
    status: number
    success: boolean
    details?: any

    constructor(
        status: number,
        message: string,
        success: boolean = false,
        details?: any
    ) {
        super(message)
        this.status = status
        this.success = success
        this.details = details
    }
}
