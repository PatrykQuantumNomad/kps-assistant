import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"
import fetchResult from "../../src/api/fetch"
import { ApiError } from "../../src/utils/errors"

describe("fetchResult", () => {
    const validApiURL = "http://mock-service"
    const validCommand = { command: "kubectl get pods" }
    const validHeaders = {
        "x-lobe-chat-auth": "mock-auth-token",
        "x-lobe-trace": "mock-trace-id",
    }
    const requestId = "mock-request-id"
    const traceId = "mock-trace-id"

    beforeEach(() => {
        global.fetch = vi.fn()
    })

    afterEach(() => {
        vi.resetAllMocks()
    })

    it("should throw an error if apiURL is invalid", async () => {
        await expect(
            fetchResult("", validCommand, validHeaders, requestId, traceId)
        ).rejects.toThrow(ApiError)
        await expect(
            fetchResult("", validCommand, validHeaders, requestId, traceId)
        ).rejects.toThrow("Invalid API URL: ")
    })

    it("should throw an error if the request fails", async () => {
        global.fetch = vi.fn().mockResolvedValue({
            ok: false,
            status: 500,
        })

        await expect(
            fetchResult(
                validApiURL,
                validCommand,
                validHeaders,
                requestId,
                traceId
            )
        ).rejects.toThrow(ApiError)
        await expect(
            fetchResult(
                validApiURL,
                validCommand,
                validHeaders,
                requestId,
                traceId
            )
        ).rejects.toThrow("Command request failed with status 500")
    })

    it("should throw an error if the response format is invalid", async () => {
        global.fetch = vi.fn().mockResolvedValue({
            ok: true,
            json: async () => ({}), // Invalid response format
        })

        await expect(
            fetchResult(
                validApiURL,
                validCommand,
                validHeaders,
                requestId,
                traceId
            )
        ).rejects.toThrow(ApiError)
        await expect(
            fetchResult(
                validApiURL,
                validCommand,
                validHeaders,
                requestId,
                traceId
            )
        ).rejects.toThrow(
            'Invalid response format: "result" property is missing'
        )
    })

    it("should return the result from the response", async () => {
        const mockResponse = { result: "success" }

        global.fetch = vi.fn().mockResolvedValue({
            ok: true,
            json: async () => mockResponse,
        })

        const result = await fetchResult(
            validApiURL,
            validCommand,
            validHeaders,
            requestId,
            traceId
        )

        expect(result).toBe("success")
    })

    it("should handle 403 Forbidden error", async () => {
        const errorResponse = {
            description:
                "Forbidden: Insufficient permissions to execute this command.",
        }

        global.fetch = vi.fn().mockResolvedValue({
            ok: false,
            status: 403,
            json: async () => errorResponse,
        })

        await expect(
            fetchResult(
                validApiURL,
                validCommand,
                validHeaders,
                requestId,
                traceId
            )
        ).rejects.toThrow(ApiError)
        await expect(
            fetchResult(
                validApiURL,
                validCommand,
                validHeaders,
                requestId,
                traceId
            )
        ).rejects.toThrow(errorResponse.description)
    })

    it("should handle 400 Client error with custom description", async () => {
        const errorResponse = {
            description: "Client error: Bad request.",
        }

        global.fetch = vi.fn().mockResolvedValue({
            ok: false,
            status: 400,
            json: async () => errorResponse,
        })

        await expect(
            fetchResult(
                validApiURL,
                validCommand,
                validHeaders,
                requestId,
                traceId
            )
        ).rejects.toThrow(ApiError)
        await expect(
            fetchResult(
                validApiURL,
                validCommand,
                validHeaders,
                requestId,
                traceId
            )
        ).rejects.toThrow(errorResponse.description)
    })

    it("should handle 500 Server error with custom description", async () => {
        const errorResponse = {
            description: "Server error: Internal server error.",
        }

        global.fetch = vi.fn().mockResolvedValue({
            ok: false,
            status: 500,
            json: async () => errorResponse,
        })

        await expect(
            fetchResult(
                validApiURL,
                validCommand,
                validHeaders,
                requestId,
                traceId
            )
        ).rejects.toThrow(ApiError)
        await expect(
            fetchResult(
                validApiURL,
                validCommand,
                validHeaders,
                requestId,
                traceId
            )
        ).rejects.toThrow(errorResponse.description)
    })

    it("should handle unexpected error in fetch", async () => {
        global.fetch = vi.fn().mockRejectedValue(new Error("Network error"))

        await expect(
            fetchResult(
                validApiURL,
                validCommand,
                validHeaders,
                requestId,
                traceId
            )
        ).rejects.toThrow(ApiError)
        await expect(
            fetchResult(
                validApiURL,
                validCommand,
                validHeaders,
                requestId,
                traceId
            )
        ).rejects.toThrow("Unexpected error: Network error")
    })

    it("should handle unexpected error with unknown type", async () => {
        global.fetch = vi.fn().mockRejectedValue("Unknown error")

        await expect(
            fetchResult(
                validApiURL,
                validCommand,
                validHeaders,
                requestId,
                traceId
            )
        ).rejects.toThrow(ApiError)
        await expect(
            fetchResult(
                validApiURL,
                validCommand,
                validHeaders,
                requestId,
                traceId
            )
        ).rejects.toThrow("Unexpected error")
    })
})
